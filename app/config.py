import os


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-change-me")
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///la_queta.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    # Signed Flask session stores user id under key session_user (see services.auth).
    PERMANENT_SESSION_LIFETIME = 60 * 60 * 24 * 365
    # Soft-launch feedback (mailto). Override with FEEDBACK_EMAIL in the environment.
    FEEDBACK_EMAIL = os.environ.get("FEEDBACK_EMAIL", "liamlaird120@gmail.com")
    # Canonical public origin for Open Graph / share previews (WhatsApp, etc.).
    # Empty → url_for(..., _external=True) from the request host.
    PUBLIC_BASE_URL = os.environ.get("PUBLIC_BASE_URL", "https://la-queta.com")
    # Local testing tools (app/routes/dev.py and the Debug toggle). Off unless
    # LA_QUETA_DEV_TOOLS=1, which `make run` sets; production never sets it.
    DEV_TOOLS = os.environ.get("LA_QUETA_DEV_TOOLS") == "1"


class TestConfig(Config):
    TESTING = True
    DEV_TOOLS = False
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    PUBLIC_BASE_URL = ""
