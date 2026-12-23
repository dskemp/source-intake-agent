#!/usr/bin/env python3
"""Tests for run_triage() in scripts/worker.sh.

Regression: re-triaging a promoted preprint deleted the existing report before
running claude, so a failed run lost it, and commit-triage.sh then committed and
pushed the deletion. The report must change only when a new one is complete.

Runs the real function, cut out of worker.sh, with a stub `claude`.
Run: python3 tests/test_worker_triage.py
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

WORKER = Path(__file__).resolve().parent.parent / "scripts" / "worker.sh"
RUN_TRIAGE = re.search(r"^run_triage\(\) \{\n.*?^\}\n", WORKER.read_text(), re.M | re.S).group(0)
OLD = "---\nstatus: dismissed\n---\nMy reasons.\n"
NEW = "---\nstatus: proposed\n---\nNew report.\n"

failures = []


def check(name, cond):
    print(f"  {'ok' if cond else 'FAIL'}: {name}")
    if not cond:
        failures.append(name)


def run(stub, outcome, existing=None):
    """Run one triage. Returns (report text or None, files in triage/, log)."""
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        (d / "book" / "triage").mkdir(parents=True)
        (d / "tmp").mkdir()
        report = d / "book" / "triage" / "cat--slug.md"
        if existing is not None:
            report.write_text(existing)
        (d / "prompt").write_text("<REPORT_PATH>")  # so the stub's $2 is the path
        (d / "new").write_text(NEW)
        claude = d / "claude"
        claude.write_text(f'#!/bin/bash\nout="$2"; new="{d}/new"\n{stub}\n')
        claude.chmod(0o755)
        script = f"""set -euo pipefail
REFBOOK="{d}/book"; LIBRARY="{d}/lib"; TRIAGE_PROMPT_FILE="{d}/prompt"
PYTHON="{sys.executable}"; CLAUDE="{claude}"; TRIAGE_MODEL=m; TRIAGE_TIMEOUT=2
run_log="{d}/run.log"
log() {{ echo "$*"; }}
append_run() {{ echo "OUTCOME=$3"; }}
mktemp() {{ command mktemp "{d}/tmp/XXXXXX"; }}  # BSD and GNU differ on -t
{RUN_TRIAGE}
run_triage "{d}/lib/cat/slug/slug.summary.md" {outcome}
"""
        r = subprocess.run(["bash", "-c", script], capture_output=True, text=True)
        check(f"never fails the intake {r.stderr[-200:]}", r.returncode == 0)
        return (report.read_text() if report.exists() else None,
                sorted(p.name for p in (d / "book" / "triage").iterdir()), r.stdout)


def test_failed_retriage_keeps_the_report():
    for label, stub in {
        "claude errors": "exit 1",
        "no report written": "exit 0",
        "malformed report": 'echo garbage > "$out"',
        "error after writing": 'cp "$new" "$out"; exit 1',
        "timeout": 'echo --- > "$out"; exec sleep 30',
    }.items():
        text, files, out = run(stub, "promoted", OLD)
        check(f"{label}: existing report untouched", text == OLD)
        check(f"{label}: no draft left behind", files == ["cat--slug.md"])
        check(f"{label}: logged as failed", "OUTCOME=triage-failed" in out)


def test_successful_retriage_replaces_the_report():
    text, files, out = run('cp "$new" "$out"', "promoted", OLD)
    check("new report in place", text == NEW and files == ["cat--slug.md"])
    check("logged as triage", "OUTCOME=triage\n" in out)


def test_first_triage():
    text, files, _ = run('cp "$new" "$out"', "success")
    check("report written", text == NEW and files == ["cat--slug.md"])
    text, files, _ = run('echo garbage > "$out"', "success")
    check("a malformed first report is not filed", text is None and files == [])


def test_existing_report_skipped_unless_promoted():
    text, _, out = run('cp "$new" "$out"', "success", OLD)
    check("existing report kept, no run", text == OLD and "OUTCOME" not in out)


if __name__ == "__main__":
    for fn in [val for k, val in sorted(globals().items()) if k.startswith("test_")]:
        print(fn.__name__)
        fn()
    if failures:
        print(f"\n{len(failures)} check(s) FAILED: {failures}")
        sys.exit(1)
    print("\nall checks passed")
