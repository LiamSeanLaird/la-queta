"""Local testing tools: change progress without doing the work."""

from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import delete, select

from app.extensions import db
from app.models import Lesson, User, UserLessonProgress
from app.services.errors import ServiceError
from app.services.lessons import lesson_stars


def set_lesson_stars(user: User, lesson_id: str, stars: object) -> dict:
    """Make `lesson_id` not done (`stars` 0) or done with 1 to 3 stars.

    The stored score is the best one that still gives that many stars, so the
    lesson page shows a believable "X of N right first time".
    """
    lesson = db.session.get(Lesson, lesson_id)
    if lesson is None:
        raise ServiceError("Lesson not found", 404)
    if isinstance(stars, bool) or stars not in (0, 1, 2, 3):
        raise ServiceError("stars must be 0, 1, 2 or 3", 400)

    where = (
        UserLessonProgress.user_id == user.id,
        UserLessonProgress.lesson_id == lesson.id,
    )
    if stars == 0:
        db.session.execute(delete(UserLessonProgress).where(*where))
        db.session.commit()
        return {"lesson_id": lesson.id, "stars": 0}

    total = len(lesson.practice_json or [])
    scores = [n for n in range(total + 1) if lesson_stars(True, n, total) == stars]
    if not scores:
        raise ServiceError(f"This lesson cannot score {stars} stars", 400)

    progress = db.session.scalar(select(UserLessonProgress).where(*where))
    if progress is None:
        progress = UserLessonProgress(user_id=user.id, lesson_id=lesson.id)
        db.session.add(progress)
    progress.completed = True
    progress.exercises_correct = total
    progress.exercises_total = total
    progress.best_first_try = max(scores)
    progress.completed_at = progress.completed_at or datetime.now(timezone.utc)
    db.session.commit()
    return {"lesson_id": lesson.id, "stars": stars}
