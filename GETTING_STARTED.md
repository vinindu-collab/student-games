# Getting Started

Step-by-step setup for **macOS** and **Windows**, using [uv](https://docs.astral.sh/uv/)
to manage the Python environment. You only do steps 1–3 once; after that you just
build / preview / publish your games.

> We use `uv run pgzero2web …` below so you never have to activate anything. If you'd
> rather type the short `pgzero2web …` command, first run `source .venv/bin/activate`
> (macOS) or `.venv\Scripts\activate` (Windows) once per terminal session.

---

## macOS

Open **Terminal** (Applications → Utilities → Terminal).

### 1. Install uv

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Then **close and reopen Terminal** so `uv` is on your PATH. (uv installs Python for you
— you don't need to install Python separately.)

### 2. Install ffmpeg  *(needed only for `.wav`/`.mp3` game audio)*

```bash
brew install ffmpeg
```

No Homebrew? Install it from <https://brew.sh> first. (Skip this step entirely if your
games have no sound or already use `.ogg` audio.)

### 3. Set up the tool

From inside the `pgzero2web` folder:

```bash
cd path/to/pgzero2web        # the folder containing pyproject.toml
uv sync                      # creates .venv and installs the tool (+ Python if needed)
uv run pgzero2web --version  # should print: pgzero2web 1.0.0
```

Run every command below with `uv run` — no activation needed. (Prefer the short
`pgzero2web` command? Run `source .venv/bin/activate` once per Terminal session.)

### 4. Add your game

Put your Pygame Zero game (a folder with `main.py`, `images/`, `sounds/`, `music/`)
inside `projects/`:

```text
pgzero2web/projects/my-game/main.py
```

### 5. Build & preview it

```bash
uv run pgzero2web serve projects/my-game
```

This builds the game and opens it in your browser. Click once to start; if the game has
sound, that first click also turns the audio on. Press **Ctrl+C** in Terminal to stop.

To just build (without previewing):

```bash
uv run pgzero2web build projects/my-game     # output goes to projects/my-game/docs/
```

### 6. Publish (see the main README)

See **Continuous verification** / **Hosting the games live** in [README.md](README.md).

---

## Windows

Open **PowerShell** (Start menu → type "PowerShell" → Enter).

### 1. Install uv

```powershell
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Then **close and reopen PowerShell** so `uv` is on your PATH. (uv installs Python for you
— you don't need to install Python separately.)

### 2. Install ffmpeg  *(needed only for `.wav`/`.mp3` game audio)*

```powershell
winget install --id=Gyan.FFmpeg -e
```

Close and reopen PowerShell afterwards. (Skip this if your games have no sound or already
use `.ogg`.)

### 3. Set up the tool

From inside the `pgzero2web` folder:

```powershell
cd path\to\pgzero2web        # the folder containing pyproject.toml
uv sync                      # creates .venv and installs the tool (+ Python if needed)
uv run pgzero2web --version  # should print: pgzero2web 1.0.0
```

Run every command below with `uv run` — no activation needed. (Prefer the short
`pgzero2web` command? Run `.venv\Scripts\activate` once per PowerShell session.)

### 4. Add your game

Put your Pygame Zero game (a folder with `main.py`, `images/`, `sounds/`, `music/`)
inside `projects\`:

```text
pgzero2web\projects\my-game\main.py
```

### 5. Build & preview it

```powershell
uv run pgzero2web serve projects\my-game
```

This builds the game and opens it in your browser. Click once to start; if the game has
sound, that first click also turns the audio on. Press **Ctrl+C** in PowerShell to stop.

To just build (without previewing):

```powershell
uv run pgzero2web build projects\my-game     # output goes to projects\my-game\docs\
```

### 6. Publish (see the main README)

See **Continuous verification** / **Hosting the games live** in [README.md](README.md).

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `uv: command not found` / *not recognized* | Close and reopen the terminal after installing uv. On Windows, sign out/in if it still isn't found. |
| Build stops with *"the browser can only play OGG audio…"* | Install **ffmpeg** (step 2), reopen the terminal, and build again. |
| A path has spaces in it | Wrap it in quotes, e.g. `uv run pgzero2web serve "projects/my game"`. |
| Page is stuck on **"Loading…"** for a long time | First load downloads a Python runtime — needs an internet connection and ~10–20 s. |
| Game shows **"click to start"** and nothing happens | Click the page — browsers require one click before audio/games can run. |
| No sound after clicking | Check the tab isn't muted and your volume is up; audio only starts after that first click. |
| Want the short `pgzero2web` command | Activate the venv: `source .venv/bin/activate` (macOS) or `.venv\Scripts\activate` (Windows). |
