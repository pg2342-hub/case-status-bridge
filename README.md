# case-status-bridge

**Demo page:** https://pranavgudise.dev/case-status-bridge/

A prototype of a benefits app that reads a household's SNAP case status from the state and turns it into one next step with a date, in English and Spanish. The rules come from Arizona Nutrition Assistance policy (renewal, mid-year form, document requests, notices of a benefit cut, work rules). The state side is a mock read-only API.

It also answers the question every integration like this hits first: how do you link an app user to the right case without opening anyone else's?

## What it found

On a synthetic caseload at Arizona's scale (380,000 households, between the state's 455,000 families in July 2025 and 235,000 in April 2026; names drawn from Census and SSA tables, 94,924 app users typing with realistic mistakes):

| Method | Linked to own case | Wrong links (3 runs) | Opened by someone who knows the name and birth date |
|---|---|---|---|
| Name + birth date, exact | 83.4% | 0 to 3 per run | yes |
| Name + birth date, fuzzy | 94.2% | 0 to 3 per run | yes |
| Card number only | 91.8% | 0 | no, but a skimmed card number opens it |
| Card + birth date, else a one-time code to the phone on the case | **97.2%** | **0** | no |

- Exact matching drops everyone who typed a nickname or one of two surnames (4,420 people in one run).
- 8% of saved card numbers belong to a card that was since replaced; the code step brings them back.
- The largest remaining gap is a phone on the case that no longer works (2.3% of app users). That's a question for the agency, not a matching problem.

## What's in it

| Path | What it is |
|---|---|
| `bridge/policy_az.py` | Arizona date rules (renewal, mid-year form, verification, appeal), each with its source |
| `bridge/next_step.py` | Case status in, one next step and its due date out |
| `bridge/copy.py` | Household-facing words, English and Spanish |
| `bridge/match.py` | Six ways to link a person to a case, plus an impostor check |
| `sim/` | Synthetic statewide caseload and the match study |
| `spec/openapi.yaml` | The read-only API the agency would expose |
| `mock_api/server.py` | Mock of that API (standard library only) |
| `docs/integration_spec.md` | Who builds what, fields, consent, edge cases, open questions |
| `tests/` | 29 dated scenarios (holidays and weekends included), matcher and API tests |

## Run it

```bash
pip install -r requirements.txt
python -m pytest -q                       # scenarios, matcher, mock API
scripts/fetch_data.sh                     # public name and ZIP tables
python sim/run_match_study.py 20261208 7 99
python mock_api/server.py                 # then see the docstring for curl calls
python scripts/build_demo.py && python scripts/demo_chrome.py docs/index.html --repo case-status-bridge
```

## Data

Households, case records and card numbers are synthetic. Public sources: Census 2000 surnames (via fivethirtyeight/data), SSA first names by year (via hadley/data-baby-names), nickname pairs (carltonnorthern/nicknames), ZIP codes (scpike/us-state-county-zip), Arizona DES policy manual pages for the date rules. Every assumed rate is in `data/assumptions.yml`.
