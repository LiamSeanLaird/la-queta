"""The links between lessons: each lesson's `builds_on` in content/lessons/*.json.

These check that the links form a path every learner can follow, and that each one
names something both lessons really contain. Whether a link is needed at all is a
judgement: the skip test in .claude/skills/write-lesson/SKILL.md.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

LESSONS_DIR = Path(__file__).resolve().parent.parent / "content" / "lessons"


def _lessons() -> dict[str, dict]:
    """Lesson id -> lesson, in course order."""
    rows = [json.loads(p.read_text(encoding="utf-8")) for p in LESSONS_DIR.glob("*.json")]
    return {row["id"]: row for row in sorted(rows, key=lambda row: row["order"])}


def _direct(lesson: dict) -> list[str]:
    return [link["lesson"] for link in lesson["builds_on"]]


def _chain(lesson_id: str, lessons: dict[str, dict]) -> set[str]:
    """Every lesson this one builds on, directly or through another."""
    found: set[str] = set()
    todo = _direct(lessons[lesson_id])
    while todo:
        current = todo.pop()
        if current not in found:
            found.add(current)
            todo += _direct(lessons[current])
    return found


def _learn_text(lesson: dict) -> str:
    """Everything the Learn tab's sections show, without the words list."""
    parts = []
    for section in lesson["sections"]:
        parts.append(section.get("content", ""))
        for item in section.get("items", []):
            parts += [item["catalan"], item["english"], item.get("note") or ""]
        parts += [column["label"] for column in section.get("columns", [])]
        for row in section.get("rows", []):
            parts += row
    return "\n".join(parts)


def test_every_link_is_complete_and_points_to_another_lesson():
    lessons = _lessons()
    for lesson_id, lesson in lessons.items():
        assert isinstance(lesson["foundation"], bool), lesson_id
        targets = _direct(lesson)
        assert len(targets) == len(set(targets)), f"{lesson_id}: repeated link"
        for link in lesson["builds_on"]:
            assert set(link) == {"lesson", "uses", "why"}, f"{lesson_id}: {link}"
            assert link["lesson"] in lessons, f"{lesson_id}: no lesson {link['lesson']}"
            assert link["why"].strip() and link["uses"], f"{lesson_id}: {link}"


def test_a_lesson_only_builds_on_earlier_lessons():
    # This also rules out loops, and a lesson that builds on itself.
    lessons = _lessons()
    for lesson_id, lesson in lessons.items():
        for target in _direct(lesson):
            assert lessons[target]["order"] < lesson["order"], f"{lesson_id} -> {target}"


def test_every_lesson_can_be_reached_by_finishing_ready_ones():
    lessons = _lessons()
    done: set[str] = set()
    while True:
        ready = [i for i in lessons if i not in done and set(_direct(lessons[i])) <= done]
        if not ready:
            break
        done.add(ready[0])
    assert done == set(lessons), f"never ready: {sorted(set(lessons) - done)}"


def test_no_link_repeats_one_already_in_the_chain():
    lessons = _lessons()
    for lesson_id, lesson in lessons.items():
        for target in _direct(lesson):
            others = [other for other in _direct(lesson) if other != target]
            through = {found for other in others for found in _chain(other, lessons)}
            assert target not in through, f"{lesson_id} already builds on {target}"


def test_lessons_only_build_on_foundations():
    lessons = _lessons()
    for lesson_id, lesson in lessons.items():
        for target in _direct(lesson):
            assert lessons[target]["foundation"], f"{lesson_id} -> {target}"


def test_both_lessons_contain_what_a_link_says_it_uses():
    lessons = _lessons()
    for lesson_id, lesson in lessons.items():
        for link in lesson["builds_on"]:
            for used in link["uses"]:
                pattern = re.compile(rf"(?<!\w){re.escape(used)}" + ("" if used.endswith("'") else r"(?!\w)"))
                for side in (lesson_id, link["lesson"]):
                    assert pattern.search(_learn_text(lessons[side])), (
                        f"{lesson_id} -> {link['lesson']}: {used!r} is not in {side}"
                    )


def test_lessons_do_not_assume_lessons_outside_their_chain():
    # Learners can open any lesson, so "You know ..." needs a link behind it.
    lessons = _lessons()
    for lesson_id, lesson in lessons.items():
        text = _learn_text(lesson)
        if not lesson["builds_on"]:
            assert not re.search(r"[Yy]ou (already |now )?(know|learned|saw)\b", text), lesson_id
        chain = _chain(lesson_id, lessons)
        for other_id, other in lessons.items():
            # One-word titles, like Work, are also ordinary words.
            if other_id != lesson_id and other_id not in chain and " " in other["title"]:
                assert other["title"] not in text, f"{lesson_id} mentions {other['title']}"
