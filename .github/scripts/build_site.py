#!/usr/bin/env python3
"""Verify and build every Pygame Zero game under projects/ into ./_site/.

Used by the GitHub Pages workflow, but runnable locally too:

    python .github/scripts/build_site.py

For each `projects/<name>/main.py` it:
  1. syntax-checks every .py file in the project (py_compile), and
  2. builds it to `_site/<name>/` with pgzero2web.

It also writes `_site/index.html` — a small gallery linking to each game. If any
project fails to verify or build, the script prints the errors and exits non-zero, so
the CI run (and the commit) is flagged. Successful games are still written to _site.
"""

from __future__ import annotations

import html
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]      # repo root
PROJECTS = ROOT / "projects"
SITE = ROOT / "_site"
SKIP_PARTS = {"docs", "dist", "__pycache__", ".pgzero2web", "build"}


def verify(project: Path) -> list:
    """Return a list of syntax errors in the project's Python files."""
    errors = []
    for py in sorted(project.rglob("*.py")):
        if SKIP_PARTS & set(py.relative_to(project).parts):
            continue
        # compile() checks syntax in memory and writes nothing; py_compile would
        # drop a .pyc into a __pycache__/ next to every game file. Pass bytes so the
        # source's own encoding declaration (PEP 263) is honoured.
        try:
            compile(py.read_bytes(), str(py), "exec")
        except (SyntaxError, ValueError) as exc:
            errors.append(f"{py.relative_to(project)}: {exc}")
    return errors


def build_one(project: Path) -> tuple:
    """(ok: bool, message: str) — verify then build the project into _site/<name>."""
    syntax_errors = verify(project)
    if syntax_errors:
        return False, "syntax error(s): " + " | ".join(syntax_errors)

    out = SITE / project.name
    proc = subprocess.run(
        [sys.executable, "-m", "pgzero2web", "build", str(project), "-o", str(out)],
        capture_output=True, text=True,
    )
    if proc.returncode != 0:
        tail = (proc.stderr or proc.stdout).strip().splitlines()[-6:]
        return False, "build failed:\n    " + "\n    ".join(tail)
    return True, "ok"


def write_index(results: list) -> None:
    cards = []
    for name, ok, _msg in results:
        if ok:
            cards.append(
                f'<li><a href="./{html.escape(name)}/">{html.escape(name)}</a></li>'
            )
        else:
            cards.append(
                f'<li class="fail">{html.escape(name)} '
                f'<span>— build failed, see the Actions log</span></li>'
            )
    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Games</title>
<style>
  body {{ font-family: system-ui, sans-serif; max-width: 40rem; margin: 3rem auto;
         padding: 0 1rem; line-height: 1.6; }}
  h1 {{ margin-bottom: 0.2rem; }}
  ul {{ list-style: none; padding: 0; }}
  li {{ padding: 0.6rem 0.9rem; margin: 0.4rem 0; border: 1px solid #ddd;
        border-radius: 8px; }}
  li a {{ font-size: 1.15rem; text-decoration: none; }}
  li.fail {{ color: #b00; border-color: #f3c2c2; background: #fff5f5; }}
  li.fail span {{ font-size: 0.9rem; }}
  @media (prefers-color-scheme: dark) {{
    body {{ background: #14141c; color: #e8e8ef; }}
    li {{ border-color: #333; }} li a {{ color: #8ab4ff; }}
    li.fail {{ color: #ff9a9a; border-color: #5a2b2b; background: #241417; }}
  }}
</style></head><body>
<h1>Games</h1>
<p>Built with <code>pgzero2web</code>. Click a game to play.</p>
<ul>
{chr(10).join(cards) if cards else "<li>No games found under projects/</li>"}
</ul>
</body></html>
"""
    (SITE / "index.html").write_text(page, encoding="utf-8")
    (SITE / ".nojekyll").write_text("")


def main() -> int:
    if SITE.exists():
        shutil.rmtree(SITE)
    SITE.mkdir(parents=True)

    projects = sorted(p for p in PROJECTS.iterdir()
                      if (p / "main.py").is_file()) if PROJECTS.is_dir() else []
    if not projects:
        print("no games found under projects/*/main.py")

    results = []
    for project in projects:
        print(f"::group::{project.name}")
        ok, message = build_one(project)
        print(("OK   " if ok else "FAIL ") + project.name + ("" if ok else " — " + message))
        print("::endgroup::")
        results.append((project.name, ok, message))

    write_index(results)

    print("\n=== summary ===")
    for name, ok, message in results:
        print(f"  {'ok  ' if ok else 'FAIL'}  {name}")
    failed = [name for name, ok, _ in results if not ok]
    if failed:
        print(f"\n{len(failed)} game(s) failed verification/build: {', '.join(failed)}")
        return 1
    print(f"\nall {len(results)} game(s) built into {SITE}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
