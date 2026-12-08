"""Generate docs/index.html from the build's own outputs. Rerun after any change:

    python scripts/build_demo.py && python scripts/demo_chrome.py docs/index.html --repo case-status-bridge
"""
from __future__ import annotations

import html
import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from bridge.copy import render, say_date  # noqa: E402
from bridge.next_step import next_step  # noqa: E402
from scripts.demo_cases import PERSONAS  # noqa: E402
from tests.test_next_step import SCENARIOS  # noqa: E402

E = html.escape
RULE_TEXT = {
    "renewal": "Renewal: notice on the 12th of the month before the last month; due by the 15th of the last month or 15 days after the notice, whichever is later; papers asked for at renewal are due by the workday before the last workday; 30 days after the end to reopen (DES FAA6, The Renewal Process).",
    "verification": "Papers: due 10 calendar days after the request, moved to the next workday if that day is a weekend or state holiday (DES FAA6).",
    "mac": "Check-in form (mid approval contact): sent on the first workday of month 5 (month 11 for 24 months); 10 days to answer; second notice on the 23rd; closes effective the first of the next month; 30 days from then to reinstate (DES FAA6.A02A.01).",
    "appeal": "Notice of a cut: ask for a hearing within 10 days to keep the current amount during the appeal (it may have to be repaid if DES wins); 90 days to ask at all (DES Food Assistance appeals page).",
    "abawd": "Work rules: adults 18 to 64 without an exception get 3 months in 3 years without 80 hours a month of work or a work program.",
}
SITUATION = {
    "maria": "Renewal notice came last week",
    "dwayne": "Check-in form just went out",
    "lupe": "DES asked for documents, day ten is Christmas",
    "anh": "Missed the renewal interview",
    "rosa": "Closed for a missing check-in form",
    "kevin": "Two of three months used under work rules",
    "teresa": "Benefit cut announced last week",
    "james": "24-month period, nothing due",
}


def personas():
    out = []
    for key, name, dob, card, today, case in PERSONAS:
        t = date.fromisoformat(today)
        st = next_step(case, t).to_dict(t)
        out.append({
            "key": key, "name": name, "situation": SITUATION[key], "today": say_date(t, "en"),
            "today_es": say_date(t, "es"), "step": st, "rule": RULE_TEXT[st["rule"]],
            "en": render(st, "en"), "es": render(st, "es"),
            "api": {"approval": case["approval"], "renewal": case.get("renewal") or {}, "mac": case.get("mac") or {},
                    "verifications": case.get("verifications") or [], "adverse_action": case.get("adverse_action"),
                    "abawd": case.get("abawd"), "closure": case.get("closure")},
        })
    return out


def bars(run):
    order = ["name_dob_exact", "name_dob_normalized", "name_dob_fuzzy", "card_only", "card_dob", "chain"]
    short = {"name_dob_exact": "Name + birth date, exact", "name_dob_normalized": "Name + birth date, cleaned up",
             "name_dob_fuzzy": "Name + birth date, fuzzy", "card_only": "Card number only",
             "card_dob": "Card + birth date", "chain": "Card + birth date, else code"}
    S = {s["key"]: s for s in run["strategies"]}
    n = run["on_case_users"]
    W, L, R, rowh, gap, top = 760, 210, 70, 26, 16, 8
    span = W - L - R
    y = top
    parts = []
    for k in order:
        c = S[k]["counts"]
        segs = [("direct", c.get("correct", 0)), ("code", c.get("linked_after_code", 0)),
                ("wrong", c.get("wrong", 0)),
                ("miss", c.get("none", 0) + c.get("ambiguous", 0) + c.get("code_failed", 0) + c.get("code_blocked_wrong_case", 0))]
        x = L
        rec = 'class="rec"' if k == "chain" else ""
        parts.append(f'<text x="{L-12}" y="{y+rowh/2+5}" text-anchor="end" {rec}>{E(short[k])}</text>')
        for cls, v in segs:
            w = span * v / n
            if w > 0:
                parts.append(f'<rect class="b-{cls}" x="{x:.1f}" y="{y}" width="{w:.1f}" height="{rowh}" rx="3"><title>{v:,} of {n:,}</title></rect>')
            x += w
        pct = 100 * S[k]["linked"] / n
        parts.append(f'<text x="{W-R+10}" y="{y+rowh/2+5}" class="pct">{pct:.1f}%</text>')
        y += rowh + gap
    for t in (0, 25, 50, 75, 100):
        x = L + span * t / 100
        parts.append(f'<line x1="{x}" x2="{x}" y1="{top-4}" y2="{y-gap+4}" class="tick"/><text x="{x}" y="{y+10}" text-anchor="middle" class="ax">{t}%</text>')
    h = y + 18
    return f'<svg viewBox="0 0 {W} {h}" role="img" aria-label="Share of app users linked to their own case under each matching method" class="bars">{"".join(parts)}</svg>'


def main():
    runs = json.load(open(ROOT / "results" / "match_study.json"))
    run = runs[0]
    S = {s["key"]: s for s in run["strategies"]}
    n = run["on_case_users"]
    ch = S["chain"]["counts"]
    pct = lambda k: f'{100 * S[k]["linked"] / n:.1f}'
    wrong = lambda r, k: (lambda s: s["counts"].get("wrong", 0) + s["helper_counts"].get("wrong", 0))(
        next(x for x in r["strategies"] if x["key"] == k))
    name_wrong = [wrong(r, k) for r in runs for k in ("name_dob_exact", "name_dob_normalized", "name_dob_fuzzy")]
    chain_wrong = sum(wrong(r, "chain") for r in runs)
    total_users = sum(r["app_users"] for r in runs)
    P = personas()
    rows = []
    for name, c, today, kind, due in SCENARIOS:
        t = date.fromisoformat(today)
        r = render(next_step(c, t).to_dict(t), "en")
        rows.append(f'<tr><td class="tx">{E(name[0].upper() + name[1:])}</td><td class="n">{today}</td>'
                    f'<td>{E(r["title"])}</td><td class="n">{due or "none"}</td></tr>')
    att = run["attacks"]
    labels = run["attack_labels"]
    order = ["name_dob_exact", "card_only", "card_dob", "chain"]
    heads = {"name_dob_exact": "Any name + birth date method", "card_only": "Card only",
             "card_dob": "Card + birth date", "chain": "Recommended"}
    arows = "".join(
        f'<tr><td class="tx">{E(labels[a])}</td>' + "".join(
            f'<td><span class="op {"open" if att[a][s] else "shut"}">{"Opens the case" if att[a][s] else "Blocked"}</span></td>'
            for s in order) + "</tr>" for a in labels)

    data = json.dumps(P).replace("</", "<\\/")
    page = TEMPLATE
    rep = {
        "%%N_HH%%": f'{run["households"]:,}', "%%N_USERS%%": f"{n:,}",
        "%%N_ONCASE%%": f"{n:,}", "%%N_HELPERS%%": f'{run["helpers"]:,}',
        "%%EXACT%%": pct("name_dob_exact"), "%%FUZZY%%": pct("name_dob_fuzzy"),
        "%%CHAIN%%": pct("chain"), "%%CARDDOB%%": pct("card_dob"),
        "%%CODE%%": f'{100*ch.get("linked_after_code",0)/n:.1f}', "%%CODEFAIL%%": f'{100*ch.get("code_failed",0)/n:.1f}',
        "%%WRONGMAX%%": str(max(name_wrong)), "%%CHAINWRONG%%": str(chain_wrong), "%%TOTALUSERS%%": f"{total_users:,}",
        "%%EXACTMISS%%": f'{n - S["name_dob_exact"]["linked"]:,}',
        "%%DROPPED%%": f'{run["noise_counts"].get("dropped_second_surname",0):,}',
        "%%NICK%%": f'{run["noise_counts"].get("nickname",0):,}',
        "%%PAIRS%%": str(run["same_name_dob_pairs"]),
        "%%BARS%%": bars(run), "%%ROWS%%": "".join(rows), "%%NROWS%%": str(len(rows)), "%%AROWS%%": arows,
        "%%AHEAD%%": "".join(f"<th>{E(heads[s])}</th>" for s in order), "%%DATA%%": data,
    }
    for k, v in rep.items():
        page = page.replace(k, v)
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs" / "index.html").write_text(page, encoding="utf-8")
    (ROOT / "docs" / ".nojekyll").write_text("")
    print("wrote docs/index.html")


TEMPLATE = (ROOT / "scripts" / "page_template.html").read_text(encoding="utf-8") if (ROOT / "scripts" / "page_template.html").exists() else ""

if __name__ == "__main__":
    main()
