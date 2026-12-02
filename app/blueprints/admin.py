# -*- coding: utf-8 -*-
"""後台 Blueprint：報名列表與 CSV 匯出（需 ADMIN_TOKEN）。"""
import csv
import io
from datetime import datetime, timezone

from flask import Blueprint, Response, render_template, request

from app.security import require_admin
from app.services import EnrollmentService, BACKGROUND_CHOICES

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")

_BACKGROUND_LABELS = dict(BACKGROUND_CHOICES)


@admin_bp.route("/enrollments")
@require_admin
def enrollments():
    try:
        limit = int(request.args.get("limit", 200))
    except (TypeError, ValueError):
        limit = 200
    limit = max(1, min(limit, 1000))
    service = EnrollmentService()
    records = service.list_enrollments(limit=limit)
    return render_template(
        "admin/enrollments.html",
        records=records,
        total=service.count_enrollments(),
        limit=limit,
        background_labels=_BACKGROUND_LABELS,
        admin_token=request.args.get("token", ""),
        generated_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
    )


@admin_bp.route("/enrollments.csv")
@require_admin
def enrollments_csv():
    service = EnrollmentService()
    records = service.list_all()
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["id", "姓名", "手機", "Email", "身分別", "備註", "報名時間(UTC)"])
    for record in records:
        writer.writerow(
            [
                record.id,
                record.name,
                record.phone,
                record.email,
                _BACKGROUND_LABELS.get(record.background, record.background),
                (record.note or "").replace("\n", " "),
                record.created_at.isoformat() if record.created_at else "",
            ]
        )
    payload = "\ufeff" + buffer.getvalue()  # BOM，Excel 開啟中文不亂碼
    response = Response(payload, mimetype="text/csv; charset=utf-8")
    response.headers["Content-Disposition"] = "attachment; filename=enrollments.csv"
    response.headers["Cache-Control"] = "no-store"
    return response
