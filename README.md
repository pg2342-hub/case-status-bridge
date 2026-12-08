# case-status-bridge

**Demo page:** https://pranavgudise.dev/case-status-bridge/

A prototype of a benefits app that reads a household's SNAP case status from the state and turns it into one next step with a date, in English and Spanish. The rules come from Arizona Nutrition Assistance policy (renewal, the check-in form, document requests, notices of a benefit cut, work rules). The state side is a mock read-only API. Reminders and the linking screens are described in the spec, not built.

It also tests how to link an app user to the right case without opening anyone else's.

## What it found

On a synthetic caseload at Arizona's scale (380,000 households, between the state's 455,000 families in July 2025 and 235,000 in April 2026; names drawn from Census and SSA tables), 91,954 app users on a case typed their details with realistic mistakes. Helpers who are not on the case (2,970) are reported separately and never counted as linked.

| Method | People on a case linked | Wrong links, most in one of 3 runs | Who else can open the case |
|---|---|---|---|
| Name + birth date, exact | 86.1% | 3 | anyone who knows the name and birthday |
| Name + birth date, fuzzy | 97.2% | 3 | anyone who knows the name and birthday |
| Card number only | 91.8% | 0 | anyone with a skimmed card number |
| Card + birth date | 91.1% | 0 | someone with the card and the birthday |
| Card + birth date, else a one-time code to the phone on the case | **98.0%** | 0 by design | someone with the card and the birthday |

- Exact matching drops 12,792 people, including 4,420 who typed one of two surnames and 3,778 who typed a nickname.
- 8% of saved card numbers belong to a card since replaced; the code step brings back about 4 in 5 of them.
- The recommended method can't link a stranger's case in this simulation, because card numbers are unique and codes only reach the phone on the case. Shared or mistyped cards and wrong phones are what would cause it in real data, and shadow testing measures them. The name-based wrong links come from real same-name, same-birthday collisions (19 to 22 such pairs per caseload).
- The largest remaining gap is a phone on the case that no longer works (1.7% of people on a case). Fixing it needs the agency to confirm phones.

## What's in it

| Path | What it is |
|---|---|
| `bridge/policy_az.py` | Arizona date rules (renewal, check-in form, verification, appeal), each with its source |
| `bridge/next_step.py` | Case status in, one next step and its due date out |
| `bridge/copy.py` | Household-facing words, English and Spanish |
| `bridge/match.py` | Six ways to link a person to a case, plus an impostor check |
| `sim/` | Synthetic statewide caseload and the match study |
| `spec/openapi.yaml` | The read-only API the agency would expose |
| `mock_api/server.py` | Mock of that API (standard library only) |
| `docs/integration_spec.md` | Who builds what, fields, consent, edge cases, open questions |
| `tests/` | 37 dated scenarios (holidays, weekends, overdue papers, lapsed periods), matcher and API tests |

## Run it

```bash
pip install -r requirements.txt
python -m pytest -q                       # scenarios, matcher, mock API
scripts/fetch_data.sh                     # public name and ZIP tables
python sim/run_match_study.py              # three seeds by default
python mock_api/server.py                 # then see the docstring for curl calls
python scripts/build_demo.py && python scripts/demo_chrome.py docs/index.html --repo case-status-bridge
```

## Data

Households, case records and card numbers are synthetic. Public sources: Census 2000 surnames (via fivethirtyeight/data), SSA first names by year (via hadley/data-baby-names), nickname pairs (carltonnorthern/nicknames), ZIP codes (scpike/us-state-county-zip), Arizona DES policy manual pages for the date rules. Every assumed rate is in `data/assumptions.yml`.
