"""Turn a state case-status record into the one next step a household should take.

Read-only by design: the step always points to the state's own channel
(online portal, phone line or office). Nothing here writes to the state system.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict, field
from datetime import date, timedelta

from . import policy_az as az


@dataclass
class Step:
    kind: str
    due: date | None
    urgency: str            # "now" (due in 5 days or less, or overdue), "soon", "info"
    channel: str            # where the household acts
    rule: str               # which policy rule set the date
    facts: dict = field(default_factory=dict)

    def to_dict(self, today: date) -> dict:
        d = asdict(self)
        d["due"] = self.due.isoformat() if self.due else None
        d["days_left"] = (self.due - today).days if self.due else None
        return d


def _d(s):
    return date.fromisoformat(s) if s else None


def _urgency(due: date | None, today: date) -> str:
    if due is None:
        return "info"
    left = (due - today).days
    return "now" if left <= 5 else "soon"


def next_step(case: dict, today: date) -> Step:
    ap = case["approval"]
    start, end, length = _d(ap["start"]), _d(ap["end"]), ap["length_months"]
    closure = case.get("closure") or {}
    ren = case.get("renewal") or {}
    mac = case.get("mac") or {}
    interview = ren.get("interview") or {}

    # 1. Case already closed: is there still a short window to reopen without a new application?
    if closure.get("date"):
        cdate = _d(closure["date"])
        if closure["reason"] == "renewal_not_completed":
            due = az.reopen_deadline_after_end(end)
            if today <= due:
                return Step("reopen_after_renewal_lapse", due, _urgency(due, today), "online_or_office",
                            "renewal", {"period_end": end.isoformat()})
            return Step("reapply", None, "now", "online", "renewal", {})
        if closure["reason"] == "mac_no_response":
            due = az.mac_reinstate_deadline(cdate)
            months_left = (end.year - cdate.year) * 12 + end.month - cdate.month
            if today <= due and months_left >= 1:
                return Step("reinstate_after_mac", due, _urgency(due, today), "online_or_phone", "mac",
                            {"closed_on": cdate.isoformat()})
            return Step("reapply", None, "now", "online", "mac", {})
        return Step("reapply", None, "now", "online", "renewal", {})

    # 2. Open document requests: the tightest clock on any case.
    open_reqs = [v for v in case.get("verifications", []) if not v.get("received")]
    if open_reqs:
        req = min(open_reqs, key=lambda v: v["requested"])
        due = az.verification_due(_d(req["requested"]))
        if today <= due:
            return Step("send_documents", due, _urgency(due, today), "online_upload_or_office", "renewal",
                        {"items": req["items"]})

    # 3. Benefit cut or stop announced: 10 days to appeal and keep benefits meanwhile.
    aa = case.get("adverse_action")
    if aa:
        nd = _d(aa["notice_date"])
        keep = az.appeal_keep_benefits_due(nd)
        if today <= keep:
            return Step("review_benefit_change", keep, _urgency(keep, today), "phone", "appeal",
                        {"amount_before": aa["amount_before"], "amount_after": aa["amount_after"],
                         "hearing_by": az.appeal_due(nd).isoformat()})

    # 4. Renewal path.
    notice = _d(ren.get("notice_sent"))
    if notice and today >= notice:
        if interview.get("status") == "missed":
            return Step("reschedule_interview", end, _urgency(end, today), "phone_interview", "renewal", {})
        if interview.get("status") == "scheduled":
            appt = _d(interview["appointment"])
            if today <= appt:
                return Step("attend_interview", appt, _urgency(appt, today), "phone_interview", "renewal",
                            {"appointment": interview["appointment"]})
        if not ren.get("received"):
            due = az.renewal_due(end)
            if today <= due:
                return Step("renew", due, _urgency(due, today), "online", "renewal", {"period_end": end.isoformat()})
            return Step("renew_late", end, "now", "online", "renewal", {"period_end": end.isoformat()})
        if interview.get("status") in (None, "none"):
            return Step("schedule_interview", end, _urgency(end, today), "phone_interview", "renewal", {})
        return Step("waiting_on_des", None, "info", "none", "renewal", {})

    # 5. Mid Approval Contact form out and not returned.
    first = _d(mac.get("first_notice"))
    if first and not mac.get("returned") and today >= first:
        second = _d(mac.get("second_notice"))
        sent = second or first
        due = az.next_workday_on_or_after(sent + timedelta(days=10))
        return Step("return_mac_form", due, _urgency(due, today), "online_or_phone", "mac",
                    {"closes_on": az.mac_auto_close(start, length).isoformat(),
                     "second_notice": bool(second)})

    # 6. Work rules: two of three countable months used.
    ab = case.get("abawd") or {}
    if ab.get("subject") and not ab.get("exemption") and ab.get("countable_months_used", 0) >= 2:
        nxt = az.month_end(today)
        return Step("report_work_hours", nxt, _urgency(nxt, today), "phone", "abawd",
                    {"months_used": ab["countable_months_used"]})

    # 7. Nothing due: tell them the next date that matters.
    upcoming = []
    m1 = az.mac_first_notice(start, length)
    if m1 and m1 > today:
        upcoming.append(("mac_form_coming", m1))
    rn = az.renewal_notice_date(end)
    if rn > today:
        upcoming.append(("renewal_notice_coming", rn))
    kind, when = min(upcoming, key=lambda x: x[1]) if upcoming else ("all_set", None)
    return Step(kind, when, "info", "none", "mac" if kind == "mac_form_coming" else "renewal", {})
