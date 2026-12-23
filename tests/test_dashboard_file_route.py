#!/usr/bin/env python3
"""Tests for the headers on the dashboard's /file/ route.

HTML and SVG files from the library must be sandboxed: their scripts would
otherwise run with the dashboard's origin and could call its POST routes. PDFs
must not be, since that can stop the browser's viewer from loading them.

Run with the project venv (has flask/markdown/nh3/yaml):
  ~/.config/claude-source-intake/venv/bin/python tests/test_dashboard_file_route.py
"""
import importlib.util
import os
import sys
import tempfile
from pathlib import Path

tmp = tempfile.TemporaryDirectory()
os.environ["LIBRARY_PATH"] = os.environ["INBOX_PATH"] = tmp.name
SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
spec = importlib.util.spec_from_file_location("dashboard", SCRIPTS / "dashboard.py")
dash = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dash)

client = dash.app.test_client()
host = {"Host": f"localhost:{dash.PORT}"}
failures = []


def check(name, cond):
    print(f"  {'ok' if cond else 'FAIL'}: {name}")
    if not cond:
        failures.append(name)


for name, sandboxed in [("a.html", True), ("b.HTM", True), ("c.svg", True),
                        ("d.pdf", False), ("e.md", False), ("f.png", False)]:
    (Path(tmp.name) / name).write_text("x")
    with client.get(f"/file/{name}", headers=host) as r:
        check(f"{name} is served", r.status_code == 200)
        check(f"{name} sandboxed={sandboxed}",
              r.headers.get("Content-Security-Policy") == ("sandbox" if sandboxed else None))
        check(f"{name} is nosniff", r.headers.get("X-Content-Type-Options") == "nosniff")

tmp.cleanup()
if failures:
    print(f"\n{len(failures)} check(s) FAILED: {failures}")
    sys.exit(1)
print("\nall checks passed")
