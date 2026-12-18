"""Search-engine helpers: the site FAQ and JSON-LD structured data.

JSON-LD is built here as plain dicts and rendered by base.html with `tojson`, so
the markup Google reads always matches what the page shows. Absolute URLs come
from PUBLIC_BASE_URL only (never the request host); with it unset the `url`
fields are left out.
"""

COURSE_NAME = "La Queta - Free Catalan for English speakers, from zero"
SITE_NAME = "La Queta"


def site_faq(lesson_count: int) -> list[dict]:
    """The FAQ on /faq; also the source for its FAQPage JSON-LD.

    Only state things that are true of this app: no invented hours or counts.
    Claims about other courses were checked in December 2026 (seo/research.md);
    check them again before changing these answers.
    """
    return [
        {
            "question": "Is it free?",
            "answer": "Yes. Every lesson, every test and every vocab deck is free.",
        },
        {
            "question": "Do I need an account?",
            "answer": (
                "Not to start. You can read any lesson and take its test without one. "
                "A free account saves the lessons you finish and gives you the vocab "
                "flashcards and a daily vocab review."
            ),
        },
        {
            "question": "Do I need to know Spanish?",
            "answer": (
                "No. La Queta teaches Catalan in English and starts from zero. "
                "Spanish or French helps, because many words are similar, but you don't need either."
            ),
        },
        {
            "question": "Does Duolingo teach Catalan from English?",
            "answer": (
                "No. Duolingo's Catalan course is taught from Spanish, so you need Spanish first. "
                "La Queta teaches it from English."
            ),
        },
        {
            "question": "Is Catalan hard to learn for English speakers?",
            "answer": (
                "It uses the same letters as English, plus a few accents and 'ç', and many words look like English ones, "
                "such as 'restaurant' and 'hospital'. "
                "The harder parts are pronunciation and verb endings, which change with the person. "
                "The lessons take one rule at a time."
            ),
        },
        {
            "question": "How is Catalan different from Spanish?",
            "answer": (
                "They are separate languages, both from Latin, with many differences in words and sounds. "
                "'Thank you' is 'gràcies', not 'gracias', and 'please' is 'si us plau', not 'por favor'. "
                "Catalan also often uses ser, not estar, to say where something is: "
                "'On és l'estació?' means 'Where is the station?'."
            ),
        },
        {
            "question": "Do I need Catalan in Barcelona?",
            "answer": (
                "You can get by with Spanish, and often English. "
                "But Catalan is the main language of schools and local government, "
                "and Barcelona's city council recommends that people who live there learn it."
            ),
        },
        {
            "question": "Is this Central Catalan?",
            "answer": (
                "Yes. The lessons teach standard Central Catalan, "
                "the variety spoken in Barcelona."
            ),
        },
        {
            "question": "How long does A1 take?",
            "answer": (
                "It depends on your pace, and there is no deadline. "
                f"The course is {lesson_count} lessons, and you can take them in any order."
            ),
        },
        {
            "question": "Where can I learn Catalan for free after A1?",
            "answer": (
                "A2 is not here yet. "
                "Parla.cat, the Catalan government's online course, is free from A2 upwards. "
                "Until then, keep reviewing your vocab every day so the words stay fresh."
            ),
        },
    ]


def _base(base_url: str) -> str:
    return (base_url or "").rstrip("/")


def _provider(base_url: str) -> dict:
    org = {"@type": "Organization", "name": SITE_NAME}
    if _base(base_url):
        org["url"] = _base(base_url) + "/"
    return org


def course_json_ld(base_url: str, description: str, level_code: str) -> dict:
    """`Course` for the home page: free, online, taught in English, teaching Catalan."""
    data = {
        "@context": "https://schema.org",
        "@type": "Course",
        "name": COURSE_NAME,
        "description": description,
        "provider": _provider(base_url),
        "inLanguage": "en",
        "teaches": "Catalan",
        "about": {"@type": "Language", "name": "Catalan", "alternateName": "ca"},
        "educationalLevel": level_code,
        "isAccessibleForFree": True,
        "offers": {
            "@type": "Offer",
            "category": "Free",
            "price": 0,
            "priceCurrency": "EUR",
        },
        "hasCourseInstance": {"@type": "CourseInstance", "courseMode": "Online"},
    }
    if _base(base_url):
        data["url"] = _base(base_url) + "/"
    return data


def faq_json_ld(faq: list[dict]) -> dict:
    """`FAQPage` built from the same entries the page renders."""
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": item["question"],
                "acceptedAnswer": {"@type": "Answer", "text": item["answer"]},
            }
            for item in faq
        ],
    }


def lesson_json_ld(
    base_url: str, lesson: dict, description: str, level_code: str, path: str
) -> dict:
    """`LearningResource` for one lesson, part of the course on the home page."""
    course = {"@type": "Course", "name": COURSE_NAME, "provider": _provider(base_url)}
    if _base(base_url):
        course["url"] = _base(base_url) + "/"
    data = {
        "@context": "https://schema.org",
        "@type": "LearningResource",
        "name": lesson["title"],
        "description": description,
        "learningResourceType": "Lesson",
        "inLanguage": "en",
        "teaches": lesson["summary"],
        "about": {"@type": "Language", "name": "Catalan", "alternateName": "ca"},
        "educationalLevel": level_code,
        "isAccessibleForFree": True,
        "position": lesson["sort_order"],
        "provider": _provider(base_url),
        "isPartOf": course,
    }
    if _base(base_url):
        data["url"] = _base(base_url) + path
    return data
