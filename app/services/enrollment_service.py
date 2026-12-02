# -*- coding: utf-8 -*-
"""Service 層：商業規則與驗證都在這裡，Controller 只負責收發 HTTP。

驗證策略：先收集所有欄位錯誤再一次回傳（前端可一次標記全部欄位），
不使用 HTML 字串拼接，也不把使用者輸入直接塞進查詢。
"""
import re

from app.exceptions import ConflictError, ValidationError
from app.repositories import EnrollmentRepository

NAME_MIN, NAME_MAX = 2, 40
NOTE_MAX = 500

_PHONE_RE = re.compile(r"^09\d{8}$")
_EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$")
_NAME_RE = re.compile(r"^[\u4e00-\u9fffA-Za-z0-9\s．・.\-]{2,40}$")

BACKGROUND_CHOICES = [
    ("unemployed", "待業／求職中"),
    ("career-switch", "想轉職"),
    ("employed", "在職進修"),
    ("student", "應屆畢業生／在學"),
    ("other", "其他"),
]
BACKGROUND_VALUES = [value for value, _label in BACKGROUND_CHOICES]


def normalise_phone(raw):
    """去除空白、括號與連字號，並把 +886 轉成 0 開頭。"""
    value = re.sub(r"[\s\-()]", "", str(raw or ""))
    if value.startswith("+886"):
        value = "0" + value[4:]
    elif value.startswith("886") and len(value) == 12:
        value = "0" + value[3:]
    return value


def normalize_text(raw, max_length=None, multiline=False):
    value = str(raw or "")
    value = value.replace("\r\n", "\n").replace("\r", "\n")
    value = value.replace("\x00", "")
    if multiline:
        value = value.strip()
    else:
        value = value.strip()
        value = re.sub(r"\s+", " ", value)
    if max_length is not None:
        value = value[:max_length]
    return value


class EnrollmentService(object):
    def __init__(self, repository=None):
        self.repository = repository or EnrollmentRepository()

    # -- 讀 -------------------------------------------------------------
    def list_enrollments(self, limit=200):
        return self.repository.list_recent(limit=limit)

    def list_all(self):
        """CSV 匯出用：全部資料，依報名時間新到舊。"""
        return self.repository.list_all()

    def count_enrollments(self):
        return self.repository.count()

    # -- 寫 -------------------------------------------------------------
    def enroll(self, payload):
        """驗證並寫入報名資料。

        :return: Enrollment 實例（已 commit）
        :raises ValidationError: 欄位不合法
        :raises ConflictError: 同 email 或手機已報名
        """
        if not isinstance(payload, dict):
            raise ValidationError(
                "請求內容必須是 JSON 物件或表單欄位",
                errors={"body": "格式不正確"},
            )

        errors = {}

        name = normalize_text(payload.get("name"), NAME_MAX)
        if not name:
            errors["name"] = "請填寫姓名"
        elif len(name) < NAME_MIN:
            errors["name"] = "姓名至少 %d 個字" % NAME_MIN
        elif not _NAME_RE.match(name):
            errors["name"] = "姓名只能包含中英文、數字與常見符號"

        phone = normalise_phone(payload.get("phone"))
        if not phone:
            errors["phone"] = "請填寫手機號碼"
        elif not _PHONE_RE.match(phone):
            errors["phone"] = "手機格式不正確，請填 09 開頭的 10 碼號碼"

        email = normalize_text(payload.get("email"), 120).lower()
        if not email:
            errors["email"] = "請填寫電子郵件"
        elif not _EMAIL_RE.match(email):
            errors["email"] = "電子郵件格式不正確"

        background = normalize_text(payload.get("background"), 32) or "other"
        if background not in BACKGROUND_VALUES:
            errors["background"] = "請選擇有效的身分別"

        note = normalize_text(payload.get("note"), NOTE_MAX, multiline=True)

        if errors:
            raise ValidationError(errors=errors)

        if self.repository.exists_same_contact(email, phone):
            raise ConflictError(
                "這個電子郵件或手機號碼已經報名過，如需修改請聯繫主辦單位",
                errors={"email": "已經報名過"},
            )

        record = self.repository.add(
            name=name,
            phone=phone,
            email=email,
            background=background,
            note=note,
            source="website",
        )
        self.repository.commit()
        return record
