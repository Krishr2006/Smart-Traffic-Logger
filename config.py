"""
config.py
---------
Central configuration for the Smart Traffic Violation Logger.
Supports different environments: Development, Testing, Production.
"""

import os

# Base directory of the project
BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    """Base configuration shared across all environments."""

    # Secret key for session signing and CSRF protection
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")

    # SQLite database stored in the project root
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        f"sqlite:///{os.path.join(BASE_DIR, 'traffic_violations.db')}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Folder where QR code images are saved
    QR_CODE_FOLDER = os.path.join(BASE_DIR, "static", "qrcodes")

    # Base URL used for generating QR code links (override in production)
    BASE_URL = os.environ.get("BASE_URL", "http://127.0.0.1:5000")

    # Pagination: records per page
    RECORDS_PER_PAGE = 10


class DevelopmentConfig(Config):
    """Development-specific settings."""
    DEBUG = True


class ProductionConfig(Config):
    """Production-specific settings."""
    DEBUG = False
    SECRET_KEY = os.environ.get("SECRET_KEY")  # Must be set in environment


class TestingConfig(Config):
    """Testing-specific settings."""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False


# Map name → class for easy lookup
config_map = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
}
