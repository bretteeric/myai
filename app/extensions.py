# -*- coding: utf-8 -*-
"""Flask 擴充物件的集中初始化（避免循環匯入）。"""
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


def init_extensions(app):
    db.init_app(app)
