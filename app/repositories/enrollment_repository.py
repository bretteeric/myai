# -*- coding: utf-8 -*-
"""Repository 層：只做資料存取，不含商業規則。

所有查詢都走 SQLAlchemy 參數化查詢，不拼接字串，天然避免 SQL injection。
"""
from app.extensions import db
from app.models import Enrollment


class EnrollmentRepository(object):
    def __init__(self, session=None):
        self.session = session or db.session

    def add(self, **fields):
        record = Enrollment(**fields)
        self.session.add(record)
        return record

    def commit(self):
        self.session.commit()

    def rollback(self):
        self.session.rollback()

    def get_by_id(self, enrollment_id):
        return self.session.get(Enrollment, enrollment_id)

    def list_recent(self, limit=200):
        return (
            self.session.query(Enrollment)
            .order_by(Enrollment.created_at.desc(), Enrollment.id.desc())
            .limit(limit)
            .all()
        )

    def list_all(self):
        return (
            self.session.query(Enrollment)
            .order_by(Enrollment.created_at.desc(), Enrollment.id.desc())
            .all()
        )

    def count(self):
        return self.session.query(Enrollment).count()

    def exists_same_contact(self, email, phone):
        """同一個 email 或手機是否已報名（避免重複送出）。"""
        return (
            self.session.query(Enrollment.id)
            .filter(
                (Enrollment.email == email) | (Enrollment.phone == phone)
            )
            .first()
            is not None
        )
