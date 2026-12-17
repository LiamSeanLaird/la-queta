"""Local testing tools: absent unless DEV_TOOLS is on."""

from __future__ import annotations

import pytest
from flask_migrate import upgrade

from app import create_app
from app.config import Config
from app.extensions import db
from app.models import UserLessonProgress
from app.services.seed import seed_all

LESSON = "noun-gender"


def test_dev_tools_are_off_unless_asked_for(monkeypatch):
    monkeypatch.delenv("LA_QUETA_DEV_TOOLS", raising=False)
    import importlib

    import app.config

    assert importlib.reload(app.config).Config.DEV_TOOLS is False


def test_off_means_no_routes_and_no_toggle(migrated_app, migrated_client):
    assert not migrated_app.config["DEV_TOOLS"]
    assert not any(rule.rule.startswith("/dev") for rule in migrated_app.url_map.iter_rules())
    with migrated_app.app_context():
        seed_all()
    migrated_client.post(
        "/api/auth/register",
        json={"handle": "off", "email": "off@example.com", "password": "password1"},
    )
    response = migrated_client.post(f"/dev/lessons/{LESSON}/stars", json={"stars": 3})
    assert response.status_code == 404
    assert migrated_client.post("/dev/sign-in-as", data={"learner": "New"}).status_code == 404
    migrated_client.post("/api/auth/logout")
    assert "dev-sign-in" not in migrated_client.get("/signin").get_data(as_text=True)
    for path in ("/levels/a1", f"/lessons/{LESSON}", "/"):
        page = migrated_client.get(path, follow_redirects=True).get_data(as_text=True)
        assert "dev-toggle" not in page and "data-dev-lesson" not in page, path


@pytest.fixture
def dev_client():
    app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
                      "PUBLIC_BASE_URL": "", "DEV_TOOLS": True})
    with app.app_context():
        upgrade()
        seed_all()
    return app, app.test_client()


def test_on_sets_any_lesson_to_any_star_count(dev_client):
    app, client = dev_client
    assert client.post(f"/dev/lessons/{LESSON}/stars", json={"stars": 3}).status_code == 401
    body = client.post(
        "/api/auth/register",
        json={"handle": "tester", "email": "tester@example.com", "password": "password1"},
    ).get_json()

    page = client.get("/levels/a1").get_data(as_text=True)
    assert 'id="dev-toggle"' in page
    assert f'data-dev-lesson="{LESSON}" data-dev-stars="3"' in page

    for stars in (3, 2, 1):
        response = client.post(f"/dev/lessons/{LESSON}/stars", json={"stars": stars})
        assert response.status_code == 200
        lesson = client.get(f"/api/lessons/{LESSON}").get_json()
        assert (lesson["completed"], lesson["stars"]) == (True, stars)
        assert 0 <= lesson["best_first_try"] <= len(lesson["practice"])

    assert client.post(f"/dev/lessons/{LESSON}/stars", json={"stars": 0}).status_code == 200
    lesson = client.get(f"/api/lessons/{LESSON}").get_json()
    assert (lesson["completed"], lesson["stars"]) == (False, 0)
    with app.app_context():
        assert db.session.query(UserLessonProgress).filter_by(user_id=body["id"]).count() == 0

    for bad in (4, -1, "3", True, None):
        response = client.post(f"/dev/lessons/{LESSON}/stars", json={"stars": bad})
        assert response.status_code == 400, bad
    assert client.post("/dev/lessons/nope/stars", json={"stars": 1}).status_code == 404


def test_sign_in_as_a_test_learner_resets_them_to_their_stage(dev_client):
    _, client = dev_client
    page = client.get("/signin").get_data(as_text=True)
    assert 'name="learner" value="Half way"' in page

    response = client.post("/dev/sign-in-as", data={"learner": "Half way"})
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/levels/a1")
    lessons = client.get("/api/levels/a1/lessons").get_json()["lessons"]
    assert [row["completed"] for row in lessons] == [True] * 10 + [False] * 10
    assert {row["stars"] for row in lessons[:10]} == {2, 3}

    # Progress made since is undone by signing in as them again.
    client.post(f"/dev/lessons/{lessons[15]['id']}/stars", json={"stars": 3})
    client.post("/dev/sign-in-as", data={"learner": "Half way"})
    lessons = client.get("/api/levels/a1/lessons").get_json()["lessons"]
    assert sum(row["completed"] for row in lessons) == 10

    # The normal sign-in form works for them too.
    client.post("/api/auth/logout")
    response = client.post(
        "/api/auth/login", json={"email": "half-way@example.com", "password": "password1"}
    )
    assert response.status_code == 200
    assert client.post("/dev/sign-in-as", data={"learner": "Nobody"}).status_code == 404
