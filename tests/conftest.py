# -*- coding: utf-8 -*-
"""pytest 共用 fixture。

每個測試都拿到一個全新的記憶體資料庫，避免測試互相污染。
"""
import pytest

from app import create_app
from app.extensions import db


@pytest.fixture
def app():
    application = create_app("testing")
    with application.app_context():
        db.create_all()
        yield application
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def runner(app):
    return app.test_cli_runner()


@pytest.fixture
def valid_payload():
    return {
        "name": "王小明",
        "phone": "0912345678",
        "email": "ming.wang@example.com",
        "background": "career-switch",
        "note": "想轉職到資料分析，想了解晚上或假日是否有補課安排。",
    }
