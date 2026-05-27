from datetime import date, timedelta
import pytest


def test_calendar_lands_on_saturday_advances_to_sunday():
    """May 27 (Wed) + 3 days = May 30 (Sat) → must advance to May 31 (Sun)."""
    from holidays import calculate_deadline
    result = calculate_deadline(date(2026, 5, 27), 3, "calendar")
    assert result["deadline"] == date(2026, 5, 31)
    skipped_dates = [s["date"] for s in result["skipped_days"]]
    assert date(2026, 5, 30) in skipped_dates


def test_calendar_lands_on_friday_advances_past_weekend():
    """May 27 (Wed) + 2 days = May 29 (Fri) → advance Fri → Sat → Sun."""
    from holidays import calculate_deadline
    result = calculate_deadline(date(2026, 5, 27), 2, "calendar")
    assert result["deadline"] == date(2026, 5, 31)


def test_calendar_clean_result_no_skips():
    """May 25 (Mon) + 2 days = May 27 (Wed) — no blocked days."""
    from holidays import calculate_deadline
    result = calculate_deadline(date(2026, 5, 25), 2, "calendar")
    assert result["deadline"] == date(2026, 5, 27)
    assert result["skipped_days"] == []


def test_business_1_day_from_tuesday():
    """1 business day from Tuesday (May 26) = Wednesday (May 27)."""
    from holidays import calculate_deadline
    result = calculate_deadline(date(2026, 5, 26), 1, "business")
    assert result["deadline"] == date(2026, 5, 27)


def test_business_skips_weekend():
    """2 business days from Thursday (May 28): skip Fri+Sat, count Sun+Mon."""
    from holidays import calculate_deadline
    result = calculate_deadline(date(2026, 5, 28), 2, "business")
    assert result["deadline"] == date(2026, 6, 1)  # Monday
    skipped_dates = [s["date"] for s in result["skipped_days"]]
    assert date(2026, 5, 29) in skipped_dates  # Friday
    assert date(2026, 5, 30) in skipped_dates  # Saturday


def test_result_has_required_fields():
    from holidays import calculate_deadline
    r = calculate_deadline(date(2026, 5, 27), 5, "calendar")
    assert isinstance(r["deadline"], date)
    assert isinstance(r["skipped_days"], list)
    assert r["count_type"] == "calendar"
    assert r["days_input"] == 5
    assert r["start_date"] == date(2026, 5, 27)


def test_skipped_days_entries_have_date_and_reason():
    from holidays import calculate_deadline
    result = calculate_deadline(date(2026, 5, 28), 2, "business")
    for entry in result["skipped_days"]:
        assert "date" in entry
        assert "reason" in entry
        assert isinstance(entry["date"], date)
        assert isinstance(entry["reason"], str)
        assert len(entry["reason"]) > 0


def test_count_starts_day_after_start_date():
    """Day 1 must be start_date + 1, not start_date itself (תקנה 3 לתקנות סד״א)."""
    from holidays import calculate_deadline
    # calendar: May 27 + 1 = May 28 (Thu, not blocked)
    result = calculate_deadline(date(2026, 5, 27), 1, "calendar")
    assert result["deadline"] == date(2026, 5, 28)
    # business: 1 day from May 27 (Wed) = May 28 (Thu)
    result2 = calculate_deadline(date(2026, 5, 27), 1, "business")
    assert result2["deadline"] == date(2026, 5, 28)


def test_calendar_crosses_holiday_block():
    """45 days from Sep 1 lands on Oct 16 (Fri) → advances to Oct 18 (Sun)."""
    from holidays import calculate_deadline
    result = calculate_deadline(date(2026, 9, 1), 45, "calendar")
    assert result["deadline"] == date(2026, 10, 18)
    skipped_dates = [s["date"] for s in result["skipped_days"]]
    assert date(2026, 10, 16) in skipped_dates  # Friday
    assert date(2026, 10, 17) in skipped_dates  # Saturday


def test_business_crosses_holiday_block():
    """Business days skip over Rosh Hashana (Sep 12-13, 2026)."""
    from holidays import calculate_deadline
    # Start Sep 10 (Thu), count 5 business days
    # Sep 11 (Fri) = blocked (יום שישי)
    # Sep 12 (Sat) = blocked (שבת, also Rosh Hashana I)
    # Sep 13 (Sun) = blocked (Rosh Hashana II)
    # Sep 14 (Mon) = 1st business day
    # Sep 15 (Tue) = 2nd business day
    # Sep 16 (Wed) = 3rd business day
    # Sep 17 (Thu) = 4th business day
    # Sep 18 (Fri) = blocked (יום שישי)
    # Sep 19 (Sat) = blocked (שבת)
    # Sep 20 (Sun) = blocked (Erev Yom Kippur)
    # Sep 21 (Mon) = blocked (Yom Kippur)
    # Sep 22 (Tue) = 5th business day → deadline
    result = calculate_deadline(date(2026, 9, 10), 5, "business")
    assert result["deadline"] == date(2026, 9, 22)
    # Rosh Hashana Sep 12+13 should be in skipped_days
    # Note: Sep 12 is a Saturday (blocked as שבת), Sep 13 is a Sunday (blocked as Rosh Hashana II)
    skipped_dates = [s["date"] for s in result["skipped_days"]]
    assert date(2026, 9, 12) in skipped_dates
    assert date(2026, 9, 13) in skipped_dates


def test_invalid_count_type_raises():
    from holidays import calculate_deadline
    import pytest
    with pytest.raises(ValueError, match="count_type"):
        calculate_deadline(date(2026, 5, 27), 5, "invalid")
