"""Configuration classes for the HBnB application."""

import os
from datetime import timedelta


class Config:
    """Default application configuration."""

    SECRET_KEY = os.getenv("SECRET_KEY", "hbnb-development-secret")
    JWT_SECRET_KEY = os.getenv(
        "JWT_SECRET_KEY",
        "hbnb-jwt-development-secret-change-in-production"
    )
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "sqlite:///development.db"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False


class DevelopmentConfig(Config):
    """Development configuration."""

    DEBUG = True


class TestingConfig(Config):
    """Testing configuration."""

    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    JWT_ACCESS_TOKEN_EXPIRES = False
