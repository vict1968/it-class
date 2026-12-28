# AGENTS.md

## Project

- Minimal Python 3.11 project; entry point is `main.py`.
- Virtual environment lives in `.venv/` (already created, git-ignored).
- No test, lint, typecheck, or formatter config exists yet.

## Commands (PowerShell, from repo root)

- Run: `.\.venv\Scripts\python.exe main.py`
- Install/refresh deps: `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`
- Recreate venv: `python -m venv .venv`

## Conventions

- Keep `requirements.txt` up to date whenever dependencies are added or removed (e.g. `.\.venv\Scripts\python.exe -m pip freeze > requirements.txt`, or pin direct dependencies explicitly).
- User-facing docs and instructions (`README.md`) are in Russian; keep them in sync with any run/install changes.

## Environment quirk

- `git` is installed but not on `PATH` in non-interactive shells. Use the full path `C:\Program Files\Git\cmd\git.exe` or prepend `C:\Program Files\Git\cmd` to `$env:Path` before running git commands.
- Git repo is initialized on branch `main`; remote `origin` is `https://github.com/vict1968/it-class.git` (public).
