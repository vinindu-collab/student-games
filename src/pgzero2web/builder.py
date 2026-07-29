"""Build logic: turn a Pygame Zero project folder into a publish-ready web build.

pygbag (pygame -> WebAssembly) does the heavy lifting, but stock pgzero 1.2.1 is
incompatible with pygbag's Python-3.12 WASM runtime in several ways. This module
transforms a *copy* of the game so it runs unmodified in the browser, then runs
pygbag and collects the deployable site.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

EXCLUDE_DIRS = {"__pycache__", ".vscode", ".git", ".idea", ".mypy_cache",
                "build", "dist", "docs", ".pgzero2web"}
EXCLUDE_SUFFIXES = {".pyc", ".pyo"}
EXCLUDE_NAMES = {".DS_Store"}

SENTINEL = "pgzero2web browser shims"       # marks an already-transformed main.py
DEFAULT_W, DEFAULT_H = 800, 600

# Audio pygbag rejects in the browser — converted to OGG Vorbis at build time.
AUDIO_CONVERT_EXTS = {".wav", ".mp3", ".m4a", ".aac", ".flac", ".aiff", ".aif", ".wma"}

# pgzero loads assets only from these subfolders, and every load goes through
# ResourceLoader.load -> validate_lowercase, so asset *references* in code are
# always lower case. See _normalize_asset_case.
ASSET_DIRS = ("images", "sounds", "music", "fonts")
# Extensions pgzero's image/sound/music/font loaders recognise (its EXTNS lists).
ASSET_EXTS = {".png", ".gif", ".jpg", ".jpeg", ".bmp",   # images
              ".wav", ".ogg", ".oga", ".mp3",            # sounds / music
              ".ttf"}                                     # fonts


class BuildError(Exception):
    pass


# --------------------------------------------------------------------- transform

def _header() -> str:
    """Runs before any pgzero import; fixes pgzero-on-3.12/WASM incompatibilities."""
    return f'''#!pgzrun
# /// script
# dependencies = ["pgzero", "!enum34"]
# ///
# ==== {SENTINEL} (auto-injected; harmless on desktop) ====
import sys as _sys
_sys._pgzrun = True  # neutralise the game's own pgzrun.go(); we drive the loop below
import threading as _t
if not hasattr(_t.Thread, "setDaemon"):        # removed in Python 3.12; pgzero/tone.py needs it
    _t.Thread.setDaemon = lambda self, v: setattr(self, "daemon", v)
    _t.Thread.isDaemon = lambda self: self.daemon
import pgzero.game as _pgg                       # no default-icon resource in WASM
_pgg.PGZeroGame.show_default_icon = staticmethod(lambda: None)
import pgzero.runner as _pgr                     # importing runner initialises pygame + mixer
# prepare_mod sets the asset root, opens a display, and injects pgzero's builtins
# (screen, sounds, music, keyboard, Actor, clock, ...) into this module — exactly
# like desktop pgzero does before running the game. Without it a game that uses
# `sounds`/`music`/`screen` directly (i.e. most games) raises NameError.
try:
    _pgr.prepare_mod(_sys.modules["__main__"])
except Exception as _e:
    import pygame as _pg
    if _pg.display.get_surface() is None:
        _pg.display.init(); _pg.display.set_mode((800, 600))
    import pgzero.builtins as _pgb
    globals().update({{_k: _v for _k, _v in vars(_pgb).items() if not _k.startswith("__")}})
# ==== end shims ====
'''


# Cooperative async port of pgzero.game.PGZeroGame.mainloop — yields every frame so
# the browser tab never freezes (pygbag runs single-threaded).
_FOOTER = '''
# ==== pgzero2web async runner (drives pgzero cooperatively in the browser) ====
import asyncio as _asyncio, pygame as _pygame, pgzero.clock as _pgc, pgzero.runner as _pgr
async def _pgz_web_loop():
    _game = _pgr.PGZeroGame(__import__("__main__"))
    _clock = _pygame.time.Clock()
    _game.reinit_screen()
    _update = _game.get_update_func()
    _draw = _game.get_draw_func()
    _game.load_handlers()
    _pgzclock = _pgc.clock
    _game.need_redraw = True
    while True:
        dt = _clock.tick(60) / 1000.0
        for _event in _pygame.event.get():
            if _event.type == _pygame.QUIT:
                return
            if _event.type == _pygame.KEYDOWN:
                _game.keyboard._press(_event.key)
            elif _event.type == _pygame.KEYUP:
                _game.keyboard._release(_event.key)
            _game.dispatch_event(_event)
        _pgzclock.tick(dt)
        if _update:
            _update(dt)
        _game.reinit_screen()
        _draw()
        _pygame.display.flip()
        await _asyncio.sleep(0)
_asyncio.run(_pgz_web_loop())
'''


def detect_size(main_py: Path):
    text = main_py.read_text(encoding="utf-8")

    def grab(name):
        m = re.search(rf"^\s*{name}\s*=\s*(\d+)", text, re.MULTILINE)
        return int(m.group(1)) if m else None

    return grab("WIDTH"), grab("HEIGHT")


def _transform_main(main_py: Path) -> None:
    body = main_py.read_text(encoding="utf-8")
    if SENTINEL in body:                        # idempotent
        return
    main_py.write_text(_header() + body + _FOOTER, encoding="utf-8")


# ------------------------------------------------------------------------- helpers

def _is_excluded(path: Path, root: Path) -> bool:
    if path.name in EXCLUDE_NAMES or path.suffix in EXCLUDE_SUFFIXES:
        return True
    return any(part in EXCLUDE_DIRS for part in path.relative_to(root).parts)


def _stage(src: Path, staging: Path) -> None:
    staging.mkdir(parents=True, exist_ok=True)
    for item in src.rglob("*"):
        if _is_excluded(item, src):
            continue
        dest = staging / item.relative_to(src)
        if item.is_dir():
            dest.mkdir(parents=True, exist_ok=True)
        else:
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, dest)


def _bundle_stdlib(staging: Path) -> None:
    """Copy pure-python stdlib modules pygbag's trimmed WASM stdlib omits."""
    import importlib.util
    for mod in ("timeit",):                     # pgzero/tone.py does `from timeit import ...`
        if (staging / f"{mod}.py").exists():
            continue
        spec = importlib.util.find_spec(mod)
        if spec and spec.origin and spec.origin.endswith(".py"):
            shutil.copy2(spec.origin, staging / f"{mod}.py")


def _vorbis_encoder_args() -> list:
    """Prefer libvorbis (best quality); fall back to ffmpeg's built-in encoder."""
    try:
        out = subprocess.run(["ffmpeg", "-hide_banner", "-encoders"],
                             capture_output=True, text=True).stdout
    except Exception:
        out = ""
    if "libvorbis" in out:
        return ["-c:a", "libvorbis"]
    return ["-c:a", "vorbis", "-strict", "experimental"]


def _convert_audio(staging: Path, log) -> None:
    """Convert wav/mp3/... sound & music assets to OGG Vorbis (browser-playable).

    pygbag refuses to build if it finds non-OGG audio, and browsers can't play
    wav/mp3 anyway. Conversion happens on the staged copy, so the game's original
    files are never touched. pgzero references audio by name (no extension), so a
    converted `beep.ogg` is found transparently in place of `beep.wav`.
    """
    targets = []
    for folder in ("sounds", "music"):
        d = staging / folder
        if d.is_dir():
            targets += [f for f in d.iterdir()
                        if f.is_file() and f.suffix.lower() in AUDIO_CONVERT_EXTS]
    if not targets:
        return

    if not shutil.which("ffmpeg"):
        names = ", ".join(str(t.relative_to(staging)) for t in targets)
        raise BuildError(
            "the browser can only play OGG audio, but these files are not OGG:\n"
            f"    {names}\n"
            "  Install ffmpeg and rebuild — pgzero2web will convert them automatically:\n"
            "    macOS:  brew install ffmpeg      Windows:  winget install ffmpeg\n"
            "  Or convert each by hand:\n"
            "    ffmpeg -i in.mp3 -ac 2 -ar 44100 -c:a libvorbis out.ogg   (then delete the original)"
        )

    enc = _vorbis_encoder_args()
    for f in targets:
        ogg = f.with_suffix(".ogg")
        if ogg.exists():                        # already have an OGG twin; drop the other
            f.unlink()
            log(f"  audio  : using existing {ogg.relative_to(staging)} (removed {f.suffix})")
            continue
        cmd = ["ffmpeg", "-y", "-i", str(f), "-ac", "2", "-ar", "44100", *enc, str(ogg)]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0 or not ogg.exists() or ogg.stat().st_size == 0:
            raise BuildError(f"failed to convert {f.name} to OGG:\n{r.stderr[-400:]}")
        f.unlink()                              # remove original so pgzero uses the .ogg
        log(f"  audio  : converted {f.relative_to(staging)} -> {ogg.name}")


def _normalize_asset_case(staging: Path, log) -> None:
    """Lowercase asset file/dir names on the staged copy for the browser.

    macOS and Windows filesystems are case-insensitive, so a file stored as
    `images/Hero/Idle.png` still loads for the lowercase name the game asks for.
    But pygbag packs assets into a *case-sensitive* browser filesystem, where the
    mismatch makes the load fail, `Actor(...)` raises at import, and the game shows
    a black screen — a bug the author can't see on their own machine.

    pgzero requires asset *references* to be lower case: every image/sound/music/
    font load runs through `ResourceLoader.load -> validate_lowercase` on all
    platforms, so any game that runs at all already uses lower-case names in code.
    That makes lowercasing the files safe — it can only make a mis-capitalised file
    match its (lowercase) reference, never break a compliant game. Runs on the
    staged copy, so the project's own files are untouched.
    """
    renamed = []
    for top in ASSET_DIRS:
        base = staging / top
        if not base.is_dir():
            continue
        # Deepest paths first, so a directory is renamed only after its contents.
        for path in sorted(base.rglob("*"), key=lambda p: len(p.parts), reverse=True):
            if path.is_file() and path.suffix.lower() not in ASSET_EXTS:
                continue                            # leave non-asset files alone
            lower = path.name.lower()
            if lower == path.name:
                continue
            target = path.with_name(lower)
            # On a case-sensitive build host, a real clash (Foo.png vs foo.png) can
            # exist; the browser can't keep both, so stop with a clear message. On a
            # case-insensitive FS `target` *is* `path` (same inode) — samefile tells
            # them apart, whereas resolve() would preserve the miscased spelling.
            if target.exists() and not path.samefile(target):
                raise BuildError(
                    f"two assets differ only in letter case:\n"
                    f"    {path.relative_to(staging)}  and  {target.relative_to(staging)}\n"
                    "  A browser's case-sensitive filesystem can't hold both — "
                    "rename one of them."
                )
            # Case-only rename via a temp name (works on case-insensitive FSes too).
            tmp = path.with_name(lower + ".pgz2w-case-tmp")
            path.rename(tmp)
            tmp.rename(target)
            renamed.append(str(path.relative_to(staging)))
    if renamed:
        shown = ", ".join(renamed[:6]) + (f" (+{len(renamed) - 6} more)"
                                          if len(renamed) > 6 else "")
        log(f"  case   : lowercased {len(renamed)} mis-capitalised asset name(s) "
            f"so they load in the browser: {shown}")
        log("           (rename them to lowercase in your project too — some hosts "
            "are case-sensitive)")


def _run_pygbag(argv, quiet: bool) -> None:
    cmd = [sys.executable, "-m", "pygbag", *argv]
    stdout = subprocess.DEVNULL if quiet else None
    if subprocess.run(cmd, stdout=stdout).returncode != 0:
        raise BuildError("pygbag build failed" + ("" if quiet else " (see output above)"))


# ---------------------------------------------------------------------------- build

def build(project, output=None, title="", width=None, height=None,
          make_zip=False, quiet=False, log=print):
    """Build a Pygame Zero project into a publish-ready static site.

    Returns (output_dir, zip_path|None).
    """
    project = Path(project).expanduser().resolve()
    if not project.is_dir():
        raise BuildError(f"project folder not found: {project}")
    if not (project / "main.py").is_file():
        raise BuildError(f"no main.py in {project} (pgzero games run from a main.py)")

    name = project.name
    # Default to <project>/docs so the project folder can be pushed to GitHub as-is
    # and served by GitHub Pages ("Deploy from a branch" -> /docs).
    output = Path(output).expanduser().resolve() if output else project / "docs"
    title = title or name

    w, h = detect_size(project / "main.py")
    width = width or w or DEFAULT_W
    height = height or h or DEFAULT_H

    log(f"\033[1mpgzero2web\033[0m  building '{name}'  ({width}x{height})")
    log(f"  output : {output}")

    work = Path(tempfile.mkdtemp(prefix="pgzero2web-"))
    staging = work / name
    try:
        _stage(project, staging)
        _transform_main(staging / "main.py")
        _bundle_stdlib(staging)
        _convert_audio(staging, log)            # wav/mp3/... -> OGG (browser requirement)
        _normalize_asset_case(staging, log)     # fix case mismatches (case-sensitive browser FS)
        log("  prep   : injected browser shims + async runner, bundled stdlib timeit")

        # Browsers block audio until a user gesture. If the game ships audio, use
        # pygbag's "click to start" gate (ume_block=1) so the first click unlocks
        # sound; otherwise auto-start (ume_block=0) for a friendlier no-click launch.
        has_audio = any((staging / d).is_dir() and any((staging / d).iterdir())
                        for d in ("sounds", "music"))
        ume = "1" if has_audio else "0"
        log("  audio  : found — game starts on a click (unlocks sound)" if has_audio
            else "  audio  : none — game auto-starts")

        flags = ["--build", "--title", title, "--app_name", name, "--can_close", "1",
                 "--ume_block", ume, "--width", str(width), "--height", str(height),
                 str(staging)]
        log("  pygbag : compiling to WebAssembly ...")
        _run_pygbag(flags, quiet)

        built = staging / "build" / "web"
        if not built.is_dir():
            raise BuildError("pygbag produced no build/web folder")

        if output.exists():
            shutil.rmtree(output)
        output.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(built, output)
        (output / ".nojekyll").write_text("")   # GitHub Pages: serve files as-is

        zip_path = None
        if make_zip:
            zip_path = Path(shutil.make_archive(str(output.parent / name), "zip", output))
    finally:
        shutil.rmtree(work, ignore_errors=True)

    log("\n\033[32mbuild complete.\033[0m")
    log(f"  site : {output}")
    if zip_path:
        log(f"  zip  : {zip_path}")
    return output, zip_path


# ------------------------------------------------------------------ all games

def discover_games(games_dir) -> list:
    """Immediate subfolders of games_dir that are Pygame Zero games (have main.py)."""
    games_dir = Path(games_dir).expanduser()
    if not games_dir.is_dir():
        return []
    return sorted(p for p in games_dir.iterdir() if (p / "main.py").is_file())


def build_all(games_dir, make_zip=False, quiet=False, log=print) -> list:
    """Build every game under games_dir, each into its own `<game>/docs/`.

    This is just `build` run for each game (same per-game output as a single
    build), not a combined site. A game that fails to build is reported and the
    rest continue. Returns a list of (name, ok, message).
    """
    games = discover_games(games_dir)
    if not games:
        raise BuildError(f"no games found under {Path(games_dir)}/*/main.py")

    results = []
    for game in games:
        log(f"\n\033[1m======== {game.name} ========\033[0m")
        try:
            build(game, make_zip=make_zip, quiet=quiet, log=log)   # -> <game>/docs
            results.append((game.name, True, "ok"))
        except BuildError as e:
            log(f"\033[31mbuild failed:\033[0m {e}")
            results.append((game.name, False, str(e)))

    ok = sum(1 for _, good, _ in results if good)
    color = "32" if ok == len(results) else "31"
    log(f"\n\033[{color}m{ok}/{len(results)} game(s) built into their docs/ folder\033[0m")
    for name, good, _ in results:
        log(f"  {'ok  ' if good else 'FAIL'}  {name}")
    return results


# ---------------------------------------------------------------------- clean

def clean_project(project, log=print) -> list:
    """Remove a game's build output (docs/) and Python bytecode caches.

    Only deletes generated artefacts — never source. Returns the removed paths
    (relative to project) so the caller can report them.
    """
    project = Path(project).expanduser().resolve()
    removed = []
    targets = [project / "docs", project / "build", project / "dist"]
    targets += sorted(project.rglob("__pycache__"))
    for t in targets:
        if t.exists():
            shutil.rmtree(t, ignore_errors=True)
            try:
                removed.append(str(t.relative_to(project)))
            except ValueError:
                removed.append(str(t))
    return removed
