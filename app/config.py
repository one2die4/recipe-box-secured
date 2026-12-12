import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def project_path(relative):
    """Database paths in .env are relative to the project folder."""
    return str(BASE_DIR / relative)


def sqlite_uri(path):
    # An absolute path: Flask-SQLAlchemy would read a relative sqlite:/// path
    # from inside instance/ and silently create an empty file there.
    return "sqlite:///" + path


class Config:
    JWT_SECRET = os.getenv("JWT_SECRET")
    if not JWT_SECRET:
        raise RuntimeError(
            "JWT_SECRET is not set. Copy .env.example to .env and put a long random secret in it."
        )

    SQLALCHEMY_DATABASE_URI = sqlite_uri(
        project_path(os.getenv("DATABASE_PATH", "instance/recipes.db"))
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    CACHE_TYPE = "SimpleCache"
    CACHE_DEFAULT_TIMEOUT = 30


class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    CACHE_TYPE = "NullCache"


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False


config_by_name = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}
