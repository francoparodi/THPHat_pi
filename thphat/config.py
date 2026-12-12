"""Application configuration, overridable through environment variables."""

import os
import secrets


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", secrets.token_hex(32))
    # Relative SQLite paths are resolved against the instance folder.
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///thphat.db")

    # Set to False to sample manually (used by the tests).
    SAMPLING_ENABLED = True
    # Force the simulated sensor even when the Sense HAT library is installed.
    SIMULATE_SENSOR = os.environ.get("SIMULATE_SENSOR", "0") == "1"


class TestConfig(Config):
    TESTING = True
    SECRET_KEY = "test"
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False
    SAMPLING_ENABLED = False
    SIMULATE_SENSOR = True
