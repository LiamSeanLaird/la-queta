"""Learn tab cards show what each lesson builds on instead of its summary."""

from __future__ import annotations

import html
import re

from app.extensions import db
from app.models import Lesson
from app.services.seed import seed_all


def _register(client) -> None:
    response = client.post(
        "/api/auth/register",
        json={"handle": "builder", "email": "builder@example.com", "password": "password1"},
    )
    assert response.status_code == 201


def _card(page: str, lesson_id: str) -> str:
    card = re.search(rf'<a class="list-row" href="/lessons/{lesson_id}">(.*?)</a>', page, re.S)
    assert card, lesson_id
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", card.group(1))).split())


def test_cards_show_what_they_build_on_not_the_summary(migrated_app, migrated_client):
    with migrated_app.app_context():
        seed_all()
        summaries = {lesson.id: lesson.summary for lesson in db.session.scalars(db.select(Lesson))}
    _register(migrated_client)
    page = migrated_client.get("/levels/a1").get_data(as_text=True)

    assert _card(page, "noun-gender") == "Noun Gender Todo"
    assert _card(page, "health") == "Health & Pharmacy Builds on Noun Gender Todo"
    assert _card(page, "time-calendar") == (
        "Time & Calendar Builds on Definite Articles and Numbers Todo"
    )
    for lesson_id, summary in summaries.items():
        assert html.escape(summary) not in _card(page, lesson_id), lesson_id

    total = len(migrated_client.get("/api/lessons/numbers").get_json()["practice"])
    response = migrated_client.post(
        "/api/lessons/numbers/complete",
        json={"exercises_correct": total, "exercises_total": total},
    )
    assert response.status_code == 200
    page = migrated_client.get("/levels/a1").get_data(as_text=True)
    assert _card(page, "time-calendar") == (
        "Time & Calendar Builds on Definite Articles and Numbers ✓ (done) Todo"
    )
    # The public list keeps the summaries.
    public = migrated_client.get("/lessons").get_data(as_text=True)
    assert html.escape(summaries["time-calendar"]) in public
