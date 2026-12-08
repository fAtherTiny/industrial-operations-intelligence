import os
from pathlib import Path
from typing import ClassVar


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "local-demo-key-change-before-deployment")
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///ioip.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS: ClassVar[dict[str, bool]] = {"pool_pre_ping": True}
    SYNTHETIC_DAYS = int(os.getenv("SYNTHETIC_DAYS", "120"))
    SYNTHETIC_SEED = int(os.getenv("SYNTHETIC_SEED", "42"))
    ENERGY_TARIFF_PER_KWH = float(os.getenv("ENERGY_TARIFF_PER_KWH", "0.14"))
    JSON_SORT_KEYS = False
    MAX_CONTENT_LENGTH = 2 * 1024 * 1024
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.getenv("COOKIE_SECURE", "0") == "1"
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
