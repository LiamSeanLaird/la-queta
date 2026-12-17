"""Local testing tools: change progress without doing the work."""

from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import delete, select

from app.extensions import db
from app.models import Lesson, User, UserLessonProgress
from app.services.auth import register_user
from app.services.errors import ServiceError
from app.services.lessons import lesson_stars, list_lessons_for_level

# Test learners for "Sign in as": name -> lessons done, in course order.
TEST_LEARNERS = {"New": 0, "Started": 3, "Half way": 10, "Finished": 20}
TEST_PASSWORD = "password1"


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


def test_learner(name: str) -> User:
    """The test learner `name`, created if needed and reset to their stage.

    They have done the first lessons of the A1 course in order (stars cycle
    3, 2, 3 so the Learn tab shows a mix) and nothing else. Their email is
    e.g. half-way@example.com and the password TEST_PASSWORD, so the normal
    sign-in form works for them too.
    """
    if name not in TEST_LEARNERS:
        raise ServiceError("Unknown test learner", 404)
    email = f"{name.lower().replace(' ', '-')}@example.com"
    user = db.session.scalar(select(User).where(User.email == email))
    if user is None:
        user = register_user(f"Test {name}", email, TEST_PASSWORD)

    db.session.execute(delete(UserLessonProgress).where(UserLessonProgress.user_id == user.id))
    db.session.commit()
    lessons = list_lessons_for_level(None, "a1")[: TEST_LEARNERS[name]]
    for index, lesson in enumerate(lessons):
        set_lesson_stars(user, lesson["id"], 2 if index % 3 == 1 else 3)
    return user
