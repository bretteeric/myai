# -*- coding: utf-8 -*-
"""頁面 Blueprint：只回傳 HTML，資料全部來自 app.content。"""
from flask import Blueprint, current_app, render_template

from app import content
from app.services import BACKGROUND_CHOICES

pages_bp = Blueprint("pages", __name__)

# 導覽項目與內容一起維護（app/content.py）
NAV_ITEMS = content.NAV_ITEMS


def _render(template, page_key, **extra):
    meta = content.PAGE_META.get(page_key, {})
    return render_template(
        template,
        page_key=page_key,
        page_meta=meta,
        nav_items=NAV_ITEMS,
        **extra
    )


@pages_bp.route("/")
def home():
    return _render("pages/home.html", "home")


@pages_bp.route("/curriculum")
def curriculum():
    return _render("pages/curriculum.html", "curriculum")


@pages_bp.route("/schedule")
def schedule():
    return _render("pages/schedule.html", "schedule")


@pages_bp.route("/faculty")
def faculty():
    return _render("pages/faculty.html", "faculty")


@pages_bp.route("/admission")
def admission():
    return _render("pages/admission.html", "admission")


@pages_bp.route("/faq")
def faq():
    return _render("pages/faq.html", "faq")


@pages_bp.route("/enroll")
def enroll():
    return _render("pages/enroll.html", "enroll", background_choices=BACKGROUND_CHOICES)


@pages_bp.route("/healthz")
def healthz():
    return {"status": "ok", "app": current_app.name}, 200
