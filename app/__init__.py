import os
import shutil
import signal
import subprocess
from pathlib import Path

from flask import Flask, abort, jsonify, render_template, request

from .classroom_catalog import BUILDINGS, CLASSROOMS
from .classroom_catalog import TITLE as HOME_TITLE
from .script_catalog import (
    BASE_DIR,
    SCRIPT_MAX_OUTPUT_CHARS,
    SCRIPT_TIMEOUT_SECONDS,
    SCRIPTS,
    SCRIPTS_BY_ID,
    SCRIPTS_DIR,
)

CSRF_HEADER_NAME = "X-Requested-With"
CSRF_HEADER_VALUE = "XMLHttpRequest"

# Only this allowlist is passed to child scripts, so credentials such as
# BASIC_AUTH_USER / BASIC_AUTH_PASSWORD never leak into their environment.
_SCRIPT_ENV_KEYS = (
    "PATH",
    "HOME",
    "LANG",
    "LC_ALL",
    "LC_CTYPE",
    "TERM",
    "TMPDIR",
    "TMP",
    "TEMP",
    "SYSTEMROOT",
    "WINDIR",
    "COMSPEC",
    "PATHEXT",
    "USERPROFILE",
)
_TRUNCATION_SUFFIX = "\n… (вывод обрезан)"


def build_script_env() -> dict[str, str]:
    """Return a minimal, secret-free environment for child scripts."""
    env = {key: os.environ[key] for key in _SCRIPT_ENV_KEYS if key in os.environ}
    env.setdefault("PATH", os.defpath)
    return env


def _truncate_output(text: str, limit: int = SCRIPT_MAX_OUTPUT_CHARS) -> str:
    if len(text) <= limit:
        return text
    if limit <= len(_TRUNCATION_SUFFIX):
        return text[:limit]
    return text[: limit - len(_TRUNCATION_SUFFIX)] + _TRUNCATION_SUFFIX


def _terminate_process_tree(process: subprocess.Popen[str]) -> None:
    if os.name == "nt":
        try:
            subprocess.run(
                ["taskkill", "/F", "/T", "/PID", str(process.pid)],
                capture_output=True,
                timeout=5,
                check=False,
            )
        except (OSError, subprocess.SubprocessError):
            pass
        if process.poll() is None:
            process.kill()
        return

    try:
        os.killpg(os.getpgid(process.pid), signal.SIGKILL)
    except OSError:
        if process.poll() is None:
            process.kill()


def find_bash() -> str | None:
    candidates = []
    env_bash = os.environ.get("BASH_BIN")
    if env_bash:
        candidates.append(env_bash)

    if os.name == "nt":
        # Prefer Git Bash over the WSL stub in System32 (which fails without a distro).
        candidates.extend(
            [
                r"C:\Program Files\Git\bin\bash.exe",
                r"C:\Program Files\Git\usr\bin\bash.exe",
            ]
        )

    found = shutil.which("bash")
    if found and found not in candidates:
        candidates.append(found)

    if os.name == "nt":
        candidates.append(r"C:\Windows\System32\bash.exe")

    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            return candidate
    return None


def create_app() -> Flask:
    app = Flask(__name__)

    @app.get("/")
    def index():
        return render_template(
            "index.html",
            title=HOME_TITLE,
            buildings=BUILDINGS,
        )

    @app.get("/class/<int:building>/<int:room>")
    def classroom(building: int, room: int):
        if (building, room) not in CLASSROOMS:
            abort(404)
        building_name = next(
            item["name"] for item in BUILDINGS if item["number"] == building
        )
        return render_template(
            "classroom.html",
            building=building,
            building_name=building_name,
            room=room,
            scripts=SCRIPTS,
        )

    @app.get("/health")
    def health():
        return jsonify(status="ok")

    @app.post("/api/run/<script_id>")
    def run_script(script_id: str):
        # A custom header cannot be sent cross-origin without a CORS preflight,
        # which Apache never allows, so this blocks cross-site POSTs.
        if request.headers.get(CSRF_HEADER_NAME) != CSRF_HEADER_VALUE:
            return jsonify(
                ok=False,
                output=(
                    "Запрос отклонён: требуется заголовок "
                    f"{CSRF_HEADER_NAME}: {CSRF_HEADER_VALUE}."
                ),
            ), 403

        script = SCRIPTS_BY_ID.get(script_id)
        if script is None:
            return jsonify(ok=False, output="Скрипт не найден."), 404

        script_path = (SCRIPTS_DIR / script["file"]).resolve()
        if SCRIPTS_DIR.resolve() not in script_path.parents or not script_path.is_file():
            return jsonify(
                ok=False,
                output=f"Файл скрипта не найден: scripts/{script['file']}",
            ), 404

        bash_path = find_bash()
        if bash_path is None:
            return jsonify(
                ok=False,
                output=(
                    "Bash не найден. Установите bash или задайте переменную "
                    "окружения BASH_BIN с путём к исполняемому файлу."
                ),
            ), 500

        popen_kwargs: dict[str, object] = {}
        if os.name == "nt":
            popen_kwargs["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
        else:
            popen_kwargs["start_new_session"] = True

        try:
            process = subprocess.Popen(
                [bash_path, str(script_path)],
                cwd=BASE_DIR,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                errors="replace",
                env=build_script_env(),
                **popen_kwargs,
            )
        except OSError as exc:
            return jsonify(
                ok=False,
                returncode=None,
                output=f"Не удалось запустить Bash: {exc}",
            ), 500

        try:
            stdout, stderr = process.communicate(timeout=SCRIPT_TIMEOUT_SECONDS)
        except subprocess.TimeoutExpired:
            _terminate_process_tree(process)
            try:
                process.communicate(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.communicate()
            return jsonify(
                ok=False,
                returncode=None,
                output=(
                    f"Скрипт не завершился за {SCRIPT_TIMEOUT_SECONDS} с "
                    "и был остановлен."
                ),
            )

        parts = []
        if stdout.strip():
            parts.append(stdout.rstrip())
        if stderr.strip():
            parts.append("stderr:\n" + stderr.rstrip())

        output = "\n".join(parts) if parts else "(скрипт не вывел данных)"
        return jsonify(
            ok=process.returncode == 0,
            returncode=process.returncode,
            output=_truncate_output(output),
        )

    return app
