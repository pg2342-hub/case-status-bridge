from datetime import date

import pytest
from bridge.readability import fk_grade

from bridge.next_step import next_step
from bridge.copy import render, T


def case(start, end, length=12, **kw):
    c = {"approval": {"start": start, "end": end, "length_months": length},
         "renewal": {}, "mac": {}, "verifications": []}
    c.update(kw)
    return c


A = ("2026-06-01", "2027-05-31")   # 12-month period
B = ("2026-09-01", "2027-08-31")   # 12-month period, MAC in January

# (name, case, today, expected kind, expected due)
SCENARIOS = [
    ("nothing due, renewal notice next", case(*A), "2026-12-08", "renewal_notice_coming", "2027-04-12"),
    ("mid-year form month starts on a holiday", case(*B), "2026-12-08", "mac_form_coming", "2027-01-04"),
    ("mid-year form out", case(*B, mac={"first_notice": "2027-01-04"}), "2027-01-06", "return_mac_form", "2027-01-14"),
    ("mid-year form second notice", case(*B, mac={"first_notice": "2027-01-04", "second_notice": "2027-01-23"}),
     "2027-01-25", "return_mac_form", "2027-02-02"),
    ("mid-year form returned", case(*B, mac={"first_notice": "2027-01-04", "returned": "2027-01-08"}), "2027-01-10",
     "renewal_notice_coming", "2027-07-12"),
    ("closed for a missing mid-year form, inside 30 days", case(*B, closure={"date": "2027-02-23", "reason": "mac_no_response"}),
     "2027-03-01", "reinstate_after_mac", "2027-03-25"),
    ("closed for a missing mid-year form, too late", case(*B, closure={"date": "2027-02-23", "reason": "mac_no_response"}),
     "2027-03-30", "reapply", None),
    ("documents, day ten is a weekday", case(*A, verifications=[{"requested": "2026-12-04", "items": ["pay_stubs"]}]),
     "2026-12-08", "send_documents", "2026-12-14"),
    ("documents, day ten is Christmas", case(*A, verifications=[{"requested": "2026-12-15", "items": ["rent_receipt"]}]),
     "2026-12-16", "send_documents", "2026-12-28"),
    ("documents, day ten is July 4 observed", case("2026-09-01", "2027-08-31",
     verifications=[{"requested": "2027-06-25", "items": ["id"]}]), "2027-06-28", "send_documents", "2027-07-06"),
    ("documents, day ten is Veterans Day", case(*A, verifications=[{"requested": "2026-11-01", "items": ["utility_bill"]}]),
     "2026-11-02", "send_documents", "2026-11-12"),
    ("documents already sent", case(*A, verifications=[{"requested": "2026-12-04", "items": ["pay_stubs"], "received": True}]),
     "2026-12-08", "renewal_notice_coming", "2027-04-12"),
    ("renewal open", case(*A, renewal={"notice_sent": "2027-04-12"}), "2027-04-20", "renew", "2027-05-15"),
    ("renewal late", case(*A, renewal={"notice_sent": "2027-04-12"}), "2027-05-16", "renew_late", "2027-05-31"),
    ("interview booked", case(*A, renewal={"notice_sent": "2027-04-12", "received": "2027-04-25",
     "interview": {"status": "scheduled", "appointment": "2027-05-05"}}), "2027-05-01", "attend_interview", "2027-05-05"),
    ("interview missed", case(*A, renewal={"notice_sent": "2027-04-12", "received": "2027-04-25",
     "interview": {"status": "missed"}}), "2027-05-06", "reschedule_interview", "2027-05-31"),
    ("renewal in, no interview yet", case(*A, renewal={"notice_sent": "2027-04-12", "received": "2027-04-25"}),
     "2027-04-26", "schedule_interview", "2027-05-31"),
    ("renewal in, interview done", case(*A, renewal={"notice_sent": "2027-04-12", "received": "2027-04-25",
     "interview": {"status": "completed"}}), "2027-05-08", "waiting_on_des", None),
    ("renewal lapsed, inside 30 days", case(*A, closure={"date": "2027-05-31", "reason": "renewal_not_completed"}),
     "2027-06-10", "reopen_after_renewal_lapse", "2027-06-30"),
    ("renewal lapsed, too late", case(*A, closure={"date": "2027-05-31", "reason": "renewal_not_completed"}),
     "2027-07-01", "reapply", None),
    ("benefit cut, inside 10 days", case(*A, adverse_action={"notice_date": "2026-12-01", "amount_before": 292,
     "amount_after": 188}), "2026-12-08", "review_benefit_change", "2026-12-11"),
    ("benefit cut, window passed", case(*A, adverse_action={"notice_date": "2026-11-20", "amount_before": 292,
     "amount_after": 188}), "2026-12-08", "renewal_notice_coming", "2027-04-12"),
    ("work rules, 2 of 3 months used", case(*A, abawd={"subject": True, "countable_months_used": 2}),
     "2026-12-08", "report_work_hours", "2026-12-31"),
    ("work rules, exempt", case(*A, abawd={"subject": True, "countable_months_used": 2, "exemption": "caregiver"}),
     "2026-12-08", "renewal_notice_coming", "2027-04-12"),
    ("24-month period, mid-year form in month 11", case("2026-01-01", "2027-12-31", 24), "2026-10-15", "mac_form_coming", "2026-11-02"),
    ("36-month ESAP period, no mid-year form", case("2026-01-01", "2028-12-31", 36), "2026-12-08", "renewal_notice_coming", "2028-11-13"),
    ("documents come before the mid-year form", case(*B, mac={"first_notice": "2027-01-04"}, verifications=[{"requested": "2027-01-05",
     "items": ["pay_stubs", "rent_receipt"]}]), "2027-01-06", "send_documents", "2027-01-15"),
    ("closed beats documents", case(*B, closure={"date": "2027-02-23", "reason": "mac_no_response"},
     verifications=[{"requested": "2027-02-20", "items": ["id"]}]), "2027-02-24", "reinstate_after_mac", "2027-03-25"),
    ("before the renewal notice", case(*A), "2027-04-01", "renewal_notice_coming", "2027-04-12"),
]


@pytest.mark.parametrize("name,c,today,kind,due", SCENARIOS, ids=[s[0] for s in SCENARIOS])
def test_next_step(name, c, today, kind, due):
    t = date.fromisoformat(today)
    s = next_step(c, t).to_dict(t)
    assert s["kind"] == kind
    assert s["due"] == due


@pytest.mark.parametrize("name,c,today,kind,due", SCENARIOS, ids=[s[0] for s in SCENARIOS])
@pytest.mark.parametrize("lang", ["en", "es"])
def test_copy_renders(name, c, today, kind, due, lang):
    t = date.fromisoformat(today)
    r = render(next_step(c, t).to_dict(t), lang)
    assert "{" not in r["title"] + r["body"]


def test_english_reading_level():
    worst = []
    for name, c, today, kind, due in SCENARIOS:
        t = date.fromisoformat(today)
        r = render(next_step(c, t).to_dict(t), "en")
        g = fk_grade(r["body"])
        worst.append((g, name))
    assert max(worst)[0] <= 6.5, max(worst)


def test_every_kind_has_both_languages():
    for k, v in T.items():
        assert len(v) == 4 and all(v), k
