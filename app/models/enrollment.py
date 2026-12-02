# -*- coding: utf-8 -*-
"""資料模型。"""
from datetime import datetime, timezone

from app.extensions import db


def _utcnow():
    return datetime.now(timezone.utc)


class Enrollment(db.Model):
    """報名資料。

    只存報名所需的欄位，不收集身分證號等敏感資料。
    """

    __tablename__ = "enrollments"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(60), nullable=False)
    phone = db.Column(db.String(20), nullable=False, index=True)
    email = db.Column(db.String(120), nullable=False, index=True)
    background = db.Column(db.String(32), nullable=False, default="other")
    note = db.Column(db.Text, nullable=True)
    source = db.Column(db.String(32), nullable=False, default="website")
    created_at = db.Column(db.DateTime(timezone=True), default=_utcnow, nullable=False)

    @property
    def masked_email(self):
        """前端顯示用的遮罩 Email：ab***@example.com。"""
        email = self.email or ""
        if "@" not in email:
            return email
        local, _, domain = email.partition("@")
        if len(local) <= 2:
            head = local[:1]
        else:
            head = local[:2]
        return "%s***@%s" % (head, domain)

    def to_dict(self, include_note=True):
        data = {
            "id": self.id,
            "name": self.name,
            "phone": self.phone,
            "email": self.email,
            "masked_email": self.masked_email,
            "background": self.background,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
        if include_note:
            data["note"] = self.note or ""
        return data

    def __repr__(self):
        return "<Enrollment %s %s>" % (self.id, self.name)
