# -*- coding: utf-8 -*-
"""後台存取控制。

設計原則
--------
* 沒有設定 ADMIN_TOKEN 時，後台完全關閉（一律 403），不會出現「預設密碼」。
* 比對使用 secrets.compare_digest，避免時序攻擊。
* token 不進 cookie、不進 session，只接受請求標頭或查詢字串。
"""
import secrets
from functools import wraps

from flask import current_app, request

from app.exceptions import ForbiddenError


def extract_admin_token():
    token = request.headers.get("X-Admin-Token", "")
    if not token:
        token = request.args.get("token", "")
    return token or ""


def is_admin_authorized():
    expected = (current_app.config.get("ADMIN_TOKEN") or "").strip()
    if not expected:
        return False
    provided = extract_admin_token()
    if not provided:
        return False
    return secrets.compare_digest(provided, expected)


def require_admin(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not is_admin_authorized():
            raise ForbiddenError("需要後台存取權限（請提供 X-Admin-Token 或 ?token=）")
        return view(*args, **kwargs)

    return wrapped
