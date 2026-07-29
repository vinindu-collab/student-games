"""Prepare a single game folder to be published as its own repository.

The pgzero2web repo ignores everything under projects/ and a nested
.github/workflows/ never runs while a game is a subfolder — so these files only
become useful once a game is extracted into its own repo. This scaffolds them.
"""

from __future__ import annotations

from pathlib import Path

from .builder import BuildError

# Keeps docs/ (GitHub Pages serves it); ignores build junk and bytecode.
_GITIGNORE = """\
# pgzero2web game repo. NOTE: docs/ is intentionally NOT ignored —
# GitHub Pages serves it (Settings -> Pages -> Deploy from a branch -> /docs).
__pycache__/
*.py[cod]
build/
dist/
_site/
.venv/
venv/
.DS_Store
.vscode/
.idea/
"""

# Deploys the committed docs/ (already built by `pgzero2web build`) to Pages.
# No build step / no pgzero2web needed in CI — docs/ is prebuilt and committed.
_WORKFLOW = """name: Deploy to GitHub Pages

# Publishes the committed docs/ folder to GitHub Pages.
# One-time setup: repo must be PUBLIC, then
#   Settings -> Pages -> Source -> "GitHub Actions".

on:
  push:
    branches: [main]
  workflow_dispatch:

permissions:
  contents: read
  pages: write
  id-token: write

concurrency:
  group: pages
  cancel-in-progress: false

jobs:
  deploy:
    runs-on: ubuntu-latest
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    steps:
      - name: Check out the repository
        uses: actions/checkout@v4
      - name: Upload docs/ as the Pages artifact
        uses: actions/upload-pages-artifact@v3
        with:
          path: docs
      - name: Deploy to GitHub Pages
        id: deployment
        uses: actions/deploy-pages@v4
"""


def init_repo(project, force=False, with_ci=False, log=print) -> None:
    """Write a per-game .gitignore (and, with --with-ci, a Pages workflow)."""
    project = Path(project).expanduser().resolve()
    if not (project / "main.py").is_file():
        raise BuildError(f"{project} is not a game folder (no main.py)")

    wrote, skipped = [], []

    def put(path: Path, text: str):
        rel = path.relative_to(project)
        if path.exists() and not force:
            skipped.append(str(rel))
            return
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        wrote.append(str(rel))

    put(project / ".gitignore", _GITIGNORE)
    if with_ci:
        put(project / ".github" / "workflows" / "deploy.yml", _WORKFLOW)

    name = project.name
    log(f"\033[1minit-repo\033[0m  {name}")
    for w in wrote:
        log(f"  wrote    {w}")
    for s in skipped:
        log(f"  skipped  {s}  (exists; pass --force to overwrite)")

    pages = ('Settings -> Pages -> Source -> "GitHub Actions"' if with_ci
             else "Settings -> Pages -> Deploy from a branch -> main -> /docs")
    log("\n  next — publish this game as its own site (from inside this folder):")
    log("    pgzero2web build .                       # produce docs/")
    log(f'    git init && git add . && git commit -m "{name}"')
    log("    # push to a new PUBLIC GitHub repo, then:")
    log(f"    {pages}")
    log("    -> served at https://<you>.github.io/<repo>/")
