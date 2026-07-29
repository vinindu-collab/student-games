# pgzero2web

Turn a **Pygame Zero** game (a folder with `main.py` + `images/`, plus any helper
modules like `pgzhelper.py`) into a **browser-playable web build** you can publish to
**GitHub Pages**, **itch.io**, or any static host — with a familiar `build` / `serve`
workflow.

Under the hood it uses [pygbag](https://pygame-web.github.io/) (pygame → WebAssembly)
and automatically works around the incompatibilities between stock pgzero 1.2.1 and
pygbag's Python‑3.12 WASM runtime, so your game runs **unmodified**. Your source folder
is never changed — everything happens on a copy.

> New here? See **[GETTING_STARTED.md](GETTING_STARTED.md)** for step-by-step **macOS**
> and **Windows** setup instructions.

## How this repo is organised

The **tool** and the **games** are kept separate:

```text
pgzero2web/                 ← the tool (this package)
├── pyproject.toml
├── README.md
├── src/pgzero2web/         ← the tool's code
├── .github/workflows/      ← CI that builds & publishes the games (see below)
└── projects/               ← all Pygame Zero game projects live here
    ├── sound-demo/         ← one game = one folder
    │   ├── main.py
    │   ├── sounds/  music/
    │   └── docs/           ← local build output (git-ignored; created by `build`)
    └── my-game/
        ├── main.py
        └── images/
```

Each game is a self-contained folder under `projects/`. Push this whole repo to GitHub
and the included workflow verifies and builds every game automatically (see
[Continuous verification](#continuous-verification-included-workflow)). Build output
(`docs/`, `_site/`) is git-ignored — you commit only source; CI rebuilds it.

## Install

This project uses [**uv**](https://docs.astral.sh/uv/) to manage its Python virtual
environment — uv even installs a suitable Python for you, so it's the only prerequisite.
Install uv once:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh              # macOS / Linux
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"   # Windows (PowerShell)
```

Then, from this folder:

```bash
uv sync                       # creates .venv and installs pgzero2web + pygbag
uv run pgzero2web --version   # → pgzero2web 1.0.0
```

Run any command with `uv run` (no need to activate anything):

```bash
uv run pgzero2web serve projects/sound-demo
```

Or activate the environment once, then use the bare `pgzero2web` command (which the rest
of this README uses):

```bash
source .venv/bin/activate     # macOS / Linux   (Windows: .venv\Scripts\activate)
pgzero2web --version
```

Prefer plain pip instead of uv? `python -m venv .venv`, activate it, then
`pip install -e .`

**Also install [ffmpeg](https://ffmpeg.org)** — needed only if your games use `.wav`/`.mp3`
sound or music (the tool converts them to browser-playable OGG at build time). Without it,
building a game that has non-OGG audio stops with an error.

```bash
brew install ffmpeg                  # macOS
winget install --id=Gyan.FFmpeg -e   # Windows
sudo apt-get install ffmpeg          # Debian/Ubuntu
```

### Set up with an AI agent

Using an AI coding agent (Claude Code, Cursor, Copilot, etc.)? Paste this prompt to have
it initialize the project for you:

```text
Set up the pgzero2web project in this repository so I can build Pygame Zero games
for the web. Do the following, and stop and tell me if any step fails:

1. Install uv if it isn't already available (see https://docs.astral.sh/uv/), then
   confirm it works: `uv --version`.
2. From the repo root (the folder with pyproject.toml), create the environment and
   install the tool (uv installs a suitable Python for you if needed):
     uv sync
3. Verify the install: `uv run pgzero2web --version` should print "pgzero2web 1.0.0".
4. Check whether ffmpeg is installed (`ffmpeg -version`). It's only needed for
   games with .wav/.mp3 audio; if it's missing, tell me the install command for
   my OS (brew / winget / apt) but don't install it yourself.
5. List the game folders under projects/, then build one as a smoke test:
     uv run pgzero2web build projects/<game>
   Report the path of the generated docs/ folder.

Don't modify any game source under projects/. Report the final versions and the
build result when done.
```

## Build & preview

These use the bare `pgzero2web` command — run them with the venv **activated**, or
prefix each with `uv run` (e.g. `uv run pgzero2web serve projects/my-game`).

```bash
pgzero2web build projects/my-game        # -> projects/my-game/docs/  (publish-ready)
pgzero2web serve projects/my-game        # build + open in your browser to test
pgzero2web build projects/my-game -o out # choose a different output folder
pgzero2web build projects/my-game --zip  # also make my-game.zip (for itch.io)
pgzero2web build -A                       # build EVERY game under projects/ into its own docs/
pgzero2web --help
```

`build` writes a self-contained static site to the project's `docs/` folder
(`index.html`, the packed game, a `.nojekyll` marker). Rebuild any time — it always
refreshes `docs/`. `build -A` just runs that for every game under `projects/` (each into
its own `docs/`, not a combined site); a game that fails is reported and the rest
continue.

### Clean up build output

```bash
pgzero2web clean projects/my-game        # remove that game's docs/, build/, dist/, __pycache__
pgzero2web clean -A                       # clean every game under projects/ (and a top-level _site/)
```

`clean` only deletes generated artefacts — never your source.

### Publish a game as its own repo

Since each game is self-contained, you can lift it out of `projects/` and publish it on
its own. `init-repo` prepares the folder for that:

```bash
pgzero2web init-repo projects/my-game            # write a .gitignore that keeps docs/
pgzero2web init-repo projects/my-game --with-ci  # also add a GitHub Pages deploy workflow
```

The `.gitignore` ignores build junk but **keeps `docs/`** (GitHub Pages serves it). With
`--with-ci` it also drops a `.github/workflows/deploy.yml` that publishes the committed
`docs/` (no build step needed in CI). Both files only take effect once the folder is its
own repo — inside this repo they're git-ignored and a nested workflow doesn't run.

## Continuous verification (included workflow)

This repo ships a GitHub Actions workflow ([`.github/workflows/verify.yml`](.github/workflows/verify.yml))
that runs **on every push / pull request**: it syntax-checks and builds every game
under `projects/`, so a broken program fails the run (a red ✗ on the commit) instead of
slipping through. The built games are uploaded as a downloadable **artifact**
(`games-site`) on each run — handy for grabbing playable copies without hosting.

Run the exact same check locally before pushing:

```bash
python .github/scripts/build_site.py     # verifies + builds every game into ./_site
```

## Hosting the games live (optional)

A build is a plain static site, so you can host it on any static host. Each game builds
to its own `docs/` folder:

```bash
pgzero2web build projects/my-game        # -> projects/my-game/docs/
```

For **GitHub Pages**, the repo must be **public** (Pages isn't available for private
repos on the Free plan — it needs GitHub Pro/Team/Enterprise). On a public repo:

- **Per game:** commit the game folder (un-ignore `docs/`), then
  **Settings → Pages → Deploy from a branch → `main` → `/docs`** →
  `https://<you>.github.io/<repo>/`.
- **All games at once:** add a deploy job (`actions/upload-pages-artifact` +
  `actions/deploy-pages`) that uploads `_site`, set **Settings → Pages → Source →
  “GitHub Actions,”** and every game is served at `.../<repo>/<game-name>/`.

> **First load needs internet.** pygbag fetches the Python runtime + numpy/pygame from
> its CDN and pgzero from PyPI the first time a visitor opens the page (the browser
> caches them afterwards). Loading takes ~10–20 s the first time, then the game starts.

## Sound & music

Both `sounds.*` (effects) and `music.*` (streaming, e.g. `music.play('bgm')`) work.

- **Any format is fine — it's converted for you.** Browsers only play OGG, but pgzero
  games often ship `.wav`/`.mp3`. If [ffmpeg](https://ffmpeg.org) is installed
  (`brew install ffmpeg` / `winget install ffmpeg`), pgzero2web automatically converts
  `sounds/` and `music/` assets to OGG at build time (your originals are untouched). If
  ffmpeg is missing and non-OGG audio is found, the build stops with instructions.
- **Games with audio start on a click.** Browsers block sound until the player
  interacts, so if your game has a `sounds/` or `music/` folder the build shows a
  "click to start" screen (which unlocks audio). Games without audio auto-start.

## Requirements

- Python 3.8+
- `pygbag` (installed automatically); `ffmpeg` only if your game uses non-OGG audio
- A game that runs with `pgzrun` / `import pgzrun; pgzrun.go()` and keeps assets in
  `images/`, `sounds/`, `music/` (standard Pygame Zero layout).

## What it fixes for you

`enum34` shadowing stdlib `enum` · `Thread.setDaemon` removed in 3.12 · missing stdlib
`timeit` · display not ready for module-level `Actor()` · pgzero's window-icon load ·
`sounds`/`music`/`screen` builtins not injected (`prepare_mod`) · non-OGG audio ·
mis-capitalised asset filenames (fine on case-insensitive macOS/Windows, but a black
screen in the browser's case-sensitive filesystem — auto-lowercased on the build copy,
with a warning) · the blocking `pgzrun.go()` loop (replaced with a cooperative async
loop) · pygbag's `localhost:8xxx` wheel-redirect (the preview server avoids it).
