# -*- coding: utf-8 -*-
"""課程內容一致性測試：時數加總必須是 280，而且與 35 天 × 8 小時對得上。"""
from app import content


def test_module_hours_sum_is_280():
    total = sum(module["hours"] for module in content.MODULES)
    assert total == 280


def test_total_hours_constant_matches_modules():
    assert content.TOTAL_HOURS == 280
    assert content.TOTAL_HOURS == sum(m["hours"] for m in content.MODULES)


def test_total_days_times_hours_per_day_equals_total_hours():
    assert content.TOTAL_DAYS == 35
    assert content.SITE["hours_per_day"] == 8
    assert content.TOTAL_DAYS * content.SITE["hours_per_day"] == content.TOTAL_HOURS


def test_each_module_day_count_matches_its_hours():
    for module in content.MODULES:
        days = [d for d in content.SCHEDULE_DAYS if d["module_id"] == module["id"]]
        assert len(days) * content.SITE["hours_per_day"] == module["hours"], module["name"]


def test_schedule_covers_every_day_once():
    day_numbers = [day["day"] for day in content.SCHEDULE_DAYS]
    assert day_numbers == list(range(1, 36))


def test_content_self_check_passes():
    ok, messages = content.validate_content()
    assert ok, messages


def test_expected_module_hours_are_exactly_as_specified():
    expected = [48, 40, 56, 56, 48, 32]
    assert [m["hours"] for m in content.MODULES] == expected


def test_unconfirmed_fields_are_not_fabricated():
    """學費／開課日期／名額／補助一律是「洽詢」，不得出現具體數字。"""
    for key in ("start_date", "tuition", "capacity", "subsidy"):
        value = content.SITE[key]
        assert value == "洽詢", "%s 不應填入推測值：%s" % (key, value)
        assert not any(char.isdigit() for char in value)


def test_every_module_has_topics_and_artifacts():
    for module in content.MODULES:
        assert len(module["topics"]) >= 5
        assert module["artifacts"]
        assert module["outcome"]


def test_percentages_are_sane():
    shares = [m["share_percent"] for m in content.MODULES_VIEW]
    assert abs(sum(shares) - 100) <= 0.5
    assert all(m["width_percent"] <= 100 for m in content.MODULES_VIEW)
