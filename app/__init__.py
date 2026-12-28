import os
import shutil
import subprocess
from pathlib import Path

from flask import Flask, jsonify, render_template

from .script_catalog import (
    BASE_DIR,
    SCRIPTS,
    SCRIPTS_BY_ID,
    SCRIPTS_DIR,
    SCRIPT_TIMEOUT_SECONDS,
)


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
        return render_template("index.html", scripts=SCRIPTS)

    @app.get("/health")
    def health():
        return jsonify(status="ok")

    @app.post("/api/run/<script_id>")
    def run_script(script_id: str):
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

        try:
            completed = subprocess.run(
                [bash_path, str(script_path)],
                cwd=BASE_DIR,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=SCRIPT_TIMEOUT_SECONDS,
                env=os.environ.copy(),
            )
        except subprocess.TimeoutExpired:
            return jsonify(
                ok=False,
                returncode=None,
                output=(
                    f"Скрипт не завершился за {SCRIPT_TIMEOUT_SECONDS} с "
                    "и был остановлен."
                ),
            )

        parts = []
        if completed.stdout.strip():
            parts.append(completed.stdout.rstrip())
        if completed.stderr.strip():
            parts.append("stderr:\n" + completed.stderr.rstrip())

        output = "\n".join(parts) if parts else "(скрипт не вывел данных)"
        return jsonify(
            ok=completed.returncode == 0,
            returncode=completed.returncode,
            output=output,
        )

    return app
