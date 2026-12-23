#!/usr/bin/env python3
"""Tests for scripts/source_intake_orgs.py, the shared organization-name check.

Regression: "Bloomberg Law" and "NSW Government" were rejected as people not in
"Last, First" form. validate.py had its own marker list, which also rejected
organizations the index recognized ("World Economic Forum", "Google DeepMind").

Also checks that the module is importable from the deployed layout, where the
scripts are renamed: without it every intake would fail validation.
Run: python3 tests/test_orgs.py
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
from source_intake_orgs import is_institutional_author, looks_like_person  # noqa: E402

failures = []


def check(name, cond):
    print(f"  {'ok' if cond else 'FAIL'}: {name}")
    if not cond:
        failures.append(name)


def test_orgs_pass_both_checks():
    for name in [
        "Bloomberg Law", "NSW Government",  # rejected in production
        "World Health Organization", "World Economic Forum", "Google DeepMind",
        "Microsoft Research", "Harvard Law School", "Cloud Security Alliance",
        "National Science Foundation", "Thomson Reuters", "OWASP Foundation",
        "Anthropic PBC", "Lawrence Berkeley Laboratories", "European Parliament",
    ]:
        check(f"'{name}' is not a person", not looks_like_person(name))
        check(f"'{name}' is displayed in full", is_institutional_author(name))


def test_people_are_still_people():
    for name in ["Ashish Vaswani", "Ludwig van Beethoven", "Maria del Carmen Lopez",
                 "Courtney Smith", "Jane Law"]:
        check(f"'{name}' is flagged", looks_like_person(name))
    for name in ["Vaswani, Ashish", "Courtney, Ann", "Smith, Jane (OpenAI)"]:
        check(f"'{name}' is not displayed as an org", not is_institutional_author(name))
        check(f"'{name}' is accepted as Last, First", not looks_like_person(name))


def test_venue_hint_only_affects_display():
    name = "Nature Publishing Group"
    check("a venue-like name is not rejected as a person", not looks_like_person(name))
    check("a venue-like name is not displayed as an org", not is_institutional_author(name))


def test_deployed_layout():
    # Mirror install.sh's own source -> destination pairs.
    pairs = re.findall(r'^deploy_script "\$REPO_ROOT/(scripts/[^"]+)"\s+"\$SCRIPTS_DIR/([^"]+)"',
                       (REPO / "install.sh").read_text(), re.M)
    uninstall = (REPO / "uninstall.sh").read_text()
    check("uninstall.sh removes the module", "$SCRIPTS_DIR/source_intake_orgs.py" in uninstall)
    with tempfile.TemporaryDirectory() as d:
        for src, dest in pairs:
            shutil.copy(REPO / src, Path(d) / dest)
        lib = Path(d) / "library"
        folder = lib / "legal-ethics" / "nsw-2026"
        folder.mkdir(parents=True)
        summary = folder / "nsw-2026.summary.md"
        summary.write_text('---\ntitle: "T"\nauthors:\n  - "NSW Government"\nsource_type: report\n'
                           'date: "2026"\ncategory: legal-ethics\ntldr: "x"\n---\nBody\n')
        env = {**os.environ, "LIBRARY_PATH": str(lib)}
        for script, args in (("claude-source-intake-validate.py", [str(summary)]),
                             ("claude-source-intake-regen-index.py", [])):
            r = subprocess.run([sys.executable, str(Path(d) / script), *args], env=env,
                               capture_output=True, text=True)
            check(f"{script} runs when deployed {r.stderr[-200:]}", r.returncode == 0)
        check("the index names the organization in full",
              "NSW Government" in (lib / "INDEX.md").read_text())


if __name__ == "__main__":
    for fn in [val for k, val in sorted(globals().items()) if k.startswith("test_")]:
        print(fn.__name__)
        fn()
    if failures:
        print(f"\n{len(failures)} check(s) FAILED: {failures}")
        sys.exit(1)
    print("\nall checks passed")
