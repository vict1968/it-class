# AGENTS.md

## Project

- Flask 3.1.3 web app (`app/__init__.py`, factory `create_app()`), deployed under Apache 2.4 + mod_wsgi 6.1.2 in Docker (`python:3.11-slim-bookworm`).
- `wsgi.py` must expose the WSGI callable as `application` (mod_wsgi default); do not rename it to `app`.
- `main.py` is only the local dev server (`127.0.0.1:5000`); production serves via Apache on container port 80.
- Routes: `/` renders `app/templates/index.html`; `/health` returns `{"status":"ok"}` (used by Docker HEALTHCHECK).
- No test, lint, typecheck, or formatter config exists yet.

## Commands (PowerShell, from repo root)

- Local run: `.\.venv\Scripts\python.exe main.py`
- Install deps into venv: `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`
- Docker build + run: `docker compose up -d --build` -> http://localhost:8080 (host port controlled by `APP_PORT`, default 8080)
- Docker logs / stop: `docker compose logs -f web`, `docker compose down`

## Docker / Apache gotchas

- `mod_wsgi==6.1.2` is intentionally NOT in `requirements.txt` (cannot install on Windows); the Dockerfile installs it separately and compiles it against Debian `apache2-dev`.
- `wsgi.py` mounting in `docker/apache.conf` is `WSGIScriptAlias / /app/wsgi.py`; static files are served by Apache from `/app/app/static/`.
- Code is copied into the image (no bind mount): rebuild after any code/template/static change.
- On this machine Docker CLI exists but the daemon may be stopped; launch `C:\Program Files\Docker\Docker\Docker Desktop.exe` and wait for `docker info` to succeed before building.

## Conventions

- Keep `requirements.txt` up to date whenever app dependencies change.
- User-facing docs (`README.md`) are in Russian; keep them in sync with run/install changes.

## Environment quirk

- `git` is installed but not on `PATH` in non-interactive shells. Use `C:\Program Files\Git\cmd\git.exe` or prepend `C:\Program Files\Git\cmd` to `$env:Path`.
- Branch `main`; remote `origin` is `https://github.com/vict1968/it-class.git` (public).
