"""Build a statewide synthetic caseload and the app users who try to link to it.

Names come from public data: Census 2000 surnames (with Hispanic share) via
fivethirtyeight/data, SSA first names by birth year via hadley/data-baby-names,
nicknames via carltonnorthern/nicknames, Arizona ZIP codes via
scpike/us-state-county-zip. Every rate is in data/assumptions.yml.
"""
from __future__ import annotations

import csv
import random
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date, timedelta
from pathlib import Path

import yaml

RAW = Path(__file__).resolve().parent.parent / "data" / "raw"
TODAY = date(2026, 12, 8)


def load_assumptions(path=None):
    p = path or Path(__file__).resolve().parent.parent / "data" / "assumptions.yml"
    return yaml.safe_load(open(p))


def _pct(x):
    try:
        return float(x) / 100
    except ValueError:
        return 0.0


def load_surnames():
    names, w_hisp, w_other = [], [], []
    with open(RAW / "surnames.csv") as f:
        for r in csv.DictReader(f):
            n, c, h = r["name"], int(r["count"]), _pct(r["pcthispanic"])
            if n == "ALL OTHER NAMES":
                continue
            names.append(n)
            w_hisp.append(c * h)
            w_other.append(c * (1 - h))
    return names, w_hisp, w_other


def load_first_names():
    by = defaultdict(lambda: ([], []))
    with open(RAW / "baby-names.csv") as f:
        for r in csv.DictReader(f):
            k = (int(r["year"]), "F" if r["sex"] == "girl" else "M")
            by[k][0].append(r["name"].upper())
            by[k][1].append(float(r["percent"]))
    return by


def load_nicknames():
    nick = defaultdict(set)   # formal -> nicknames
    with open(RAW / "names.csv") as f:
        for r in csv.DictReader(f):
            if r["relationship"] == "has_nickname":
                nick[r["name1"].upper()].add(r["name2"].upper())
    return nick


def load_az_zips():
    with open(RAW / "geo-data.csv") as f:
        return [r["zipcode"] for r in csv.DictReader(f) if r["state_abbr"] == "AZ" and r["zipcode"].isdigit()]


@dataclass
class Person:
    first: str
    last: str          # as on the case record (may be two surnames)
    dob: date
    hispanic: bool


@dataclass
class Case:
    case_id: str
    adults: list
    zip: str
    card: str
    old_card: str | None = None
    phone_ok: bool = True


@dataclass
class AppUser:
    case_id: str | None      # the case they truly belong to (None never happens; helpers belong to a case too)
    role: str                # head, other_adult, helper
    first: str
    last: str
    dob: date
    zip: str
    card: str
    noise: list = field(default_factory=list)


class Draw:
    def __init__(self, seed):
        self.r = random.Random(seed)
        self.surnames, self.w_h, self.w_o = load_surnames()
        self.first = load_first_names()
        self.nick = load_nicknames()
        self.zips = load_az_zips()
        self._sur_cache = {}

    def surname(self, hispanic, k=1):
        key = hispanic
        if key not in self._sur_cache:
            import itertools
            w = self.w_h if hispanic else self.w_o
            self._sur_cache[key] = list(itertools.accumulate(w))
        return self.r.choices(self.surnames, cum_weights=self._sur_cache[key], k=k)

    def first_name(self, year, sex):
        year = min(max(year, 1880), 2008)
        names, w = self.first[(year, sex)]
        return self.r.choices(names, weights=w, k=1)[0]

    def dob(self, lo, hi):
        y = TODAY.year - self.r.randint(lo, hi)
        start = date(y, 1, 1)
        return start + timedelta(days=self.r.randrange(365))


def build(a: dict):
    d = Draw(a["seed"])
    r = d.r
    A = a["adults"]
    bands = A["age_bands"]
    cases = []
    used_cards = set()

    def new_card():
        while True:
            c = "".join(str(r.randrange(10)) for _ in range(16))
            if c not in used_cards:
                used_cards.add(c)
                return c

    def make_adult(hisp, surname, age_lo, age_hi):
        dob = d.dob(age_lo, age_hi)
        sex = r.choice("FM")
        first = d.first_name(dob.year, sex)
        last = surname
        if hisp and r.random() < A["compound_surname_on_record"]:
            last = surname + " " + d.surname(True)[0]
        return Person(first, last, dob, hisp)

    for i in range(a["households"]):
        hisp = r.random() < A["hispanic_share"]
        lo, hi, _ = r.choices(bands, weights=[b[2] for b in bands])[0]
        sur = d.surname(hisp)[0]
        adults = [make_adult(hisp, sur, lo, hi)]
        if r.random() < A["second_adult_share"]:
            s2 = sur if r.random() < A["second_adult_same_surname"] else d.surname(hisp)[0]
            age = TODAY.year - adults[0].dob.year
            adults.append(make_adult(hisp, s2, max(18, age - 8), min(90, age + 8)))
        c = Case(f"{1000000000 + i}", adults, r.choice(d.zips), new_card())
        if r.random() < a["card"]["saved_card_now_replaced"]:
            c.old_card, c.card = c.card, new_card()
        c.phone_ok = r.random() < a["step_up"]["phone_on_case_still_works"]
        cases.append(c)

    users = [make_user(d, a, c) for c in cases if r.random() < a["app_share"]]
    return cases, users, d


def _typo(r, s):
    if len(s) < 3:
        return s
    i = r.randrange(1, len(s))
    op = r.choice("sdt")
    if op == "s":
        return s[:i] + r.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ") + s[i + 1:]
    if op == "d":
        return s[:i] + s[i + 1:]
    return s[:i - 1] + s[i] + s[i - 1] + s[i + 1:]


def make_user(d: Draw, a: dict, c: Case) -> AppUser:
    r, U, T = d.r, a["app_user"], a["typing"]
    roll = r.random()
    noise = []
    if roll < U["is_helper_not_on_case"]:
        role = "helper"
        hisp = c.adults[0].hispanic
        p = Person(d.first_name(c.adults[0].dob.year + 25, r.choice("FM")), c.adults[0].last.split()[0],
                   d.dob(18, 50), hisp)
    elif roll < U["is_helper_not_on_case"] + U["is_other_adult"] and len(c.adults) > 1:
        role, p = "other_adult", c.adults[1]
    else:
        role, p = "head", c.adults[0]

    first, last, dob = p.first, p.last, p.dob
    if role != "helper":
        if " " in last and r.random() < T["drops_second_surname"]:
            last = last.split()[0]
            noise.append("dropped_second_surname")
        if r.random() < T["surname_changed_not_on_case"]:
            last = d.surname(p.hispanic)[0]
            noise.append("surname_changed")
        if d.nick.get(first) and r.random() < T["nickname"]:
            first = r.choice(sorted(d.nick[first]))
            noise.append("nickname")
        if r.random() < T["one_letter_typo"]:
            if r.random() < 0.5:
                first = _typo(r, first)
            else:
                last = _typo(r, last)
            noise.append("typo")
        if dob.day <= 12 and dob.day != dob.month and r.random() < T["dob_day_month_swapped"]:
            dob = date(dob.year, dob.day, dob.month)
            noise.append("dob_swapped")
        elif r.random() < T["dob_year_off_by_one"]:
            try:
                dob = dob.replace(year=dob.year + r.choice((-1, 1)))
                noise.append("dob_year")
            except ValueError:
                pass
    z = c.zip
    if r.random() < T["moved_zip_not_on_case"]:
        z = r.choice(d.zips)
        noise.append("moved")
    card = c.old_card or c.card
    if c.old_card:
        noise.append("card_replaced")
    # People type names in mixed case with spaces; normalization is the matcher's job.
    return AppUser(c.case_id, role, first.title(), last.title(), dob, z, card, noise)
