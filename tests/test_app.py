from unittest.mock import patch

import pytest

import app as app_module
from app import _truncate_output, build_script_env, create_app, find_bash
from app.script_catalog import SCRIPTS, SCRIPTS_BY_ID, SCRIPTS_DIR

API_HEADERS = {"X-Requested-With": "XMLHttpRequest"}


@pytest.fixture()
def client():
    flask_app = create_app()
    flask_app.config.update(TESTING=True)
    return flask_app.test_client()


def test_index_renders_nine_buttons(client):
    response = client.get("/")
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert "Состояние класса" in html
    assert 'class="workspace"' in html
    assert 'class="dashboard-frame"' in html
    assert (
        'src="/index.php?enter=guest&amp;request='
        'zabbix.php%3Faction%3Ddashboard.view%26dashboardid%3D419%26kiosk%3D1"'
    ) in html
    assert 'id="output-modal"' in html
    assert html.count('class="script-button"') == 9
    for script in SCRIPTS:
        assert script["title"] in html


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_catalog_matches_script_files():
    assert len(SCRIPTS) == 9
    assert len({script["id"] for script in SCRIPTS}) == 9
    disk_files = sorted(path.name for path in SCRIPTS_DIR.glob("*.sh"))
    catalog_files = sorted(script["file"] for script in SCRIPTS)
    assert disk_files == catalog_files


def test_run_requires_csrf_header(client):
    response = client.post("/api/run/script-1")
    assert response.status_code == 403
    assert response.get_json()["ok"] is False


def test_run_unknown_script_returns_404(client):
    response = client.post("/api/run/no-such-script", headers=API_HEADERS)
    assert response.status_code == 404
    assert response.get_json()["ok"] is False


def test_script_env_excludes_credentials(monkeypatch):
    monkeypatch.setenv("BASIC_AUTH_USER", "admin")
    monkeypatch.setenv("BASIC_AUTH_PASSWORD", "secret")
    env = build_script_env()
    assert "BASIC_AUTH_USER" not in env
    assert "BASIC_AUTH_PASSWORD" not in env
    assert env["PATH"]


def test_truncate_output():
    text = "x" * 50
    result = _truncate_output(text, limit=20)
    assert len(result) <= 20
    assert "обрезан" in result
    assert _truncate_output("short", limit=20) == "short"


def test_bash_launch_error_returns_json(client, tmp_path, monkeypatch):
    monkeypatch.setattr(app_module, "find_bash", lambda: str(tmp_path / "missing-bash"))
    response = client.post("/api/run/script-1", headers=API_HEADERS)
    assert response.status_code == 500
    data = response.get_json()
    assert data["ok"] is False
    assert "Не удалось запустить Bash" in data["output"]


@pytest.mark.skipif(find_bash() is None, reason="bash is not available")
def test_run_script_returns_output(client):
    response = client.post("/api/run/script-1", headers=API_HEADERS)
    assert response.status_code == 200
    data = response.get_json()
    assert data["ok"] is True
    assert data["returncode"] == 0
    assert "Привет" in data["output"]


@pytest.mark.skipif(find_bash() is None, reason="bash is not available")
def test_timeout_stops_script(client, tmp_path, monkeypatch):
    script = tmp_path / "sleep.sh"
    script.write_bytes(b"#!/usr/bin/env bash\nsleep 30\n")
    monkeypatch.setattr(app_module, "SCRIPTS_DIR", tmp_path)
    monkeypatch.setattr(app_module, "SCRIPT_TIMEOUT_SECONDS", 0.3)
    monkeypatch.setitem(
        SCRIPTS_BY_ID,
        "script-1",
        {"id": "script-1", "title": "Тест", "file": "sleep.sh"},
    )

    with patch.object(
        app_module,
        "_terminate_process_tree",
        wraps=app_module._terminate_process_tree,
    ) as spy:
        response = client.post("/api/run/script-1", headers=API_HEADERS)

    assert response.status_code == 200
    data = response.get_json()
    assert data["ok"] is False
    assert data["returncode"] is None
    assert "не завершился" in data["output"]
    spy.assert_called_once()
