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
    return "now" if (due - today).days <= 5 else "soon"


def next_step(case: dict, today: date) -> Step:
    ap = case["approval"]
    start, end, length = _d(ap["start"]), _d(ap["end"]), ap["length_months"]
    closure = case.get("closure") or {}
    ren = case.get("renewal") or {}
    mac = case.get("mac") or {}
    interview = ren.get("interview") or {}
    notice = _d(ren.get("notice_sent"))
    last_call_day = az.last_workday_on_or_before(end)

    # 1. Case closed: is there still a window to restart without a new application?
    if closure.get("date"):
        cdate = _d(closure["date"])
        if closure["reason"] == "renewal_not_completed":
            due = az.reopen_deadline_after_end(end)
            if today <= due:
                return Step("reopen_after_renewal_lapse", due, _urgency(due, today), "online_or_office", "renewal",
                            {"period_end": end.isoformat()})
            return Step("reapply", None, "now", "online", "renewal", {})
        if closure["reason"] == "mac_no_response":
            due = az.mac_reinstate_deadline(cdate)
            eff = az.mac_closure_effective(cdate)
            months_left = (end.year - eff.year) * 12 + end.month - eff.month + 1
            if today <= due and months_left >= 1:
                return Step("reinstate_after_mac", due, _urgency(due, today), "online_or_phone", "mac",
                            {"closed_on": eff.isoformat()})
            return Step("reapply", None, "now", "online", "mac", {})
        return Step("case_closed_call", None, "now", "phone", "renewal", {})

    # 2. Period over with no closure on record: the feed is behind or the renewal lapsed.
    if today > end:
        due = az.reopen_deadline_after_end(end)
        if today <= due:
            return Step("reopen_after_renewal_lapse", due, _urgency(due, today), "online_or_office", "renewal",
                        {"period_end": end.isoformat()})
        return Step("case_closed_call", None, "now", "phone", "renewal", {})

    # 3. Document requests: overdue ones first, then the earliest still open.
    reqs = []
    for v in case.get("verifications", []):
        if v.get("received"):
            continue
        r = _d(v["requested"])
        at_renewal = bool(notice and r >= notice)
        reqs.append((az.verification_due(r, end, at_renewal), v))
    overdue = [x for x in reqs if x[0] < today]
    open_ = [x for x in reqs if x[0] >= today]
    if overdue:
        due, v = min(overdue, key=lambda x: x[0])
        return Step("documents_overdue", due, "now", "phone", "renewal" if notice else "verification",
                    {"items": v["items"]})
    if open_:
        due, v = min(open_, key=lambda x: x[0])
        return Step("send_documents", due, _urgency(due, today), "online_upload_or_office",
                    "renewal" if notice and _d(v["requested"]) >= notice else "verification", {"items": v["items"]})

    # 4. Benefit cut or stop announced: 10 days to appeal and keep benefits meanwhile.
    aa = case.get("adverse_action")
    hearing = None
    if aa:
        nd = _d(aa["notice_date"])
        keep, hearing_by = az.appeal_keep_benefits_due(nd), az.appeal_due(nd)
        if today <= keep:
            return Step("review_benefit_change", keep, _urgency(keep, today), "phone", "appeal",
                        {"amount_before": aa["amount_before"], "amount_after": aa["amount_after"],
                         "hearing_by": hearing_by.isoformat()})
        if today <= hearing_by:
            hearing = Step("hearing_still_open", hearing_by, "info", "phone", "appeal",
                           {"amount_before": aa["amount_before"], "amount_after": aa["amount_after"]})

    # 5. Renewal path.
    if notice and today >= notice:
        status = interview.get("status")
        if status == "missed":
            return Step("reschedule_interview", last_call_day, _urgency(last_call_day, today), "phone_interview",
                        "renewal", {})
        if status == "scheduled":
            appt = _d(interview["appointment"])
            if today <= appt:
                return Step("attend_interview", appt, _urgency(appt, today), "phone_interview", "renewal",
                            {"appointment": interview["appointment"]})
            return Step("interview_check", last_call_day, _urgency(last_call_day, today), "phone_interview",
                        "renewal", {"appointment": interview["appointment"]})
        if not ren.get("received"):
            due = az.renewal_due(end, notice)
            if today <= due:
                return Step("renew", due, _urgency(due, today), "online", "renewal", {"period_end": end.isoformat()})
            return Step("renew_late", last_call_day, "now", "online", "renewal", {"period_end": last_call_day.isoformat()})
        if status in (None, "none"):
            return Step("schedule_interview", last_call_day, _urgency(last_call_day, today), "phone_interview",
                        "renewal", {})
        return Step("waiting_on_des", None, "info", "none", "renewal", {})

    # 6. Check-in form (mid approval contact) out and not returned.
    first = _d(mac.get("first_notice"))
    if first and not mac.get("returned") and today >= first:
        sent = _d(mac.get("second_notice")) or first
        due = az.next_workday_on_or_after(sent + timedelta(days=10))
        return Step("return_mac_form", due, _urgency(due, today), "online_or_phone", "mac",
                    {"closes_on": az.mac_auto_close(start, length).isoformat(),
                     "second_notice": bool(mac.get("second_notice"))})

    # 7. Work rules: two of three countable months used.
    ab = case.get("abawd") or {}
    if ab.get("subject") and not ab.get("exemption") and ab.get("countable_months_used", 0) >= 2:
        nxt = az.month_end(today)
        return Step("report_work_hours", nxt, _urgency(nxt, today), "phone", "abawd",
                    {"months_used": ab["countable_months_used"]})

    if hearing:
        return hearing

    # 8. Nothing due: the next date that matters.
    upcoming = []
    m1 = az.mac_first_notice(start, length)
    if m1 and m1 > today:
        upcoming.append(("mac_form_coming", m1))
    rn = az.renewal_notice_date(end)
    if rn > today:
        upcoming.append(("renewal_notice_coming", rn))
    kind, when = min(upcoming, key=lambda x: x[1]) if upcoming else ("all_set", None)
    return Step(kind, when, "info", "none", "mac" if kind == "mac_form_coming" else "renewal", {})
