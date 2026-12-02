# -*- coding: utf-8 -*-
"""報名 API 測試：驗證、寫入、注入防護、重複報名。"""
from app.extensions import db
from app.models import Enrollment


def _post_json(client, payload):
    return client.post(
        "/api/enroll", json=payload, headers={"Accept": "application/json"}
    )


def test_enroll_success_writes_database(client, app, valid_payload):
    response = _post_json(client, valid_payload)
    assert response.status_code == 201
    body = response.get_json()
    assert body["success"] is True
    assert body["data"]["name"] == valid_payload["name"]
    assert body["data"]["phone"] == valid_payload["phone"]
    assert body["data"]["email"] == valid_payload["email"].lower()
    assert body["data"]["masked_email"] == "mi***@example.com"
    assert len(body["message"]) > 0

    records = db.session.query(Enrollment).all()
    assert len(records) == 1
    assert records[0].background == "career-switch"


def test_enroll_accepts_form_post(client, valid_payload):
    response = client.post("/api/enroll", data=valid_payload)
    # 表單送出（沒有 JS 時的退路）同樣走服務層驗證
    assert response.status_code == 201


def test_enroll_missing_fields_returns_400(client):
    response = _post_json(client, {"name": "", "phone": "", "email": ""})
    assert response.status_code == 400
    body = response.get_json()
    assert body["success"] is False
    assert set(body["errors"].keys()) == {"name", "phone", "email"}
    assert db.session.query(Enrollment).count() == 0


def test_enroll_invalid_phone_and_email_returns_400(client, valid_payload):
    bad = dict(valid_payload, phone="12345", email="not-an-email")
    response = _post_json(client, bad)
    assert response.status_code == 400
    errors = response.get_json()["errors"]
    assert "phone" in errors and "email" in errors
    assert db.session.query(Enrollment).count() == 0


def test_enroll_invalid_background_returns_400(client, valid_payload):
    response = _post_json(client, dict(valid_payload, background="<script>"))
    assert response.status_code == 400
    assert "background" in response.get_json()["errors"]


def test_enroll_phone_is_normalised(client, valid_payload):
    response = _post_json(
        client, dict(valid_payload, phone="+886 912-345-678", email="norm@example.com")
    )
    assert response.status_code == 201
    assert response.get_json()["data"]["phone"] == "0912345678"


def test_enroll_empty_body_returns_400(client):
    response = client.post("/api/enroll", data="", content_type="application/json")
    assert response.status_code == 400
    assert response.get_json()["success"] is False


def test_enroll_rejects_broken_json(client):
    response = client.post(
        "/api/enroll", data="{not json", content_type="application/json"
    )
    assert response.status_code == 400


def test_sql_injection_payload_is_stored_as_plain_text(client, app, valid_payload):
    """SQL injection 基本防護：惡意字串只會被當成普通文字存下來，資料表完好。"""
    injected = "'; DROP TABLE enrollments; --"
    payload = dict(
        valid_payload,
        note=injected,
        email="inject@example.com",
        phone="0987654321",
    )
    response = _post_json(client, payload)
    assert response.status_code == 201
    assert response.get_json()["data"]["note"] == injected

    # 資料表還在，而且只多了一筆
    rows = db.session.query(Enrollment).all()
    assert len(rows) == 1
    assert rows[0].note == injected

    # 再查一次確認查詢沒有被破壞，count API 正常
    count_response = client.get("/api/enroll/count")
    assert count_response.status_code == 200
    assert count_response.get_json()["data"]["count"] == 1


def test_sql_injection_in_email_is_rejected(client, valid_payload):
    payload = dict(valid_payload, email="' OR 1=1 --@example.com")
    response = _post_json(client, payload)
    assert response.status_code == 400
    assert db.session.query(Enrollment).count() == 0


def test_duplicate_contact_returns_409(client, valid_payload):
    assert _post_json(client, valid_payload).status_code == 201
    second = _post_json(client, dict(valid_payload, name="陳小華"))
    assert second.status_code == 409
    assert second.get_json()["success"] is False
    assert db.session.query(Enrollment).count() == 1


def test_note_is_truncated_to_500_chars(client, valid_payload):
    long_note = "長" * 900
    response = _post_json(
        client, dict(valid_payload, note=long_note, email="long@example.com", phone="0977777777")
    )
    assert response.status_code == 201
    assert len(response.get_json()["data"]["note"]) == 500


def test_count_endpoint(client, valid_payload):
    assert client.get("/api/enroll/count").get_json()["data"]["count"] == 0
    _post_json(client, valid_payload)
    assert client.get("/api/enroll/count").get_json()["data"]["count"] == 1


def test_api_404_returns_json(client):
    response = client.get("/api/nope")
    assert response.status_code == 404
    assert response.is_json


def test_json_response_keeps_chinese_readable(client, valid_payload):
    """JSON 不轉成 \\uXXXX，前端／curl 直接看得懂中文。"""
    raw = _post_json(client, dict(valid_payload, email="zh@example.com", phone="0911111111"))
    assert raw.status_code == 201
    assert "報名資料已收到" in raw.get_data(as_text=True)
