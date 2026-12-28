import os
import subprocess
import sys

from flask import Flask, jsonify, render_template

from .script_catalog import (
    BASE_DIR,
    SCRIPTS,
    SCRIPTS_BY_ID,
    SCRIPTS_DIR,
    SCRIPT_TIMEOUT_SECONDS,
)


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

        env = os.environ.copy()
        env["PYTHONUTF8"] = "1"
        env["PYTHONIOENCODING"] = "utf-8"

        try:
            completed = subprocess.run(
                [sys.executable, str(script_path)],
                cwd=BASE_DIR,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=SCRIPT_TIMEOUT_SECONDS,
                env=env,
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
