# AGENTS.md

## Project

- Flask 3.1.3 web app (`app/__init__.py`, factory `create_app()`), deployed under Apache 2.4 + mod_wsgi 6.1.2 in Docker (`python:3.11-slim-bookworm`).
- `wsgi.py` must expose the WSGI callable as `application` (mod_wsgi default); do not rename it to `app`.
- `main.py` is only the unauthenticated local dev server (`127.0.0.1:5000`); production serves via Apache on container port 80.
- Routes: `/` renders `app/templates/index.html`; `/health` returns `{"status":"ok"}`; `POST /api/run/<script_id>` executes a whitelisted script and returns `{ok, returncode, output}`.
- No test, lint, typecheck, or formatter config exists yet.

## UI and scripts

- Home page has a 3×3 CSS grid of 9 buttons built from `SCRIPTS` in `app/script_catalog.py`; keep exactly 9 entries for a 3×3 layout.
- Each script is a standalone bash file in `scripts/*.sh` run via `bash <script>` with `cwd` = project root, 10 s timeout; only whitelisted ids from `script_catalog.py` are allowed (no path traversal).
- `find_bash()` in `app/__init__.py` resolves bash: `BASH_BIN` env -> on Windows Git Bash (`C:\Program Files\Git\bin\bash.exe`) before `shutil.which("bash")`, because `which` returns the broken WSL stub in `System32`; Docker installs `bash` explicitly.
- Scripts must stay UTF-8 with LF line endings; keep exactly 9 `.sh` files matching the catalog entries.
- Frontend JS (`app/static/js/app.js`) POSTs to `/api/run/<id>` and shows output in a modal (`#output-modal`); all text is inserted with `textContent`.

## Authentication (Apache layer)

- HTTP Basic Auth is enforced by Apache (`docker/apache.conf`, `AuthUserFile /etc/apache2/.htpasswd`) for `/`, static files, API, and `/health`; Flask has no auth code.
- `docker/entrypoint.sh` regenerates `/etc/apache2/.htpasswd` at container start from `BASIC_AUTH_USER` / `BASIC_AUTH_PASSWORD` (compose defaults: `admin` / `changeme`; override via `.env`).
- Container healthcheck (`docker/healthcheck.py`) sends Basic credentials from env because `/health` is protected too.
- Do NOT add Flask-side login/session auth unless asked; auth belongs at the Apache layer.

## Commands (PowerShell, from repo root)

- Local run: `.\.venv\Scripts\python.exe main.py`
- Install deps into venv: `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`
- Docker build + run: `docker compose up -d --build` -> http://localhost:8080 (host port via `APP_PORT`, default 8080)
- Docker logs / stop: `docker compose logs -f web`, `docker compose down`
- Test API in Docker: `Invoke-WebRequest -Method Post -Uri http://localhost:8080/api/run/script-1 -Headers @{Authorization="Basic " + [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes("admin:changeme"))} -UseBasicParsing`

## Docker / Apache gotchas

- `mod_wsgi==6.1.2` is intentionally NOT in `requirements.txt` (cannot install on Windows); the Dockerfile installs it separately and compiles it against Debian `apache2-dev`.
- `wsgi.py` mounting in `docker/apache.conf` is `WSGIScriptAlias / /app/wsgi.py`; static files are served by Apache from `/app/app/static/`.
- Code is copied into the image (no bind mount): rebuild after any code/template/static/script change.
- `docker/entrypoint.sh` must keep LF line endings (`.gitattributes` forces `*.sh eol=lf`); CRLF breaks `/bin/sh` in the container.
- Without credentials every URL (including `/health` and `/static/...`) returns 401; that is expected, healthcheck uses stored env creds.
- On this machine Docker CLI exists but the daemon may be stopped; launch `C:\Program Files\Docker\Docker\Docker Desktop.exe` and wait for `docker info` to succeed before building.

## Conventions

- Keep `requirements.txt` up to date whenever app dependencies change.
- User-facing docs (`README.md`) are in Russian; keep them in sync with run/install/auth changes.

## Environment quirk

- `git` is installed but not on `PATH` in non-interactive shells. Use `C:\Program Files\Git\cmd\git.exe` or prepend `C:\Program Files\Git\cmd` to `$env:Path`.
- Branch `main`; remote `origin` is `https://github.com/vict1968/it-class.git` (public).
