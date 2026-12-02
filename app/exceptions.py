# -*- coding: utf-8 -*-
"""應用程式例外類別。

Service 層只拋這幾種例外，Controller 負責轉成 HTTP 回應，
Repository 層不處理例外（讓它往上冒）。
"""


class AppException(Exception):
    """所有應用程式例外的基底。"""

    status_code = 500
    default_message = "系統發生錯誤"

    def __init__(self, message=None, errors=None, status_code=None):
        super(AppException, self).__init__(message or self.default_message)
        self.message = message or self.default_message
        self.errors = errors or {}
        if status_code is not None:
            self.status_code = status_code

    def to_dict(self):
        payload = {"success": False, "message": self.message}
        if self.errors:
            payload["errors"] = self.errors
        return payload


class ValidationError(AppException):
    """欄位驗證失敗（HTTP 400）。"""

    status_code = 400
    default_message = "資料驗證失敗"


class NotFoundError(AppException):
    status_code = 404
    default_message = "找不到資源"


class ForbiddenError(AppException):
    status_code = 403
    default_message = "沒有存取權限"


class ConflictError(AppException):
    status_code = 409
    default_message = "資料重複"
