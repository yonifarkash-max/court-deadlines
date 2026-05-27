from flask import Flask, render_template, request
from datetime import date
from hdate import HDateInfo
from holidays import calculate_deadline

app = Flask(__name__)

HEBREW_WEEKDAYS = ["ב", "ג", "ד", "ה", "ו", "ש", "א"]


@app.template_filter("hebrew_day")
def hebrew_day_filter(d: date) -> str:
    return HEBREW_WEEKDAYS[d.weekday()]


def _to_hebrew_date_str(d: date) -> str:
    try:
        info = HDateInfo(date=d)
        return str(info.hdate)
    except Exception:
        return ""


def _recess_warning(d: date) -> str | None:
    """Warn if deadline is within 7 days before the August summer recess."""
    if d.month == 7 and d.day >= 25:
        return "שים לב: המועד קרוב לפגרת הקיץ (1 באוגוסט). ודא שלא יידחה אל תוכה."
    return None


@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    error = None
    form = {
        "start_date": date.today().isoformat(),
        "days": "",
        "count_type": "calendar",
    }

    if request.method == "POST":
        form["start_date"] = request.form.get("start_date", "")
        form["days"] = request.form.get("days", "")
        form["count_type"] = request.form.get("count_type", "calendar")

        try:
            if not form["start_date"]:
                raise ValueError("נא להזין תאריך המצאה")

            try:
                start_date = date.fromisoformat(form["start_date"])
            except ValueError:
                raise ValueError("תאריך לא חוקי — נסה בפורמט YYYY-MM-DD")

            if not form["days"]:
                raise ValueError("נא להזין מספר ימים")

            try:
                days = int(form["days"])
            except ValueError:
                raise ValueError("מספר ימים חייב להיות מספר שלם")

            if days < 1:
                raise ValueError("מספר הימים חייב להיות לפחות 1")

            if days > 1825:  # 5 years max
                raise ValueError("מספר הימים לא יכול לעלות על 1825 (5 שנים)")

            if form["count_type"] not in ("calendar", "business"):
                raise ValueError("סוג ספירה לא חוקי")

            result = calculate_deadline(start_date, days, form["count_type"])
            result["deadline_hebrew"] = _to_hebrew_date_str(result["deadline"])
            result["warning"] = _recess_warning(result["deadline"])

        except ValueError as e:
            error = str(e)
        except Exception:
            error = "שגיאה פנימית — אנא נסה שנית"

    return render_template("index.html", result=result, error=error, form=form)
