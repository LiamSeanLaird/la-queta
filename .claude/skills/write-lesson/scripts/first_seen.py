#!/usr/bin/env python3
"""List the Catalan words each section of a lesson shows for the first time.

Usage: python3 first_seen.py content/lessons/03-ser-vs-estar.json

A word is new if no earlier lesson and no earlier section shows it. Catalan is
read from examples, table columns marked "ca" and the words list. Catalan inside
text and rule sections is not marked, so those are printed in full to check by eye.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path


def section_catalan(section: dict, lesson: dict) -> list[str]:
    if section["type"] == "examples":
        return [item["catalan"] for item in section.get("items", [])]
    if section["type"] == "table":
        columns = [i for i, c in enumerate(section["columns"]) if c.get("lang") == "ca"]
        labels = [section["columns"][i]["label"] for i in columns if len(columns) > 1]
        return labels + [row[i] for row in section["rows"] for i in columns]
    if section["type"] == "words":
        return [word["catalan"] for word in lesson.get("words", [])]
    return []


def ordered_sections(lesson: dict) -> list[dict]:
    """The sections as the Learn tab shows them: words first unless placed."""
    sections = lesson["sections"]
    if any(section["type"] == "words" for section in sections):
        return sections
    return [{"type": "words"}, *sections]


def tokens(phrases: list[str]) -> list[str]:
    """Lowercased words, in order, without repeats."""
    found = re.findall(r"[^\W\d_]+(?:·[^\W\d_]+)*", " ".join(phrases).lower())
    return list(dict.fromkeys(found))


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    path = Path(sys.argv[1])
    lesson = json.loads(path.read_text(encoding="utf-8"))
    known: set[str] = set()
    for other in path.parent.glob("*.json"):
        earlier = json.loads(other.read_text(encoding="utf-8"))
        if earlier["order"] < lesson["order"]:
            for section in ordered_sections(earlier):
                known.update(tokens(section_catalan(section, earlier)))

    for number, section in enumerate(ordered_sections(lesson), start=1):
        print(f"{number}. {section['type']}")
        if section.get("content"):
            print(f"   {section['content']}")
        new = [t for t in tokens(section_catalan(section, lesson)) if t not in known]
        if new:
            print(f"   new: {', '.join(new)}")
        known.update(new)


if __name__ == "__main__":
    main()
