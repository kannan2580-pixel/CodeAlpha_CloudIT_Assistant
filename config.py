"""
Configuration module for AI Cloud & IT Support Assistant.

Supports:
- DevelopmentConfig: Local debugging and auto-reloading.
- ProductionConfig: Secure secret management, debug disabled, hardened cookie settings.
- TestingConfig: Isolated test database and fast execution.
"""

import os
import secrets

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
UPLOADS_DIR = os.path.join(DATA_DIR, "uploads")
os.makedirs(UPLOADS_DIR, exist_ok=True)


class BaseConfig:
    """Base configuration common to all environments."""
    # App info
    APP_NAME = "AI Cloud & IT Support Assistant"
    APP_VERSION = "2.0.0"

    # Secret key for sessions and CSRF
    SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(32)

    # File uploads
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB
    ALLOWED_EXTENSIONS = {".pdf", ".txt", ".md"}
    UPLOAD_FOLDER = UPLOADS_DIR

    # SQLite Database
    DATABASE_PATH = os.path.join(DATA_DIR, "chat_history.db")

    # Security settings
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = False
    PERMANENT_SESSION_LIFETIME = 86400 * 7  # 7 days

    # JSON response settings
    JSON_SORT_KEYS = False


class DevelopmentConfig(BaseConfig):
    """Configuration for local development."""
    DEBUG = True
    TESTING = False
    SESSION_COOKIE_SECURE = False


class ProductionConfig(BaseConfig):
    """Configuration for production deployment."""
    DEBUG = False
    TESTING = False
    SESSION_COOKIE_SECURE = True


class TestingConfig(BaseConfig):
    """Configuration for automated test execution."""
    DEBUG = False
    TESTING = True
    DATABASE_PATH = os.path.join(DATA_DIR, "test_chat_history.db")
    SESSION_COOKIE_SECURE = False


CONFIG_MAP = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
}


def get_config(env_name: str = None) -> BaseConfig:
    """Resolve and return active configuration class."""
    if not env_name:
        env_name = os.environ.get("FLASK_ENV", "production").lower()
    return CONFIG_MAP.get(env_name, ProductionConfig)

