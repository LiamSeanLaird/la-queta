"""Content checks for the first two lessons, where most learners start."""

from __future__ import annotations

import json
import re
from pathlib import Path

LESSONS = Path(__file__).resolve().parent.parent / "content" / "lessons"


def _lesson(name: str) -> dict:
    return json.loads((LESSONS / name).read_text(encoding="utf-8"))


def _text(lesson: dict) -> str:
    parts = []
    for section in lesson["sections"]:
        parts.append(section.get("content", ""))
        for item in section.get("items", []):
            parts.append(item["catalan"])
        for row in section.get("rows", []):
            parts.extend(row)
    return "\n".join(parts)


def test_noun_gender_teaches_un_and_una_before_using_them():
    lesson = _lesson("01-noun-gender.json")
    first_un = next(
        i
        for i, section in enumerate(lesson["sections"])
        if any(item["catalan"].startswith("un ") for item in section.get("items", []))
    )
    teaching = lesson["sections"][first_un - 1]
    assert teaching["type"] == "text"
    assert "un " in teaching["content"] and "una " in teaching["content"]
    assert any(item.get("answer") == "una" for item in lesson["practice"])


def test_definite_articles_plural_rule_is_correct():
    lesson = _lesson("02-definite-articles.json")
    text = _text(lesson)
    assert "wait" not in text
    assert "la taula → les taules" in text
    assert "-a change it to -es" in text
    assert "la universitat" in text
    answers = {a for item in lesson["practice"] for a in item.get("answers", [])}
    assert "les taules" in answers


def test_practice_ids_are_unique_across_lessons():
    ids = [
        item["id"]
        for path in sorted(LESSONS.glob("*.json"))
        for lesson in [json.loads(path.read_text(encoding="utf-8"))]
        for item in lesson["practice"] + lesson.get("more_practice", [])
    ]
    assert len(ids) == len(set(ids))


def test_ser_vs_estar_uses_ser_for_where_places_are():
    lesson = _lesson("03-ser-vs-estar.json")
    notes = {
        item["catalan"]: item.get("note", "")
        for section in lesson["sections"]
        for item in section.get("items", [])
    }
    assert notes["On ets?"].endswith("- ser")
    assert notes["On és l'estació?"].endswith("- ser")
    station = next(item for item in lesson["practice"] if item["id"] == "se-p03")
    assert station["answer"] == "On és l'estació? (ser)"
    for item in lesson["practice"]:
        if item["kind"] == "multiple_choice":
            assert item["answer"] in item["options"]


def test_ser_vs_estar_teaches_the_idea_then_the_forms_then_the_words():
    sections = _lesson("03-ser-vs-estar.json")["sections"]
    headings = [s["content"] for s in sections if s["type"] == "heading"]
    assert headings == [
        "One English verb, two Catalan verbs",
        "Meet ser and estar",
        "Each verb changes with the person",
        "Saying where something is",
    ]
    # No conjugated form is shown before the lesson says that the verbs change.
    start = next(i for i, s in enumerate(sections) if s.get("content") == headings[2])
    before = set(re.findall(r"\w+", _text({"sections": sections[:start]}).lower()))
    assert not before & {"soc", "ets", "és", "som", "estic", "estàs", "està", "estem"}
    # Every form in one table, one row per verb, before any example sentence.
    forms = next(
        i for i, s in enumerate(sections) if s["type"] == "table" and i > start
    )
    table = sections[forms]
    assert [column["label"] for column in table["columns"]] == [
        "Verb", "I am", "you are", "he/she is", "we are", "you all are", "they are"
    ]
    assert table["rows"] == [
        ["ser", "soc", "ets", "és", "som", "sou", "són"],
        ["estar", "estic", "estàs", "està", "estem", "esteu", "estan"],
    ]
    first_example = next(i for i, s in enumerate(sections) if s["type"] == "examples")
    assert forms < first_example
    assert sections[-1] == {"type": "words"}


def test_lesson_table_rows_fill_every_column():
    for path in _lesson_files():
        for section in _lesson(path.name)["sections"]:
            if section["type"] == "table":
                for row in section["rows"]:
                    assert len(row) == len(section["columns"]), f"{path.name}: {row}"


def test_present_tense_rules_match_their_examples():
    lesson = _lesson("04-present-tense.json")
    text = _text(lesson)
    # The -er/-re model verb follows the stated endings: perd has no ending.
    for form in ["perdo", "perds", "perd", "perdem", "perdeu", "perden"]:
        assert form in text.split("\n")
    # Most -ir verbs take -eix-, except in the we and you-all forms.
    for form in ["llegeixo", "llegeixes", "llegeix", "llegim", "llegiu", "llegeixen"]:
        assert form in text.split("\n")
    notes = {
        item["catalan"]: item.get("note", "")
        for section in lesson["sections"]
        for item in section.get("items", [])
    }
    assert "formal" not in notes["parleu"] or "informal" in notes["parleu"]
    assert "vostè" in notes["parla"]
    answers = {item.get("answer") for item in lesson["practice"]}
    assert {"perd", "llegeixo", "llegim"} <= answers


def test_question_words_teaches_agreement_and_yes_no_questions():
    lesson = _lesson("05-question-words.json")
    text = _text(lesson)
    notes = {
        item["catalan"]: item.get("note", "")
        for section in lesson["sections"]
        for item in section.get("items", [])
    }
    # The t of quant is silent in Central Catalan.
    assert "KWANT" not in notes["quant / quanta?"]
    assert "Quants anys tens?" in text and "Quina hora és?" in text
    assert "Parles anglès?" in text
    assert "usar" not in text and "Pots explicar?" not in text
    answers = {item.get("answer") for item in lesson["practice"]}
    assert {"Quants", "Quina", "Parles anglès?", "Puc fer servir el bany?"} <= answers


def _word_forms(lesson: dict) -> set[str]:
    """Every single Catalan word in a lesson's `words` list, lowercased."""
    forms = set()
    for word in lesson["words"]:
        for part in word["catalan"].replace("/", " ").split():
            forms.add(part.lower())
    return forms


def test_noun_gender_words_cover_everything_the_test_asks_for():
    lesson = _lesson("01-noun-gender.json")
    forms = _word_forms(lesson)
    nouns = [w["catalan"] for w in lesson["words"] if w["catalan"].startswith(("el ", "la "))]
    # Nouns are listed with their article, so the gender is learned with the word.
    assert {"el gat", "la porta", "el cotxe", "la taula", "el pa", "la mà"} <= set(nouns)
    asked = []
    for item in lesson["practice"]:
        asked += item.get("answers", [])
        if item["kind"] == "cloze":
            asked.append(item["answer"])
        if item.get("speak"):
            asked.append(item["speak"])
        if item["kind"] == "multiple_choice" and item["answer"] not in {
            "Masculine",
            "Feminine",
        }:
            asked += item["options"]
        # Words the question names, like 'porta' (door).
        asked += re.findall(r"'([^']+)' \(", item.get("question", ""))
    missing = {
        token
        for phrase in asked
        for token in phrase.lower().split()
        if token not in forms
    }
    assert not missing
    # Every word in the list is also shown in a Learn example.
    examples = _text(lesson).lower()
    for word in lesson["words"]:
        for part in word["catalan"].split(" / "):
            assert part.lower() in examples, part


# Grammar words taught in lessons 1 and 2, allowed in any test without being
# listed again in each lesson's words.
GRAMMAR_WORDS = {"el", "la", "els", "les", "l'", "un", "una", "uns", "unes", "i", "de", "d'"}

# Names of people and places spelled the same in English, which a test may use
# without teaching them. Names spelled differently, like Londres, are words.
PROPER_NAMES = {"barcelona", "girona", "marta"}

# Multiple-choice answers that are English, so they ask for no Catalan word.
ENGLISH_ANSWERS = {
    "Masculine",
    "Feminine",
    "It contracts to l'",
    "No - 'parlo' already means 'I speak'",
    "Open",
    "Closed",
    "Free entry",
    "No smoking",
}

_EDGE_PUNCTUATION = ".,;:?!¿¡…«»\"()"


def _tokens(phrase: str) -> list[str]:
    """Lowercased words of a Catalan phrase, with a (ser)-style note removed."""
    phrase = re.sub(r"\([^)]*\)", " ", phrase)
    tokens = []
    for raw in phrase.replace("/", " ").split():
        token = raw.strip(_EDGE_PUNCTUATION).lower()
        if token and token != "-":
            tokens.append(token)
    return tokens


def _asked_phrases(lesson: dict, key: str = "practice") -> list[str]:
    """Every Catalan phrase the lesson's test asks the learner to produce or recognise."""
    asked = []
    for item in lesson.get(key, []):
        asked += item.get("answers", [])
        if item.get("speak"):
            asked.append(item["speak"])
        if item["kind"] == "cloze":
            asked.append(item["answer"])
        if item["kind"] == "multiple_choice" and item["answer"] not in ENGLISH_ANSWERS:
            asked.append(item["answer"])
        # Catalan signs quoted in a question, like «Obert».
        asked += re.findall(r"«([^»]+)»", item.get("question", ""))
    return asked


def _is_taught(token: str, forms: set[str]) -> bool:
    if token in forms or token in GRAMMAR_WORDS or token in PROPER_NAMES:
        return True
    # l'estació is taught if its parts are: the article and estació.
    parts = [p for p in re.split(r"(?<=')|-", token) if p]
    return len(parts) > 1 and all(_is_taught(p, forms) for p in parts)


def _lesson_files() -> list[Path]:
    return sorted(LESSONS.glob("*.json"))


def test_every_lesson_has_a_words_list():
    for path in _lesson_files():
        words = json.loads(path.read_text(encoding="utf-8")).get("words")
        assert words, path.name


def test_every_test_only_uses_words_its_lesson_teaches():
    for path in _lesson_files():
        lesson = json.loads(path.read_text(encoding="utf-8"))
        forms = set()
        for word in lesson["words"]:
            for token in _tokens(word["catalan"]):
                # dues-centes and l'esquerra teach the whole word and each of
                # its parts, so a cloze can blank just 'centes' or 'esquerra'.
                forms.add(token)
                forms.update(part for part in re.split(r"(?<=')|-", token) if part)
        missing = sorted(
            {
                token
                for phrase in _asked_phrases(lesson)
                for token in _tokens(phrase)
                if not _is_taught(token, forms)
            }
        )
        assert not missing, f"{path.name}: {missing}"


def test_every_listed_word_is_shown_on_the_learn_tab():
    for path in _lesson_files():
        lesson = json.loads(path.read_text(encoding="utf-8"))
        learn = _text(lesson).lower()
        for word in lesson["words"]:
            assert word["english"].strip(), f"{path.name}: {word}"
            for part in word["catalan"].split(" / "):
                assert part.lower() in learn, f"{path.name}: {part}"


def _strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from _strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from _strings(item)


def test_lessons_write_apostrophes_straight():
    # The course and the decks write l'estació and I'm with a straight
    # apostrophe, so the same word looks the same everywhere. A curly ’ is
    # only used to close a ‘quoted’ phrase.
    for path in _lesson_files():
        lesson = json.loads(path.read_text(encoding="utf-8"))
        for text in _strings(lesson):
            assert text.count("’") == text.count("‘"), f"{path.name}: {text}"


def _shown_forms(lesson: dict) -> set[str]:
    """Catalan forms a lesson shows: its words, its examples and its Catalan table cells."""
    phrases = [word["catalan"] for word in lesson["words"]]
    for section in lesson["sections"]:
        phrases += [item["catalan"] for item in section.get("items", [])]
        catalan_columns = [
            i for i, column in enumerate(section.get("columns", [])) if column.get("lang") == "ca"
        ]
        for row in section.get("rows", []):
            phrases += [row[i] for i in catalan_columns if i < len(row)]
    forms = set()
    for phrase in phrases:
        for token in _tokens(phrase):
            forms.add(token)
            forms.update(part for part in re.split(r"(?<=')|-", token) if part)
    return forms


def test_more_practice_answers_only_use_forms_already_shown():
    """More practice may put new words in a sentence, translated by its hint,
    but what the learner picks or types was shown in this lesson or an earlier one."""
    lessons = sorted(
        (json.loads(path.read_text(encoding="utf-8")) for path in _lesson_files()),
        key=lambda lesson: lesson["order"],
    )
    forms: set[str] = set()
    for lesson in lessons:
        forms |= _shown_forms(lesson)
        missing = sorted(
            {
                token
                for phrase in _asked_phrases(lesson, "more_practice")
                for token in _tokens(phrase)
                if not _is_taught(token, forms)
            }
        )
        assert not missing, f"{lesson['id']}: {missing}"


def test_more_practice_questions_are_complete():
    for path in _lesson_files():
        lesson = json.loads(path.read_text(encoding="utf-8"))
        for item in lesson.get("more_practice", []):
            assert item["kind"] in {
                "multiple_choice", "cloze", "type_in", "listen_choice", "listen_type", "speak"
            }, item
            assert item.get("explanation"), item
            if item["kind"] == "cloze":
                # The hint translates the whole sentence, new words included.
                assert "___" in item["prompt"] and item.get("hint"), item
            if item.get("options"):
                assert item["answer"] in item["options"], item
