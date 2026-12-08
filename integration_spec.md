# Integration requirements: case status in a benefits app

Draft for a first state engagement. It covers what the app builds, what the agency exposes, and what has to be decided in discovery. Rules are taken from Arizona Nutrition Assistance (SNAP) policy: renewal, mid approval contact (the check-in form), verification requests, notices of adverse action. TANF uses different dates and comes second.

## 1. Who builds what

| Piece | App | Agency |
|---|---|---|
| Consent screen and unlink button | Builds and stores the consent record | Accepts a consent ID on every match call |
| Identity match | Sends what the person typed plus the card number it already holds | Runs the match against open cases; sends the one-time code to the phone on the case |
| Case status | Calls a read-only endpoint, at most once a day per case, plus on app open | Exposes approval dates, renewal and check-in form dates, open document requests, interview status, closure reason |
| Next step and dates | Computes the one next step and its due date from the status and published policy | Confirms the date rules match what its eligibility system actually does |
| Reminders | Push and in-app at notice day, five days before due, and due day (designed, not built in the prototype) | None |
| Taking the action | Links out to the agency's own portal, phone line or office | Unchanged |
| Words on screen | English and Spanish, short sentences, reviewed by the agency once per template | Signs off on templates |

The app never writes to the eligibility system in this phase. Document upload, renewal forms and interviews stay in the agency's channels.

## 2. Matching a person to a case

Tested on a synthetic caseload at Arizona's scale (380,000 households, names drawn from Census and SSA data, typing errors at stated rates). See `results/match_study.json` and `data/assumptions.yml`.

1. **Card number plus a birth date on the case** links at once. The app already holds the card number for balance checks. Every new link is reported to the phone on the case, and the household can unlink, because an ex-partner or relative may have both.
2. **Anything weaker** (replaced card, mistyped birth date, name match only) can only narrow to one case. The agency then sends a one-time code to the phone on that case, never to a number the app supplies. Three tries, then the phone line.
3. **No match, or two possible cases**: the same answer as when a code went out ("if we found one case, we sent a code to the phone on it"), so a lookup never reveals whether someone is on SNAP.
4. Name and birth date alone never link, because anyone who knows them could open the case. In the study, name-based methods made up to 3 wrong links per run from real same-name, same-birthday collisions.

Requirements for the agency: a match endpoint that accepts card number, name and birth date; one response shape and timing for every non-linked outcome; a code service tied to the phone on record; a field for when that phone was last confirmed; and the authorized representative on the case, for helpers.

## 3. Fields the status endpoint returns

Approval start, end and length; renewal notice date, received date, interview status and appointment; check-in form first and second notice dates and returned date; open verification requests with item codes and request date; notice of adverse action date with old and new amount; work-rule status (subject, countable months used, exemption); closure date and reason; record as-of time.

Not returned: income, household members' details, case notes, SSNs, the state case number. The app gets an opaque reference per link.

## 4. Edge cases that need a decision in discovery

- **Helpers who are not on the case** (adult children, neighbors, about 3 in 100 app users in the study). They can't be matched by identity and are not counted as linked. Option: use the authorized representative already on the case record.
- **Phone on the case no longer works.** That's the largest remaining gap in the test (1.7 in 100 people on a case). Option: let the person confirm a new phone at the next interview, and send a status flag when the phone is stale.
- **Two surnames on the record, one typed.** Common in the state; handled by matching any surname token, never by guessing between two cases.
- **Stale status.** If the record is more than 48 hours old, the screen says when it was last updated.
- **Closures.** Keep serving status for at least 30 days after the closure takes effect, because that's the window to restart without a new application.
- **Status lags the calendar.** If the period has ended and no closure is on record, the app says the renewal may have lapsed and gives the 30-day reopen date, never a date that has passed.
- **Unlink and retention.** Unlinking stops all calls on that token within one day. The app keeps no status history beyond 90 days.

## 5. Open questions for the agency

1. Which system of record holds the dates above, and can it serve them in a batch file as a first step if an API takes longer?
2. Are check-in form and renewal notice dates generated on a fixed schedule (12th, 1st workday, 23rd) in every office, or do exceptions exist?
3. Who signs off on household-facing wording, and how long does review take?
4. What security review applies (data sharing agreement, SOC 2 report, penetration test), and who owns it on the agency side?
5. What counts as success for the agency: on-time renewals, fewer calls, fewer closures for a missing check-in form?
6. Is the 30 days to reinstate after a check-in closure counted from the date the auto-close runs (the 23rd) or from the date the closure takes effect (the 1st of the next month)? The policy page uses both; the prototype uses the effective date so it never tells a household to reapply early.
7. Does DES accept a hearing request by phone, or only the written form? The household wording depends on it.
8. Which number does DES call from for interviews, so the app can tell people what to expect?
