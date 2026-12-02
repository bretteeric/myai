# -*- coding: utf-8 -*-
"""後台存取控制測試：沒有 ADMIN_TOKEN 就完全關閉。"""
from app.extensions import db
from app.models import Enrollment

TOKEN = "test-admin-token"


def _seed(name="林小美"):
    record = Enrollment(
        name=name,
        phone="0933333333",
        email="mei@example.com",
        background="unemployed",
        note="想了解課程",
        source="website",
    )
    db.session.add(record)
    db.session.commit()
    return record


def test_admin_without_token_returns_403(client):
    _seed()
    response = client.get("/admin/enrollments")
    assert response.status_code == 403


def test_admin_with_wrong_token_returns_403(client):
    _seed()
    response = client.get("/admin/enrollments?token=wrong-token")
    assert response.status_code == 403
    response = client.get("/admin/enrollments", headers={"X-Admin-Token": "nope"})
    assert response.status_code == 403


def test_admin_disabled_when_token_not_configured(client, app):
    """ADMIN_TOKEN 空字串 = 後台關閉，任何 token 都進不去。"""
    app.config["ADMIN_TOKEN"] = ""
    _seed()
    response = client.get("/admin/enrollments?token=")
    assert response.status_code == 403
    response = client.get("/admin/enrollments?token=anything")
    assert response.status_code == 403


def test_admin_with_query_token_returns_200(client):
    _seed("黃小華")
    response = client.get("/admin/enrollments?token=%s" % TOKEN)
    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert "黃小華" in body
    assert "報名列表" in body


def test_admin_with_header_token_returns_200(client):
    _seed()
    response = client.get("/admin/enrollments", headers={"X-Admin-Token": TOKEN})
    assert response.status_code == 200


def test_admin_csv_export_requires_token(client):
    _seed()
    assert client.get("/admin/enrollments.csv").status_code == 403
    response = client.get("/admin/enrollments.csv?token=%s" % TOKEN)
    assert response.status_code == 200
    assert "text/csv" in response.headers["Content-Type"]
    body = response.get_data(as_text=True)
    assert "姓名" in body and "0933333333" in body


def test_admin_page_escapes_user_input(client):
    """後台直接把使用者輸入放進 HTML，必須由 Jinja2 自動轉義。"""
    _seed("<script>alert('xss')</script>")
    response = client.get("/admin/enrollments?token=%s" % TOKEN)
    body = response.get_data(as_text=True)
    assert "<script>alert('xss')</script>" not in body
    assert "&lt;script&gt;" in body
