# AGENTS.md

## Project

- Flask 3.1.3 web app (`app/__init__.py`, factory `create_app()`), deployed under Apache 2.4 + mod_wsgi 6.1.2 in Docker (`python:3.11-slim-bookworm`).
- `wsgi.py` must expose the WSGI callable as `application` (mod_wsgi default); do not rename it to `app`.
- `main.py` is only the unauthenticated local dev server (`127.0.0.1:5000`); production serves via Apache on container ports 80 (redirects to HTTPS) and 443 (TLS).
- Routes: `/` renders the home page `app/templates/index.html` («КОМПЬЮТЕРНЫЕ КЛАССЫ 1173»); `/class/<int:building>/<int:room>` renders `app/templates/classroom.html` («СОСТОЯНИЕ КЛАССА <room>») when `(building, room)` is in `CLASSROOMS`, otherwise 404 (old single-segment `/class/<room>` URLs are not supported); `/health` returns `{"status":"ok"}`; `POST /api/run/<script_id>` requires header `X-Requested-With: XMLHttpRequest` (CSRF protection, otherwise 403 JSON) and returns `{ok, returncode, output}`.
- Tests/lint exist: `tests/test_app.py`, pytest + ruff config in `pyproject.toml`, CI in `.github/workflows/ci.yml`.

## UI and scripts

- `app/classroom_catalog.py` defines `TITLE` = «КОМПЬЮТЕРНЫЕ КЛАССЫ 1173», `BUILDINGS` (integer `number` 1–6, names УК1–УК6, integer room `rooms`; УК2 has no rooms), `ROOMS_BY_BUILDING` and `CLASSROOMS` pairs; keep this required structure and update `tests/test_app.py`'s `EXPECTED_BUILDINGS` if it changes intentionally.
- Home page (`index.html`) lists each building as one compact horizontal row (heading + room buttons `<a class="room-button" href="/class/<building>/<room>">` in a single line on desktop; buttons scroll/stack on narrow screens); `base.html` provides the common header with the top-left «НА ГЛАВНУЮ» link (`class="home-button"`, `href="/"`) on every page.
- Classroom page (`classroom.html`) is titled «СОСТОЯНИЕ КЛАССА <room>»; Flask passes `building` (int) and `room` (int) plus `building_name` into the template, which exposes them as `data-building` / `data-room` on `<main class="page">`. Page is split horizontally: left 3/4 width is an `iframe` with the Zabbix dashboard in kiosk mode, logging in as guest and redirecting via `request` using the same-origin URL `/index.php?enter=guest&request=zabbix.php%3Faction%3Ddashboard.view%26dashboardid%3D419%26kiosk%3D1` (served through the Apache Zabbix proxy), right 1/4 sidebar has 9 buttons stacked vertically built from `SCRIPTS` in `app/script_catalog.py`; keep exactly 9 entries.
- Each script is a standalone bash file in `scripts/*.sh` run via `bash <script>` with `cwd` = project root, 10 s timeout (`SCRIPT_TIMEOUT_SECONDS`); on timeout the whole process group/tree is terminated and JSON with `ok=false` is returned.
- Scripts receive a minimal allowlisted environment (`build_script_env()`), never `BASIC_AUTH_USER` / `BASIC_AUTH_PASSWORD`; output is truncated to `SCRIPT_MAX_OUTPUT_CHARS` (20 000 chars).
- Only whitelisted ids from `script_catalog.py` are allowed (no path traversal).
- `find_bash()` in `app/__init__.py` resolves bash: `BASH_BIN` env -> on Windows Git Bash (`C:\Program Files\Git\bin\bash.exe`) before `shutil.which("bash")`, because `which` returns the broken WSL stub in `System32`; Docker installs `bash` explicitly.
- Scripts must stay UTF-8 with LF line endings; keep exactly 9 `.sh` files matching the catalog entries.
- Frontend JS (`app/static/js/app.js`) POSTs to `/api/run/<id>` with `X-Requested-With: XMLHttpRequest` and shows output in the modal (`#output-modal`, `#modal-output`); all text is inserted with `textContent`. Modal traps/restores focus, in-flight requests are aborted on switch/close; the page auto-reloads every 60 s (`AUTO_REFRESH_MS`).

## Authentication and HTTPS (Apache layer)

- HTTP Basic Auth is enforced by Apache (`docker/wsgi.conf` for `/app` and `/app/app/static`, `AuthUserFile /etc/apache2/.htpasswd`) for `/`, static files, API, and `/health`; Flask has no auth code.
- `docker/entrypoint.sh` regenerates `/etc/apache2/.htpasswd` at container start from `BASIC_AUTH_USER` / `BASIC_AUTH_PASSWORD` (compose defaults: `admin` / `changeme`; override via `.env`).
- TLS: `docker/apache-ssl.conf` listens on 443. Entrypoint uses mounted `/etc/apache2/ssl/server.crt` + `server.key` if present, otherwise generates a self-signed cert when `TLS_SELF_SIGNED=true` (compose default), enables `ssl` + `it-class-ssl` site, and with `HTTPS_REDIRECT=true` (default) redirects HTTP via generated `it-class-redirect.conf` to `https://<host>:<HTTPS_PUBLIC_PORT>`. `HTTPS_PUBLIC_PORT` comes from `APP_HTTPS_PORT` (default 8443). `TLS_SELF_SIGNED=false` without mounted certs leaves the app HTTP-only.
- `WSGIDaemonProcess it-class` is defined once in `docker/wsgi.conf` (global conf), not in vhosts; both vhosts reference `WSGIProcessGroup it-class`.
- Zabbix dashboard proxy: `docker/entrypoint.sh` writes `/etc/apache2/it-class-zabbix-proxy.conf` from `ZABBIX_UPSTREAM` (default `http://192.168.218.72:8010`), enabling `proxy`, `proxy_http`, `rewrite`, `headers`, `substitute`, `filter`. Both vhosts `IncludeOptional` it; every path except `/`, `/class/`, `/health`, `/api/`, `/static/` is reverse-proxied same-origin and protected by Basic Auth via `<LocationMatch>`. The `/class/` exclusion is required so Flask classroom pages are not sent to Zabbix. The proxy unsets `Accept-Encoding` for upstream and uses `mod_substitute` to inject `<style>.btn-kiosk, .header-kioskmode-controls { display: none !important; }</style>` before `</head>` in proxied HTML. The iframe uses the same-origin guest login URL so the Zabbix session cookie is first-party (otherwise iframe guest login fails with "not logged in") and HTTP Zabbix is not blocked as mixed content on HTTPS pages.
- Container healthcheck (`docker/healthcheck.py`) sends Basic credentials from env and uses `https://127.0.0.1/health` with an unverified context when the SSL site is enabled, else HTTP; failures print a short message to stderr and exit 1.
- Do NOT add Flask-side login/session auth unless asked; auth belongs at the Apache layer.

## Commands (PowerShell, from repo root)

- Local run: `.\.venv\Scripts\python.exe main.py`
- Install deps into venv: `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`
- Install dev deps (pytest, ruff): `.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt`
- Lint / tests: `.\.venv\Scripts\python.exe -m ruff check .`, `.\.venv\Scripts\python.exe -m pytest`
- Docker build + run: `docker compose up -d --build` -> https://localhost:8443 (self-signed cert by default; HTTP 8080 redirects to HTTPS; host ports via `APP_HTTPS_PORT`/`APP_PORT`)
- Docker logs / stop: `docker compose logs -f web`, `docker compose down`
- Test API in Docker: `curl.exe -k -u admin:changeme -X POST -H "X-Requested-With: XMLHttpRequest" https://localhost:8443/api/run/script-1`

## Docker / Apache gotchas

- `mod_wsgi==6.1.2` is intentionally NOT in `requirements.txt` (cannot install on Windows); the Dockerfile installs it separately and compiles it against Debian `apache2-dev`.
- `requirements.txt` pins Flask and its transitive dependencies; `requirements-dev.txt` pins pytest/ruff for local checks and CI.
- `wsgi.py` mounting in both vhosts is `WSGIScriptAlias / /app/wsgi.py`; static files are served by Apache from `/app/app/static/`.
- Code is copied into the image (no bind mount): rebuild after any code/template/static/script/config change.
- `docker/entrypoint.sh` must keep LF line endings (`.gitattributes` forces `*.sh eol=lf`); CRLF breaks `/bin/sh` in the container.
- Without credentials every URL (including `/health` and `/static/...`) returns 401; that is expected, healthcheck uses stored env creds.
- Behind a self-signed cert use `curl.exe -k` or `Invoke-WebRequest -SkipCertificateCheck` (PowerShell 7+); real certs are mounted into `/etc/apache2/ssl/server.crt` and `server.key` via a compose override.
- On this machine Docker CLI exists but the daemon may be stopped; launch `C:\Program Files\Docker\Docker\Docker Desktop.exe` and wait for `docker info` to succeed before building.

## Conventions

- Keep `requirements.txt` / `requirements-dev.txt` up to date whenever app or dev dependencies change.
- User-facing docs (`README.md`, `syncronize.md`) are in Russian; keep them in sync with run/install/auth/HTTPS changes.

## Environment quirk

- `git` is installed but not on `PATH` in non-interactive shells. Use `C:\Program Files\Git\cmd\git.exe` or prepend `C:\Program Files\Git\cmd` to `$env:Path`.
- Branch `main`; remote `origin` is `https://github.com/vict1968/it-class.git` (public).
