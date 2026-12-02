# -*- coding: utf-8 -*-
"""頁面與靜態資源測試。"""
import pytest

from app import content

PAGE_PATHS = [
    "/",
    "/curriculum",
    "/schedule",
    "/faculty",
    "/admission",
    "/faq",
    "/enroll",
]


@pytest.mark.parametrize("path", PAGE_PATHS)
def test_page_returns_200(client, path):
    response = client.get(path)
    assert response.status_code == 200
    assert response.mimetype == "text/html"


def test_home_shows_total_hours(client):
    body = client.get("/").get_data(as_text=True)
    assert str(content.TOTAL_HOURS) == "280"
    assert "280" in body
    assert "小時" in body
    # 首頁要出現四大賣點
    for highlight in content.HIGHLIGHTS:
        assert highlight["title"] in body


def test_curriculum_page_shows_six_modules_and_total(client):
    body = client.get("/curriculum").get_data(as_text=True)
    for module in content.MODULES:
        assert module["name"] in body
        assert "%dh" % module["hours"] in body or "%d 小時" % module["hours"] in body
    assert "六大模組時數加總" in body
    assert "280" in body


def test_schedule_page_shows_35_days(client):
    body = client.get("/schedule").get_data(as_text=True)
    for day in content.SCHEDULE_DAYS:
        assert "D%d" % day["day"] in body
    assert "35 天 × 8 小時 ＝ 280 小時" in body


def test_faculty_page_has_no_personal_names(client):
    body = client.get("/faculty").get_data(as_text=True)
    assert "學界師資" in body
    assert "業界講師" in body
    # 師資頁只用職稱描述，不應出現 TODO_CONFIRM 這類內部標記
    assert "TODO_CONFIRM" not in body


def test_pages_do_not_use_external_cdn(client):
    """離線可用：不得引用任何外部 CDN 或外部字型。"""
    for path in PAGE_PATHS:
        body = client.get(path).get_data(as_text=True)
        assert "https://" not in body, "%s 含有 https 外部資源" % path
        assert "//cdn" not in body, "%s 引用 CDN" % path
        assert "fonts.googleapis.com" not in body


def test_static_assets_are_served(client):
    css = client.get("/static/css/main.css")
    js = client.get("/static/js/main.js")
    assert css.status_code == 200
    assert "text/css" in css.mimetype
    assert js.status_code == 200
    assert "javascript" in js.mimetype


def test_health_endpoint(client):
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"


def test_unknown_page_returns_404(client):
    response = client.get("/this-page-does-not-exist")
    assert response.status_code == 404
    assert "找不到" in response.get_data(as_text=True)


def test_security_headers(client):
    headers = client.get("/").headers
    assert headers["X-Content-Type-Options"] == "nosniff"
    assert headers["X-Frame-Options"] == "SAMEORIGIN"
    assert "Content-Security-Policy" in headers
    assert "frame-ancestors 'self'" in headers["Content-Security-Policy"]
