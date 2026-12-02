# -*- coding: utf-8 -*-
"""應用程式設定。

所有可調參數都走環境變數，程式碼裡不放置任何密鑰。
本機開發可直接 `python run.py`；正式環境用環境變數覆寫。
"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
INSTANCE_DIR = BASE_DIR / "instance"


def _env_bool(name, default=False):
    value = os.environ.get(name)
    if value is None:
        return default
    return value.strip().lower() in ("1", "true", "yes", "on")


class Config(object):
    """共用設定。"""

    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-change-me")
    JSON_AS_ASCII = False
    JSON_SORT_KEYS = False

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", "sqlite:///" + str(INSTANCE_DIR / "enrollments.db")
    )

    # 後台報名列表。ADMIN_TOKEN 未設定（預設）時整個後台關閉，一律 403。
    ADMIN_TOKEN = os.environ.get("ADMIN_TOKEN", "").strip()

    # 內容維護資訊
    SITE_URL = os.environ.get("SITE_URL", "http://localhost:5000")
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"


class DevelopmentConfig(Config):
    DEBUG = True
    TEMPLATES_AUTO_RELOAD = True


class TestingConfig(Config):
    TESTING = True
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    ADMIN_TOKEN = "test-admin-token"
    SECRET_KEY = "testing-secret-key"


class ProductionConfig(Config):
    DEBUG = False
    # 正式環境務必設定：SECRET_KEY、DATABASE_URL、（需要後台時）ADMIN_TOKEN
    SESSION_COOKIE_SECURE = _env_bool("SESSION_COOKIE_SECURE", True)


CONFIG_MAP = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}


def get_config(name=None):
    """依名稱或環境變數 APP_ENV 取得設定類別。"""
    key = name or os.environ.get("APP_ENV", "development")
    return CONFIG_MAP.get(key, DevelopmentConfig)
