"""Run every matching strategy against the statewide synthetic caseload and write results/match_study.json."""
from __future__ import annotations

import json
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from bridge.match import Index  # noqa: E402
from sim.population import build, load_assumptions  # noqa: E402

STRATEGIES = [
    ("name_dob_exact", "Name and birth date, exact"),
    ("name_dob_normalized", "Name and birth date, cleaned up (accents, nicknames, two surnames)"),
    ("name_dob_fuzzy", "Name and birth date, fuzzy (spelling and swapped day/month)"),
    ("card_only", "EBT card number only"),
    ("card_dob", "EBT card number plus a birth date on the case"),
    ("chain", "Card plus birth date; otherwise a one-time code to the phone on the case"),
]


def run(seed=None):
    a = load_assumptions()
    if seed is not None:
        a["seed"] = seed
    t0 = time.time()
    cases, users, draw = build(a)
    idx = Index(cases, draw.nick)
    out = {"households": len(cases), "app_users": len(users), "seed": a["seed"], "strategies": []}
    examples = defaultdict(list)
    on_case = [u for u in users if u.role != "helper"]
    helpers = [u for u in users if u.role == "helper"]
    out["on_case_users"], out["helpers"] = len(on_case), len(helpers)
    for key, label in STRATEGIES:
        fn = getattr(idx, key)
        tally, helper_tally = Counter(), Counter()
        by_noise = defaultdict(Counter)
        for u in users:
            kind, cid = fn(u)
            if kind == "step_up":
                ok = cid == u.case_id
                if ok and idx.case[cid].phone_ok:
                    kind = "linked_after_code"
                elif ok:
                    kind = "code_failed"
                else:
                    kind = "code_blocked_wrong_case"   # code goes to the other case's phone, so no link
            elif kind == "link":
                kind = "correct" if cid == u.case_id else "wrong"
                if kind == "wrong" and len(examples[key]) < 5:
                    rec = idx.case[cid].adults
                    examples[key].append({"typed": f"{u.first} {u.last} {u.dob}", "noise": u.noise,
                                          "linked_to": [f"{p.first.title()} {p.last.title()} {p.dob}" for p in rec]})
            if u.role == "helper":
                # A helper is not on the case. Whatever the method returns, the honest outcome is the
                # authorized-representative path; record what the method would have done.
                helper_tally[kind] += 1
                continue
            tally[kind] += 1
            by_noise[u.noise[0] if u.noise else "clean"][kind] += 1
        n = len(on_case)
        linked = tally["correct"] + tally["linked_after_code"]
        out["strategies"].append({
            "key": key, "label": label, "counts": dict(tally), "helper_counts": dict(helper_tally),
            "linked": linked, "linked_pct": 100 * linked / n,
            "wrong": tally["wrong"],
            "by_noise": {k: dict(v) for k, v in by_noise.items()},
        })
    out["wrong_examples"] = examples
    out["attacks"] = {k: {s: idx.opens_case(s, k) for s, _ in STRATEGIES} for k in idx.ATTACKS}
    out["attack_labels"] = idx.ATTACKS
    noise = Counter(x for u in users for x in u.noise)
    out["noise_counts"] = dict(noise)
    out["roles"] = dict(Counter(u.role for u in users))
    # Collisions that exist in the caseload itself: same first name, last name and DOB on two different cases.
    out["same_name_dob_pairs"] = sum(len(v) - 1 for v in idx.exact.values() if len(v) > 1)
    out["seconds"] = round(time.time() - t0, 1)
    return out


if __name__ == "__main__":
    seeds = [int(s) for s in sys.argv[1:]] or [20261208, 7, 99]
    runs = [run(s) for s in seeds]
    (ROOT / "results").mkdir(exist_ok=True)
    json.dump(runs, open(ROOT / "results" / "match_study.json", "w"), indent=1, default=str)
    for r in runs:
        print("seed", r["seed"], "users", r["app_users"], "pairs", r["same_name_dob_pairs"], r["seconds"], "s")
        for s in r["strategies"]:
            print(f"  {s['key']:22s} linked {s['linked_pct']:6.3f}%  wrong {s['wrong']:4d}  {s['counts']} helpers {s['helper_counts']}")
