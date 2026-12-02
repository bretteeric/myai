# -*- coding: utf-8 -*-
"""Application factory。

分層：Blueprint（Controller）→ Service → Repository → Model。
所有內容與時數集中在 app/content.py，模板只做呈現。
"""
import logging
import os

from flask import Flask, jsonify, render_template, request

from app import content
from app.exceptions import AppException
from app.extensions import db, init_extensions

__version__ = "1.0.0"


def create_app(config_name=None):
    from config import get_config

    app = Flask(__name__, instance_relative_config=True)

    config_class = get_config(config_name)
    app.config.from_object(config_class)
    app.config["APP_VERSION"] = __version__
    # 中文不回傳 \uXXXX，前端直接顯示
    app.json.ensure_ascii = False

    os.makedirs(app.instance_path, exist_ok=True)
    _ensure_sqlite_folder(app)

    _configure_logging(app)
    init_extensions(app)

    from app.blueprints import admin_bp, enroll_api_bp, pages_bp

    app.register_blueprint(pages_bp)
    app.register_blueprint(enroll_api_bp)
    app.register_blueprint(admin_bp)

    _register_context(app)
    _register_error_handlers(app)
    _register_security_headers(app)
    _register_template_filters(app)
    _check_content(app)
    _create_schema(app)

    return app


def _register_template_filters(app):
    """時間一律以台北時間顯示（資料庫存 UTC）。"""
    from datetime import timedelta, timezone

    taipei = timezone(timedelta(hours=8))

    @app.template_filter("tw_date")
    def tw_date(value, fmt="%Y-%m-%d %H:%M"):
        if not value:
            return "—"
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)
        return value.astimezone(taipei).strftime(fmt)


def _check_content(app):
    """啟動時驗算課程時數；資料改壞就在 log 裡講清楚。"""
    ok, messages = content.validate_content()
    if ok:
        app.logger.info(
            "content ok: %s 小時 × %s 天", content.TOTAL_HOURS, content.TOTAL_DAYS
        )
    else:
        for message in messages:
            app.logger.error("content check failed: %s", message)


def _ensure_sqlite_folder(app):
    """SQLite 檔案的目錄先建好，否則第一次寫入會失敗。"""
    uri = app.config.get("SQLALCHEMY_DATABASE_URI", "")
    prefix = "sqlite:///"
    if uri.startswith(prefix):
        path = uri[len(prefix):]
        if path and path != ":memory:":
            folder = os.path.dirname(os.path.abspath(path))
            if folder:
                os.makedirs(folder, exist_ok=True)


def _configure_logging(app):
    if not app.debug and not app.testing:
        handler = logging.StreamHandler()
        handler.setFormatter(
            logging.Formatter("%(asctime)s %(levelname)s [%(name)s] %(message)s")
        )
        if not app.logger.handlers:
            app.logger.addHandler(handler)
        app.logger.setLevel(logging.INFO)


def _register_context(app):
    @app.context_processor
    def inject_content():
        context = content.build_template_context()
        context.update(
            {
                "APP_VERSION": app.config.get("APP_VERSION"),
                "current_path": request.path,
            }
        )
        return context

    @app.template_filter("thousands")
    def thousands(value):
        try:
            return "{:,}".format(int(value))
        except (TypeError, ValueError):
            return value

    @app.template_filter("tw_date")
    def tw_date(value):
        """UTC datetime → 台北時間字串（模板不自己算時區）。"""
        if not value:
            return ""
        try:
            from zoneinfo import ZoneInfo

            return value.astimezone(ZoneInfo("Asia/Taipei")).strftime("%Y-%m-%d %H:%M")
        except Exception:  # pragma: no cover - 保險用
            return value.strftime("%Y-%m-%d %H:%M")


def _register_error_handlers(app):
    def wants_json():
        return request.path.startswith("/api") or request.is_json

    @app.errorhandler(AppException)
    def handle_app_exception(error):
        if wants_json():
            response = jsonify(error.to_dict())
            response.status_code = error.status_code
            return response
        return (
            render_template(
                "errors/error.html",
                code=error.status_code,
                title=error.message,
                detail="",
            ),
            error.status_code,
        )

    @app.errorhandler(404)
    def not_found(error):
        if wants_json():
            return jsonify({"success": False, "message": "找不到這個資源"}), 404
        return (
            render_template(
                "errors/error.html",
                code=404,
                title="找不到頁面",
                detail="這個網址不存在，可能已經搬家或打錯字。",
            ),
            404,
        )

    @app.errorhandler(403)
    def forbidden(error):
        if wants_json():
            return jsonify({"success": False, "message": "沒有存取權限"}), 403
        return (
            render_template(
                "errors/error.html",
                code=403,
                title="沒有存取權限",
                detail="這個頁面需要後台權限。",
            ),
            403,
        )

    @app.errorhandler(500)
    def server_error(error):  # pragma: no cover - 需要人為觸發
        app.logger.exception("unhandled server error")
        db.session.rollback()
        if wants_json():
            return jsonify({"success": False, "message": "系統發生錯誤"}), 500
        return (
            render_template(
                "errors/error.html",
                code=500,
                title="系統發生錯誤",
                detail="請稍後再試，或直接聯繫主辦單位。",
            ),
            500,
        )


def _register_security_headers(app):
    csp = (
        "default-src 'self'; "
        "img-src 'self' data:; "
        "style-src 'self' 'unsafe-inline'; "
        "script-src 'self'; "
        "font-src 'self'; "
        "connect-src 'self'; "
        "form-action 'self'; "
        "base-uri 'self'; "
        "frame-ancestors 'self'"
    )

    @app.after_request
    def set_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault("Content-Security-Policy", csp)
        response.headers.setdefault(
            "Permissions-Policy", "geolocation=(), microphone=(), camera=()"
        )
        return response


def _create_schema(app):
    with app.app_context():
        db.create_all()
