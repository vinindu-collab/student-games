"""Command-line interface: `pgzero2web build` / `serve` / `clean` / `init-repo`."""

from __future__ import annotations

import argparse
import shutil
import sys
import tempfile
from pathlib import Path

from . import __version__
from .builder import BuildError, build, build_all, clean_project, discover_games
from .server import serve


def _check_pygbag():
    try:
        import pygbag  # noqa: F401
    except ImportError:
        sys.exit("error: pygbag is not installed.  Run:  pip install --upgrade pygbag")


def _games_dir(project_arg: str) -> Path:
    """Resolve the folder that holds the games for -A / clean --all.

    Convenience: at a repo root (has projects/, no main.py) default to projects/,
    so `pgzero2web build -A` just works there. Otherwise use the given path.
    """
    p = Path(project_arg).expanduser()
    if project_arg == "." and (p / "projects").is_dir() and not (p / "main.py").is_file():
        return p / "projects"
    return p


def _add_common(sp):
    sp.add_argument("project", nargs="?", default=".",
                    help="path to the game folder (contains main.py) [default: current dir]")
    sp.add_argument("--title", default="", help="app title shown in the browser tab / loader")
    sp.add_argument("--width", type=int, help="framebuffer width [default: auto-detect WIDTH]")
    sp.add_argument("--height", type=int, help="framebuffer height [default: auto-detect HEIGHT]")
    sp.add_argument("-q", "--quiet", action="store_true", help="hide pygbag's build output")


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="pgzero2web",
        description="Package a Pygame Zero game into a browser-playable web build "
                    "ready for GitHub Pages, itch.io or any static host.",
    )
    parser.add_argument("--version", action="version", version=f"pgzero2web {__version__}")
    sub = parser.add_subparsers(dest="command", required=True,
                                metavar="{build,serve,clean,init-repo}")

    b = sub.add_parser("build", help="build the game into a publish-ready folder")
    _add_common(b)
    b.add_argument("-o", "--output", help="output folder [default: <project>/docs]")
    b.add_argument("--zip", action="store_true", help="also produce a <name>.zip (for itch.io)")
    b.add_argument("-A", "--all", action="store_true",
                   help="build every game under projects/ (each into its own docs/)")

    s = sub.add_parser("serve", help="build, then serve locally and open the browser")
    _add_common(s)
    s.add_argument("-o", "--output", help="build folder [default: a temp dir]")
    s.add_argument("--port", type=int, default=9000, help="port (must not start with 8) [default: 9000]")
    s.add_argument("--no-open", action="store_true", help="do not open the browser")

    c = sub.add_parser("clean", help="delete build output (docs/, build/, dist/) and bytecode caches")
    c.add_argument("project", nargs="?", default=".",
                   help="game folder to clean [default: current dir]")
    c.add_argument("-A", "--all", action="store_true",
                   help="clean every game under projects/ (and a top-level _site/)")

    ir = sub.add_parser("init-repo", help="prepare a game folder to publish as its own repo")
    ir.add_argument("project", nargs="?", default=".",
                    help="game folder to prepare [default: current dir]")
    ir.add_argument("--force", action="store_true", help="overwrite an existing .gitignore / workflow")
    ir.add_argument("--with-ci", action="store_true",
                    help="also add a GitHub Actions workflow that deploys docs/ to Pages")

    args = parser.parse_args(argv)
    if args.command in ("build", "serve"):
        _check_pygbag()

    try:
        if args.command == "build":
            if args.all:
                if args.output:
                    sys.exit("error: -o/--output is not used with -A "
                             "(each game builds into its own docs/)")
                results = build_all(_games_dir(args.project), make_zip=args.zip, quiet=args.quiet)
                if any(not ok for _, ok, _ in results):
                    sys.exit(1)
                return

            output, zip_path = build(
                args.project, output=args.output, title=args.title,
                width=args.width, height=args.height, make_zip=args.zip, quiet=args.quiet,
            )
            proj = args.project.rstrip("/\\") or "."
            print("\nPreview it:   pgzero2web serve " + (proj if " " not in proj else f'"{proj}"'))
            print("Publish it:   commit the project folder (code + docs/) and enable")
            print("              GitHub Pages -> Deploy from a branch -> main -> /docs")

        elif args.command == "serve":
            output = args.output or tempfile.mkdtemp(prefix="pgzero2web-serve-")
            output, _ = build(
                args.project, output=output, title=args.title,
                width=args.width, height=args.height, quiet=args.quiet,
            )
            print()
            serve(output, port=args.port, open_browser=not args.no_open)

        elif args.command == "clean":
            if args.all:
                games = discover_games(_games_dir(args.project))
                if not games:
                    sys.exit(f"error: no games found under {_games_dir(args.project)}/*/main.py")
                total = 0
                for g in games:
                    removed = clean_project(g)
                    total += len(removed)
                    print(f"  {g.name}: {', '.join(removed) if removed else 'nothing to remove'}")
                site = Path("_site")
                if site.exists():
                    shutil.rmtree(site, ignore_errors=True)
                    print("  _site/: removed")
                    total += 1
                print(f"\ncleaned {len(games)} game(s); removed {total} path(s)")
            else:
                proj = Path(args.project).expanduser()
                if not (proj / "main.py").is_file():
                    sys.exit(f"error: {proj} is not a game folder (no main.py). "
                             "Use -A to clean every game under projects/.")
                removed = clean_project(proj)
                print(f"{proj.name}: {', '.join(removed) if removed else 'nothing to remove'}")

        elif args.command == "init-repo":
            from .scaffold import init_repo
            init_repo(args.project, force=args.force, with_ci=args.with_ci)

    except BuildError as e:
        sys.exit(f"\nerror: {e}")


if __name__ == "__main__":
    main()
