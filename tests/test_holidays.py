from datetime import date, timedelta
import pytest


def test_saturday_blocked():
    from holidays import get_blocked_days
    blocked = get_blocked_days(2026)
    sat = date(2026, 5, 30)  # Saturday
    assert sat in blocked
    assert blocked[sat] == "שבת"


def test_friday_blocked():
    from holidays import get_blocked_days
    blocked = get_blocked_days(2026)
    fri = date(2026, 5, 29)  # Friday
    assert fri in blocked
    assert blocked[fri] == "יום שישי"


def test_sunday_not_blocked():
    from holidays import get_blocked_days
    blocked = get_blocked_days(2026)
    sun = date(2026, 5, 31)  # Sunday — valid Israeli court day
    assert sun not in blocked


def test_summer_recess_all_of_august_blocked():
    from holidays import get_blocked_days
    blocked = get_blocked_days(2026)
    d = date(2026, 8, 1)
    while d.month == 8:
        assert d in blocked, f"August {d.day} should be blocked"
        # Note: Saturdays and Fridays in August take priority over summer recess
        reason = blocked[d]
        if d.weekday() == 5:  # Saturday
            assert reason == "שבת"
        elif d.weekday() == 4:  # Friday
            assert reason == "יום שישי"
        else:
            assert reason == "פגרת קיץ"
        d += timedelta(days=1)


def test_rosh_hashana_blocked():
    """Rosh Hashana 5787 = Sep 12-13, 2026 per hdate.

    Note: Sep 12 is Saturday (takes priority over holiday), Sep 13 is Sunday.
    """
    from holidays import get_blocked_days
    blocked = get_blocked_days(2026)
    assert date(2026, 9, 12) in blocked
    assert date(2026, 9, 13) in blocked
    # Sep 12 is Saturday, so it returns "שבת" due to priority order
    assert blocked[date(2026, 9, 12)] == "שבת"
    assert "ראש השנה" in blocked[date(2026, 9, 13)]


def test_erev_yom_kippur_blocked():
    """Erev Yom Kippur = Sep 20, 2026."""
    from holidays import get_blocked_days
    blocked = get_blocked_days(2026)
    assert date(2026, 9, 20) in blocked
    assert "ערב יום הכיפורים" in blocked[date(2026, 9, 20)]


def test_yom_kippur_blocked():
    """Yom Kippur 5787 = Sep 21, 2026 per hdate."""
    from holidays import get_blocked_days
    blocked = get_blocked_days(2026)
    assert date(2026, 9, 21) in blocked
    assert "כיפור" in blocked[date(2026, 9, 21)]


def test_sukkot_blocked():
    """Sukkot 5787 = Sep 26, 2026 (first day)."""
    from holidays import get_blocked_days
    blocked = get_blocked_days(2026)
    assert date(2026, 9, 26) in blocked


def test_hol_hamoed_sukkot_blocked():
    """Chol HaMoed Sukkot (court recess) = Sep 27 - Oct 1, 2026."""
    from holidays import get_blocked_days
    blocked = get_blocked_days(2026)
    for day in [27, 28, 29, 30]:
        d = date(2026, 9, day)
        assert d in blocked, f"Sep {day} (Chol HaMoed Sukkot) should be blocked"
    assert date(2026, 10, 1) in blocked


def test_shmini_atzeret_blocked():
    """Shmini Atzeret = Oct 3, 2026."""
    from holidays import get_blocked_days
    blocked = get_blocked_days(2026)
    assert date(2026, 10, 3) in blocked


def test_pesach_blocked():
    """Pesach = Apr 2 + Apr 8, 2026."""
    from holidays import get_blocked_days
    blocked = get_blocked_days(2026)
    assert date(2026, 4, 2) in blocked   # pesach
    assert date(2026, 4, 8) in blocked   # pesach_vii


def test_hol_hamoed_pesach_blocked():
    """Chol HaMoed Pesach (court recess) = Apr 3-6, 2026."""
    from holidays import get_blocked_days
    blocked = get_blocked_days(2026)
    for day in [3, 4, 5, 6]:
        d = date(2026, 4, day)
        assert d in blocked, f"Apr {day} (Chol HaMoed Pesach) should be blocked"


def test_shavuot_blocked():
    """Shavuot = May 22, 2026."""
    from holidays import get_blocked_days
    blocked = get_blocked_days(2026)
    assert date(2026, 5, 22) in blocked


def test_yom_hashoah_blocked():
    """Yom HaShoah = Apr 14, 2026."""
    from holidays import get_blocked_days
    blocked = get_blocked_days(2026)
    assert date(2026, 4, 14) in blocked


def test_yom_hazikaron_blocked():
    """Yom HaZikaron = Apr 21, 2026."""
    from holidays import get_blocked_days
    blocked = get_blocked_days(2026)
    assert date(2026, 4, 21) in blocked


def test_yom_haatzmaut_blocked():
    """Yom HaAtzmaut = Apr 22, 2026."""
    from holidays import get_blocked_days
    blocked = get_blocked_days(2026)
    assert date(2026, 4, 22) in blocked


def test_is_court_day_true():
    from holidays import get_blocked_days, is_court_day
    blocked = get_blocked_days(2026)
    wed = date(2026, 5, 27)  # Wednesday, no holiday
    assert is_court_day(wed, blocked) is True


def test_is_court_day_false_saturday():
    from holidays import get_blocked_days, is_court_day
    blocked = get_blocked_days(2026)
    sat = date(2026, 5, 30)
    assert is_court_day(sat, blocked) is False


def test_get_block_reason_saturday():
    from holidays import get_blocked_days, get_block_reason
    blocked = get_blocked_days(2026)
    assert get_block_reason(date(2026, 5, 30), blocked) == "שבת"


def test_get_block_reason_not_blocked():
    from holidays import get_blocked_days, get_block_reason
    blocked = get_blocked_days(2026)
    assert get_block_reason(date(2026, 5, 27), blocked) == ""
