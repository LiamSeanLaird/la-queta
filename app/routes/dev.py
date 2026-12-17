"""Local testing tools. Registered only when DEV_TOOLS is on (app/__init__.py)."""

from flask import Blueprint, jsonify, request

from app.services.auth import current_user
from app.services.dev_tools import set_lesson_stars
from app.services.errors import ServiceError

bp = Blueprint("dev", __name__, url_prefix="/dev")


@bp.post("/lessons/<lesson_id>/stars")
def lesson_stars(lesson_id: str):
    """Set the signed-in learner's result for a lesson: 0 (not done) to 3 stars."""
    user = current_user()
    if user is None:
        return jsonify({"error": "Sign in first"}), 401
    stars = (request.get_json(silent=True) or {}).get("stars")
    try:
        return jsonify(set_lesson_stars(user, lesson_id, stars))
    except ServiceError as error:
        return jsonify({"error": error.message}), error.status_code
