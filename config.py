import os
from pathlib import Path

from dotenv import load_dotenv


# Project root directory
BASE_DIR = Path(__file__).resolve().parent

# Load environment variables from .env
load_dotenv(BASE_DIR / ".env")


def get_bool_env(name, default=False):
    """Read a boolean value from an environment variable."""
    value = os.getenv(name)

    if value is None:
        return default

    return value.strip().lower() in {"1", "true", "yes", "on"}


class Config:
    """Base configuration for CalcMaster."""

    # Application security
    SECRET_KEY = os.getenv("SECRET_KEY")

    # Application environment
    DEBUG = get_bool_env("DEBUG", False)

    # Database
    DATABASE_PATH = Path(
        os.getenv("DATABASE_PATH", BASE_DIR / "database" / "calcmaster.db")
    )

    # Calculation history
    HISTORY_LIMIT = int(os.getenv("HISTORY_LIMIT", "100"))

    # Session security
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = get_bool_env("SESSION_COOKIE_SECURE", False)

    # Request limits
    MAX_CONTENT_LENGTH = 1 * 1024 * 1024  # 1 MB

    # Flask-WTF security
    WTF_CSRF_ENABLED = True

    # Application settings
    APP_NAME = "CalcMaster"
    APP_VERSION = "1.0.0"


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False
    SESSION_COOKIE_SECURE = True


class TestingConfig(Config):
    TESTING = True
    DEBUG = False
    WTF_CSRF_ENABLED = False
