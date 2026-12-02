# -*- coding: utf-8 -*-
"""Blueprint 套件。"""
from app.blueprints.admin import admin_bp
from app.blueprints.enroll_api import enroll_api_bp
from app.blueprints.pages import pages_bp

__all__ = ["pages_bp", "enroll_api_bp", "admin_bp"]
