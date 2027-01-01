from unittest.mock import patch

import pytest
from flask import template_rendered

import app as app_module
from app import _truncate_output, build_script_env, create_app, find_bash
from app.classroom_catalog import BUILDINGS, CLASSROOMS, ROOMS_BY_BUILDING
from app.script_catalog import SCRIPTS, SCRIPTS_BY_ID, SCRIPTS_DIR

API_HEADERS = {"X-Requested-With": "XMLHttpRequest"}

EXPECTED_BUILDINGS = [
    (1, "КОРПУС УК1", [101, 104, 211, 302, 311]),
    (2, "КОРПУС УК2", []),
    (3, "КОРПУС УК3", [111, 104, 302, 345]),
    (4, "КОРПУС УК4", [110]),
    (5, "КОРПУС УК5", [107, 104, 211, 302]),
    (6, "КОРПУС УК6", [102]),
]


@pytest.fixture()
def client():
    flask_app = create_app()
    flask_app.config.update(TESTING=True)
    return flask_app.test_client()


@pytest.fixture()
def rendered_templates():
    templates = []

    def record(sender, template, context, **extra):
        templates.append((template.name, dict(context)))

    template_rendered.connect(record)
    try:
        yield templates
    finally:
        template_rendered.disconnect(record)


def test_classroom_catalog_matches_required_structure():
    assert [(b["number"], b["name"], b["rooms"]) for b in BUILDINGS] == EXPECTED_BUILDINGS
    for building in BUILDINGS:
        assert isinstance(building["number"], int)
        for room in building["rooms"]:
            assert isinstance(room, int)
    assert ROOMS_BY_BUILDING == {
        1: frozenset({101, 104, 211, 302, 311}),
        2: frozenset(),
        3: frozenset({111, 104, 302, 345}),
        4: frozenset({110}),
        5: frozenset({107, 104, 211, 302}),
        6: frozenset({102}),
    }
    assert len(CLASSROOMS) == 15
    assert (3, 111) in CLASSROOMS
    assert (1, 111) not in CLASSROOMS
    assert (2, 101) not in CLASSROOMS


def test_home_page_lists_buildings_and_rooms(client):
    response = client.get("/")
    assert response.status_code == 200
    html = response.get_data(as_text=True)

    assert "<title>КОМПЬЮТЕРНЫЕ КЛАССЫ 1173</title>" in html
    assert "<h1>КОМПЬЮТЕРНЫЕ КЛАССЫ 1173</h1>" in html
    assert '<a class="home-button" href="/">НА ГЛАВНУЮ</a>' in html
    assert html.count('class="building"') == 6
    assert html.count('class="room-button"') == 15
    assert "dashboard-frame" not in html

    for number, building_name, rooms in EXPECTED_BUILDINGS:
        assert f"<h2>{building_name}</h2>" in html
        for room in rooms:
            assert (
                f'<a class="room-button" href="/class/{number}/{room}">{room}</a>' in html
            )


def test_classroom_page_renders_dashboard_and_scripts(client):
    response = client.get("/class/1/101")
    assert response.status_code == 200
    html = response.get_data(as_text=True)

    assert "<title>СОСТОЯНИЕ КЛАССА 101</title>" in html
    assert "<h1>СОСТОЯНИЕ КЛАССА 101</h1>" in html
    assert '<a class="home-button" href="/">НА ГЛАВНУЮ</a>' in html
    assert 'class="page" data-building="1" data-room="101"' in html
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


def test_classroom_context_passes_integer_building_and_room(client, rendered_templates):
    response = client.get("/class/3/104")
    assert response.status_code == 200
    template_name, context = rendered_templates[-1]
    assert template_name == "classroom.html"
    assert type(context["building"]) is int
    assert context["building"] == 3
    assert type(context["room"]) is int
    assert context["room"] == 104


def test_every_known_classroom_route_renders(client):
    for building, room in sorted(CLASSROOMS):
        response = client.get(f"/class/{building}/{room}")
        assert response.status_code == 200
        assert f"СОСТОЯНИЕ КЛАССА {room}" in response.get_data(as_text=True)


def test_unknown_classroom_returns_404(client):
    assert client.get("/class/1/999").status_code == 404
    assert client.get("/class/2/101").status_code == 404
    assert client.get("/class/1/111").status_code == 404
    assert client.get("/class/101").status_code == 404
    assert client.get("/class/abc/101").status_code == 404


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
