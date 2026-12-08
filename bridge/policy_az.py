"""Arizona Nutrition Assistance (SNAP) timing rules used by the next-step engine.

Every rule cites the public DES policy page it comes from. Dates are computed,
never typed by hand, so a rule change is a one-line edit here.
"""
from __future__ import annotations

import calendar
from datetime import date, timedelta

SOURCES = {
    "renewal": "DES FAA6 The Renewal Process, dbmefaapolicy.azdes.gov/tempsean4staff/FAA6/Renewals.html",
    "mac": "DES FAA6.A02A.01 NA 12 or 24 Month MAC (Revision 50), dbmefaapolicy.azdes.gov",
    "abawd": "FNS OBBB ABAWD implementation memo; DES Nutrition Assistance work rules (ages 18 to 64, 80 hours a month, 3 countable months in 36)",
    "appeal": "DES Food Assistance appeals page, des.az.gov/services/basic-needs/food-assistance/appeals: hearing within 90 days; within 10 days to keep benefits during the appeal, possibly repaid if DES wins",
    "holidays": "Federal holidays Arizona state offices observe (no Juneteenth); confirm with DES",
}

# Arizona state office holidays, 2026 to 2027 (observed dates).
HOLIDAYS = {
    date(2026, 1, 1), date(2026, 1, 19), date(2026, 2, 16), date(2026, 5, 25),
    date(2026, 7, 3), date(2026, 9, 7), date(2026, 10, 12), date(2026, 11, 11),
    date(2026, 11, 26), date(2026, 12, 25),
    date(2027, 1, 1), date(2027, 1, 18), date(2027, 2, 15), date(2027, 5, 31),
    date(2027, 7, 5), date(2027, 9, 6), date(2027, 10, 11), date(2027, 11, 11),
    date(2027, 11, 25), date(2027, 12, 24), date(2027, 12, 31),
}

PHONE_GENERAL = "1-855-432-7587"
PHONE_INTERVIEW = "1-855-777-8590"


def is_workday(d: date) -> bool:
    return d.weekday() < 5 and d not in HOLIDAYS


def next_workday_on_or_after(d: date) -> date:
    while not is_workday(d):
        d += timedelta(days=1)
    return d


def first_workday(year: int, month: int) -> date:
    return next_workday_on_or_after(date(year, month, 1))


def add_months(d: date, n: int) -> date:
    y, m = divmod(d.month - 1 + n, 12)
    y += d.year
    m += 1
    return date(y, m, min(d.day, calendar.monthrange(y, m)[1]))


def month_start(d: date) -> date:
    return d.replace(day=1)


def month_end(d: date) -> date:
    return d.replace(day=calendar.monthrange(d.year, d.month)[1])


def nth_month(period_start: date, n: int) -> date:
    """First day of month n (1-based) of an approval period."""
    return add_months(month_start(period_start), n - 1)


# --- Renewal (FAA6 Renewals) -------------------------------------------------

def renewal_notice_date(period_end: date) -> date:
    """X009 'Benefits Ending' notice: 12th (or next workday) of the month before the last month."""
    last_month = month_start(period_end)
    before = add_months(last_month, -1)
    return next_workday_on_or_after(before.replace(day=12))


def renewal_due(period_end: date, notice_sent: date | None = None) -> date:
    """Timely if received within 15 days of the ending notice or by the 15th of the last month,
    whichever is later (either one makes the renewal timely)."""
    fifteenth = month_start(period_end).replace(day=15)
    if notice_sent:
        return max(fifteenth, notice_sent + timedelta(days=15))
    return fifteenth


def last_workday_on_or_before(d: date) -> date:
    while not is_workday(d):
        d -= timedelta(days=1)
    return d


def renewal_verification_cap(period_end: date) -> date:
    """At renewal, papers are due no later than one workday before the last workday of the period."""
    return last_workday_on_or_before(last_workday_on_or_before(period_end) - timedelta(days=1))


def reopen_deadline_after_end(period_end: date) -> date:
    """Late compliance within 30 calendar days after the period ends reopens the case (prorated)."""
    return period_end + timedelta(days=30)


# --- Verification (F011 request) ---------------------------------------------

def verification_due(request_date: date, period_end: date | None = None, at_renewal: bool = False) -> date:
    """Ten calendar days; moves to the next workday if day ten is a weekend or holiday.
    During a renewal the date can't be later than the renewal cap above."""
    due = next_workday_on_or_after(request_date + timedelta(days=10))
    if at_renewal and period_end:
        due = min(due, renewal_verification_cap(period_end))
    return due


# --- Mid Approval Contact (FAA6.A02A.01) -------------------------------------

def mac_month(length_months: int) -> int | None:
    return {12: 5, 24: 11}.get(length_months)


def mac_first_notice(period_start: date, length_months: int) -> date | None:
    m = mac_month(length_months)
    if m is None:
        return None
    mm = nth_month(period_start, m)
    return first_workday(mm.year, mm.month)


def mac_second_notice(period_start: date, length_months: int) -> date | None:
    m = mac_month(length_months)
    if m is None:
        return None
    return nth_month(period_start, m).replace(day=23)


def mac_auto_close(period_start: date, length_months: int) -> date | None:
    m = mac_month(length_months)
    if m is None:
        return None
    return nth_month(period_start, m + 1).replace(day=23)


def mac_closure_effective(run_date: date) -> date:
    """The auto-close runs on the 23rd; benefits stop effective the first of the following month."""
    return add_months(month_start(run_date), 1)


def mac_reinstate_deadline(run_date: date) -> date:
    """30 calendar days, counted from the effective date of closure. The policy page also says
    'date of closure' in one place; this reading is the one that never tells a household to
    reapply too early. Open question for the agency (docs/integration_spec.md)."""
    return mac_closure_effective(run_date) + timedelta(days=30)


# --- Notices of adverse action -----------------------------------------------

def appeal_keep_benefits_due(notice_date: date) -> date:
    return notice_date + timedelta(days=10)


def appeal_due(notice_date: date) -> date:
    return notice_date + timedelta(days=90)
