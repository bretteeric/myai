# -*- coding: utf-8 -*-
"""報名 API Blueprint（JSON in / JSON out）。"""
from flask import Blueprint, current_app, jsonify, request

from app.exceptions import AppException, ValidationError
from app.services import EnrollmentService

enroll_api_bp = Blueprint("enroll_api", __name__, url_prefix="/api")


def _read_payload():
    """接受 application/json 或一般表單，其他內容型別視為格式錯誤。"""
    if request.is_json:
        payload = request.get_json(silent=True)
        if payload is None:
            raise ValidationError("JSON 格式錯誤", errors={"body": "無法解析 JSON"})
        return payload
    if request.form:
        return request.form.to_dict()
    raise ValidationError(
        "請以 JSON 或表單送出報名資料",
        errors={"body": "Content-Type 需為 application/json 或表單"},
    )


@enroll_api_bp.route("/enroll", methods=["POST"])
def create_enrollment():
    payload = _read_payload()
    service = EnrollmentService()
    record = service.enroll(payload)
    response = jsonify(
        {
            "success": True,
            "message": "報名資料已收到，主辦單位將與你聯繫確認後續流程。",
            "data": record.to_dict(),
        }
    )
    response.status_code = 201
    response.headers["Cache-Control"] = "no-store"
    return response


@enroll_api_bp.route("/enroll/count", methods=["GET"])
def enrollment_count():
    service = EnrollmentService()
    return jsonify({"success": True, "data": {"count": service.count_enrollments()}})


@enroll_api_bp.errorhandler(AppException)
def handle_app_exception(error):
    current_app.logger.info("enroll api error: %s %s", error.status_code, error.message)
    response = jsonify(error.to_dict())
    response.status_code = error.status_code
    response.headers["Cache-Control"] = "no-store"
    return response
