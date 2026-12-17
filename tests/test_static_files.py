"""Static files: versioned URLs that cache for a year, and fonts served from here."""

from __future__ import annotations

import re

from app.services.seed import seed_all


def test_static_urls_carry_a_content_version(migrated_client):
    html = migrated_client.get("/").get_data(as_text=True)
    assert re.search(r'href="/static/app\.css\?v=[0-9a-f]{10}"', html)


def test_versioned_static_files_cache_for_a_year(migrated_client):
    html = migrated_client.get("/").get_data(as_text=True)
    css = re.search(r'href="(/static/app\.css\?v=[0-9a-f]{10})"', html).group(1)
    response = migrated_client.get(css)
    assert response.status_code == 200
    assert "max-age=31536000" in response.headers["Cache-Control"]


def test_bare_static_urls_keep_the_default_cache(migrated_client):
    response = migrated_client.get("/static/app.css")
    assert "max-age=31536000" not in response.headers.get("Cache-Control", "")


def test_fonts_are_served_from_the_site(migrated_client):
    html = migrated_client.get("/").get_data(as_text=True)
    assert "fonts.googleapis.com" not in html
    for font in ("figtree-latin.woff2", "fraunces-600-latin.woff2"):
        url = re.search(rf'href="(/static/fonts/{font}\?v=[0-9a-f]{{10}})" as="font"', html).group(1)
        assert url in html.split("<style>", 1)[1], f"@font-face must use the preloaded URL: {font}"
        assert migrated_client.get(url).status_code == 200


def test_lesson_tabs_are_links_in_a_nav(migrated_app, migrated_client):
    with migrated_app.app_context():
        seed_all()
    html = migrated_client.get("/lessons/noun-gender?tab=test").get_data(as_text=True)
    assert 'role="tablist"' not in html
    nav = re.search(r'<nav class="tab-bar" aria-label="Lesson">(.*?)</nav>', html, re.S).group(1)
    assert nav.count('aria-current="page"') == 1
    assert re.search(r'tab=test"\s+aria-current="page"', nav)
