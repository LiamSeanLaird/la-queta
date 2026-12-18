"""Versioned static URLs, so browsers can cache static files for a year.

url_for("static", filename=...) gets ?v=<first 10 hex chars of the file's SHA-256>.
A changed file gets a new URL, so a long cache never serves a stale copy.
Only requests that carry ?v= get the long cache; a bare /static/... URL (one a
browser asks for on its own, like /static/favicon.ico) keeps Flask's default.
"""

from __future__ import annotations

import hashlib
import os

from flask import Flask, request

ONE_YEAR = 365 * 24 * 60 * 60

_hashes: dict[tuple[str, float], str] = {}


def _file_version(path: str) -> str | None:
    try:
        mtime = os.path.getmtime(path)
    except OSError:
        return None
    key = (path, mtime)
    if key not in _hashes:
        with open(path, "rb") as handle:
            _hashes[key] = hashlib.sha256(handle.read()).hexdigest()[:10]
    return _hashes[key]


def init_static_versions(app: Flask) -> None:
    static_folder = app.static_folder or ""

    @app.url_defaults
    def _add_version(endpoint: str, values: dict) -> None:
        if endpoint != "static" or "v" in values or "filename" not in values:
            return
        path = os.path.join(static_folder, values["filename"])
        version = _file_version(path)
        if version:
            values["v"] = version

    default_max_age = app.get_send_file_max_age

    def _max_age(filename: str | None) -> int | None:
        if request.args.get("v"):
            return ONE_YEAR
        return default_max_age(filename)

    app.get_send_file_max_age = _max_age  # type: ignore[method-assign]
