from datetime import date, timedelta
import warnings
from hdate import HDateInfo


# Maps hdate holiday.name → (Hebrew display reason, should_block)
# Keys are English identifiers returned by HDateInfo(date=d).holidays[i].name
HOLIDAY_MAP: dict[str, tuple[str, bool]] = {
    "rosh_hashana_i":      ("ראש השנה", True),
    "rosh_hashana_ii":     ("ראש השנה", True),
    "erev_yom_kippur":     ("ערב יום הכיפורים", True),
    "yom_kippur":          ("יום הכיפורים", True),
    "sukkot":              ("סוכות", True),
    "hol_hamoed_sukkot":   ("חול המועד סוכות — פגרת בית משפט", True),
    "hoshana_raba":        ("הושענא רבה", True),
    "shmini_atzeret":      ("שמיני עצרת", True),
    "simchat_torah":       ("שמחת תורה", True),
    "pesach":              ("פסח", True),
    "hol_hamoed_pesach":   ("חול המועד פסח — פגרת בית משפט", True),
    "pesach_vii":          ("שביעי של פסח", True),
    "shavuot":             ("שבועות", True),
    "yom_haatzmaut":       ("יום העצמאות", True),
    "yom_hazikaron":       ("יום הזיכרון", True),
    "yom_hashoah":         ("יום השואה", True),
}


def _get_reason(d: date) -> str | None:
    """Return Hebrew blocking reason for d, or None if d is a valid court day.

    Priority: Saturday > Friday > August recess > Jewish holidays/memorial days.
    """
    if d.weekday() == 5:   # Saturday
        return "שבת"
    if d.weekday() == 4:   # Friday — courts do not sit
        return "יום שישי"
    if d.month == 8:       # August — summer court recess
        return "פגרת קיץ"
    # Check Jewish holidays and memorial days via hdate
    try:
        info = HDateInfo(date=d)
        for holiday in info.holidays:
            entry = HOLIDAY_MAP.get(holiday.name)
            if entry:
                display, should_block = entry
                if should_block:
                    return display
    except Exception as e:
        warnings.warn(f"hdate failed for {d}: {e}", RuntimeWarning, stacklevel=2)

    return None


def get_blocked_days(year: int) -> dict[date, str]:
    """Return {date: reason} for every blocked day in the given Gregorian year."""
    blocked: dict[date, str] = {}
    d = date(year, 1, 1)
    while d.year == year:
        reason = _get_reason(d)
        if reason:
            blocked[d] = reason
        d += timedelta(days=1)
    return blocked


def is_court_day(d: date, blocked: dict[date, str]) -> bool:
    """Return True if d is a valid court working day."""
    return d not in blocked


def get_block_reason(d: date, blocked: dict[date, str]) -> str:
    """Return the Hebrew reason d is blocked, or empty string if it is not blocked."""
    return blocked.get(d, "")


def calculate_deadline(
    start_date: date,
    days: int,
    count_type: str,
) -> dict:
    """
    Calculate the court submission deadline.

    start_date: date of service (יום ההמצאה). Day 1 = start_date + 1.
    days: number of days allowed (e.g. 45).
    count_type: "calendar" or "business".

    Returns: {deadline, skipped_days, count_type, days_input, start_date}
    """
    # Pre-load blocked days for all years we might span.
    # Business-day mode over a long recess can stretch ~2x, so use a generous buffer.
    buffer = days * 3 + 40
    end_estimate = start_date + timedelta(days=buffer)
    years_needed: set[int] = set(range(start_date.year, end_estimate.year + 1))
    blocked: dict[date, str] = {}
    for yr in years_needed:
        blocked.update(get_blocked_days(yr))

    skipped_days: list[dict] = []

    if count_type == "calendar":
        raw_deadline = start_date + timedelta(days=days)
        while raw_deadline in blocked:
            skipped_days.append({"date": raw_deadline, "reason": blocked[raw_deadline]})
            raw_deadline += timedelta(days=1)
            if raw_deadline.year not in years_needed:
                blocked.update(get_blocked_days(raw_deadline.year))
                years_needed.add(raw_deadline.year)
        deadline = raw_deadline

    elif count_type == "business":
        current = start_date + timedelta(days=1)
        count = 0
        while count < days:
            if current.year not in years_needed:
                blocked.update(get_blocked_days(current.year))
                years_needed.add(current.year)
            if current not in blocked:
                count += 1
                if count == days:
                    break
            else:
                skipped_days.append({"date": current, "reason": blocked[current]})
            current += timedelta(days=1)
        deadline = current

    else:
        raise ValueError(f"count_type must be 'calendar' or 'business', got {count_type!r}")

    return {
        "deadline": deadline,
        "skipped_days": skipped_days,
        "count_type": count_type,
        "days_input": days,
        "start_date": start_date,
    }
