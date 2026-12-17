---
name: write-lesson
description: Write, restructure or review a La Queta lesson (content/lessons/*.json) so that each step builds on the one before it - map the building blocks first, order them by what depends on what, then write the sections, words and test, and link it only to the lessons it really builds on. Use whenever creating a lesson, rewriting or reordering one, adding to its Learn tab, words, test or `builds_on` links, or when asked to review, check or improve a lesson or say why it is confusing, even if the skill is not named.
---

# Write a lesson

The reader is a complete beginner who reads the Learn tab once, top to bottom, then takes the test.
A lesson works when every line uses only what the reader already knows, plus one new thing.
So decide the order before writing any lesson text: list the building blocks, then compose them into the full concept.

## Modes

- **Write** (a new lesson) or **restructure** (an existing one): follow steps 1 to 5.
- **Review**: build the map in step 2 from the lesson as it stands, run step 4, and report the findings.
  Do not edit the lesson until the user agrees.

## 1. Find what the reader already knows

A learner can open any lesson, in any order.
So the reader knows English, what the lessons in this lesson's `builds_on` teach (and the lessons those build on), and nothing else.
A lower `order` is not enough, and vocab decks do not count.
Read the target lesson and every lesson in that chain.

## 2. Map the building blocks

Write down, in one sentence, what the reader can do after the lesson.
Then work backwards: what must they know to do that, and what must they know before that?
Stop when a block needs only English or a lesson this one builds on.

Put the blocks in a table, in teaching order:

| # | Block (one idea) | Needs | Taught by |
|---|---|---|---|
| 1 | Catalan splits 'to be' into two verbs | English | two English sentences |
| 2 | ser = what it is, estar = how it is now | 1 | two rules, English examples |
| 3 | each verb changes with the person | 2 | am / are / is, then soc / estic |
| 4 | where something is: ser + a | 2, 3 | rule, then examples |
| 5 | all the forms together | 2, 3 | side-by-side table |
| 6 | the words the test uses | 2, 3 | words list |

Check the map:

- A block's "Needs" holds only English, lessons in `builds_on`, or blocks above it.
- A block with "and" in it is usually two blocks. Split it.
- A block that no later block and no test question needs is cut.

**The words list is a block like any other, so its place follows from the map.**
If the rest of the lesson is built from the words, they go first: in a shopping lesson, 'Quant costa?' is what everything else uses.
If the words only make sense once an idea is taught, they go after it: 'soc' and 'estic' mean nothing before ser and estar.

### Decide which lessons it builds on

A link tells learners "do that one first", so a false link sends them the wrong way.
Start from no links and make each one earn its place.
Never add a link because two lessons share a topic, some words or a kind of grammar, because one comes first in the course, or so that the course map looks connected.
A lesson that builds on nothing is a good result, and most topic lessons should.

**The skip test.** Suppose the learner skipped lesson A.
Find the exact rule, step or test question in this lesson that they could not follow or answer from this lesson alone.

- You cannot point to one: there is no link.
- One short gloss would fix it, such as "'tinc' means 'I have'": write the gloss. There is no link.
- It needs an idea that takes its own lesson to teach, such as noun gender: that is a link.

Write each link in the lesson's JSON:

```json
"builds_on": [
  {
    "lesson": "numbers",
    "uses": ["dues", "tres"],
    "why": "saying the hour is Són les + a number"
  }
]
```

- `uses`: words or terms that A teaches and this lesson relies on. They must appear on both Learn tabs, but appearing in both does not prove a link. The skip test does.
- `why`: what the learner does in this lesson that needs A. If all you can write is "both are about verbs" or "it helps", delete the link.
- List direct links only. If Articles builds on Noun gender, a lesson that builds on Articles does not list Noun gender.
- Link only to lessons with `"foundation": true`. If a topic seems to need another topic, explain the shared words again.

**Then check each link a second time, trying to remove it.**
Open both lessons, reread the line you pointed to, and argue that the learner could manage without A.
Keep the link only if that argument fails.
Also check the other way: does any line use an idea that neither this lesson nor its links teach?

Examples from this course:

| Link | Verdict | Reason |
|---|---|---|
| Time builds on Numbers | keep | 'Són les' + a number cannot be used without the numbers |
| Question words builds on Noun gender | keep | 'Quants' or 'Quina' depends on the noun's gender, and the test asks for both |
| Present tense builds on Ser vs Estar | remove | both are about verbs, but Present tense explains changing endings from the start |
| Introductions builds on Ser vs Estar | remove | it uses only 'soc', and "'soc' means 'I am'" is enough |
| Public services builds on Health | remove | both use 'necessito', which one gloss explains |

Show the user the map, with each link, its reason and the links you rejected, and wait for their agreement before writing.
Moving a row is quick; moving finished sections is not.

## 3. Write the sections

Write one block at a time, in map order.

- **Start from English.** Show the idea in something the reader already says, then show how Catalan does it.
- **Idea, then rule, then examples.** Say what is going on, state the rule, then show it.
- **One new thing per step.** An example that shows a new rule uses words the reader knows or can read from the translation beside it.
- **Translate Catalan where it appears**, including inside a rule or a text section.
- **Reuse examples.** The sentence that introduced the idea in English comes back in Catalan, so only the language is new.
- **Exceptions come after the rule they break**, in their own step.
- **Bring it together last.** A full table or summary comes after its parts are taught, and adds no new idea. Forms that complete a pattern already taught are fine.
- **Explain grammar words** in plain English the first time, or leave them out.
- Short sentences, plain words, no encouragement filler such as "The good news".

A small lesson may need only two or three blocks.
Do not add steps or headings to match the length of another lesson.

### Section types

| `type` | Fields | Use it for |
|---|---|---|
| `heading` | `content` | the start of a block, in lessons with several |
| `text` | `content` | the idea, or a line that introduces what follows |
| `rule` | `content` | one rule the reader should remember |
| `examples` | `items`: `catalan`, `english`, optional `note` | Catalan sentences or words |
| `table` | `columns`: `label`, optional `lang` (the cells' language, and the label's unless `label_lang` is set); `rows` | comparing things side by side; set `lang: "ca"` on Catalan columns |
| `words` | none | where the words list goes; without it, the list is shown first |

The content rules (word lists, apostrophes, ids that must never change) are in `CONTRIBUTING.md`, items 6 to 10.

### The test

- Each question tests a block on the map, and each block the goal depends on has a question.
- **A blank tests what the lesson teaches.** In a fill-in question, blank the choice the lesson is about, and keep the rest of the sentence from giving it away.
  In Ser vs Estar, 'Som ___ Barcelona.' (answer 'a') had already chosen the verb, so it tested a small word instead; 'El restaurant ___ tancat.' tests the verb.
  Do not blank a choice the lesson says has two right answers, and do not add words the lesson tells the reader to leave out, such as 'jo'.
  The hint translates the whole sentence, so every Catalan word around the blank is understood, and names nothing the question tests: 'my mother', not 'my (f)'.
  Questions use the lesson's own words for things: if the lesson says 'the local health centre', the question does too.
- Order the questions like the lesson: recognise first, then fill a blank, then type, listen and speak.
- Typed answers forgive missing accents, so test a difference like `es` / `és` with a multiple choice question.
- When restructuring, keep the questions unless one asks for something the lesson no longer teaches.

### More practice

A lesson can have an optional `more_practice` list: extra questions shown after the test, which never change progress or stars.
Give them ids like `se-m01`.
They follow the test's rules, with new sentences, not the lesson's own examples.
A sentence may use a word the reader has not met if its hint translates the whole sentence; what the reader picks or types must already be shown in this lesson or an earlier one.
`tests/test_lesson_content.py` checks this.

## 4. Read it as a beginner

Run:

```bash
python3 .claude/skills/write-lesson/scripts/first_seen.py content/lessons/NN-name.json
```

It prints the lesson's links, then each section with the Catalan words that neither an earlier section nor a linked lesson has shown.
Then read the lesson from the top, section by section, and answer for each:

1. Is every new Catalan word explained or translated right there?
2. Does the section use an idea that comes later? Name it and where it is taught.
3. Does it add more than one new idea?
4. Could the reader say what this section is for?

Then check the whole lesson:

- **Links:** run the skip test again on every `builds_on` link, and look for lines that need a lesson it does not link to.
- **Against the other lessons:** search `content/lessons/` for the same phrases and rules. The same thing is said the same way everywhere, and nothing contradicts another lesson's rule.
- **Against the test:** answer each question using only the Learn tab.
- **Catalan:** check every phrase is correct, standard Central Catalan at A1 level. List any you are not sure of for the user, rather than guessing.

Report one finding per line, the most confusing for a learner first:

```
section 6 (rule): uses 'estem' before any form of estar is taught - move below the forms, or translate it here
```

Fix the findings in a lesson you wrote, then read it again from the top, because moving a section can break the next one.

## 5. Check it in the app

1. `poetry run python -m pytest -q tests/test_lesson_content.py tests/test_lang_ca.py tests/test_lesson_order.py tests/test_builds_on.py`
2. `make seed`, then open the lesson at desktop and phone width.
3. Tell the user what changed, and list any Catalan to verify.

## Worked example: Ser vs Estar

The lesson had nearly every fact it needed, but its order made it confusing.

| Before | Problem |
|---|---|
| 1. Words list, with `jo soc / jo estic` | forms of two verbs the reader had not met |
| 2. "Use SER for...", with `Soc`, `És`, `Ets` | three forms of one verb, with nothing to say they are the same verb |
| 3. "Use ESTAR for...", with `Estic`, `està`, `estàs` | the same again |
| 4. Where something is | an exception, using `Som` and `Estem` unexplained |
| 5. The table of forms | explains steps 1 to 4, after they are over |

| After | Why it goes here |
|---|---|
| 1. One English verb, two Catalan verbs | needs only English |
| 2. Meet ser and estar, with English sentences sorted by verb | the choice is learned before any form gets in the way |
| 3. Each verb changes with the person | am / are / is makes the idea familiar; the same sentences return in Catalan |
| 4. Where something is | breaks the rule from step 2, so it comes after it |
| 5. Side-by-side table | every column and most forms are familiar, so it sums up |
| 6. Words list | each word now has a meaning to attach to |

The first draft of the new version still used `som`, `estem` and `a prop` in step 4 without translating them.
Reading it as a beginner is what caught that.
