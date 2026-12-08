"""Ways to link an app user to their state case, from loosest to the recommended chain.

Every strategy returns ("link", case_id), ("ambiguous", None), ("none", None)
or, for the chain, ("step_up", case_id) when a one-time code is needed.
"""
from __future__ import annotations

import re
import unicodedata
from collections import defaultdict
from datetime import date

from rapidfuzz.distance import JaroWinkler


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Z ]", "", s.upper()).strip()


def squash(s: str) -> str:
    return norm(s).replace(" ", "")


def swapped(d: date):
    if d.day <= 12 and d.day != d.month:
        return date(d.year, d.day, d.month)
    return None


class Index:
    """What the state side would expose for matching: adults on open cases, and current card numbers."""

    def __init__(self, cases, nicknames):
        self.nick = nicknames
        self.by_dob = defaultdict(list)       # dob -> [(case_id, first, last_tokens, last_squashed)]
        self.exact = defaultdict(set)         # (FIRST, LAST, dob) -> case_ids, record spelling
        self.card = {}
        self.case = {}
        for c in cases:
            self.case[c.case_id] = c
            self.card[c.card] = c.case_id
            for p in c.adults:
                toks = norm(p.last).split()
                self.by_dob[p.dob].append((c.case_id, norm(p.first), toks, "".join(toks)))
                self.exact[(p.first, p.last, p.dob)].add(c.case_id)

    # -- helpers --
    def first_ok(self, typed: str, record: str) -> bool:
        return typed == record or typed in self.nick.get(record, ())

    @staticmethod
    def last_ok(typed: str, toks, squashed) -> bool:
        t = typed.replace(" ", "")
        return t == squashed or typed in toks or t in toks

    @staticmethod
    def _one(ids):
        ids = set(ids)
        if not ids:
            return ("none", None)
        if len(ids) > 1:
            return ("ambiguous", None)
        return ("link", ids.pop())

    # -- strategies --
    def name_dob_exact(self, u):
        return self._one(self.exact.get((u.first.upper(), u.last.upper(), u.dob), ()))

    def name_dob_normalized(self, u, zip_required=False):
        f, l = norm(u.first), norm(u.last)
        ids = {cid for cid, rf, toks, sq in self.by_dob.get(u.dob, ())
               if self.first_ok(f, rf) and self.last_ok(l, toks, sq)}
        if zip_required:
            ids = {i for i in ids if self.case[i].zip == u.zip}
        return self._one(ids)

    def name_dob_fuzzy(self, u, cutoff=0.88):
        f, l = norm(u.first), squash(u.last)
        ids = set()
        for d in (u.dob, swapped(u.dob)):
            if d is None:
                continue
            for cid, rf, toks, sq in self.by_dob.get(d, ()):
                fn = self.first_ok(f, rf) or JaroWinkler.similarity(f, rf) >= cutoff
                ln = l in toks or max(JaroWinkler.similarity(l, x) for x in [sq, *toks]) >= cutoff
                if fn and ln:
                    ids.add(cid)
        return self._one(ids)

    def card_only(self, u):
        cid = self.card.get(u.card)
        return ("link", cid) if cid else ("none", None)

    def card_dob(self, u):
        cid = self.card.get(u.card)
        if cid and any(p.dob == u.dob for p in self.case[cid].adults):
            return ("link", cid)
        return ("none", None)

    def chain(self, u):
        """Recommended. Card plus a birth date on the case links at once. Anything weaker only
        narrows to one case, and then a one-time code goes to the phone on that case's record."""
        res = self.card_dob(u)
        if res[0] == "link":
            return res
        cid = self.card.get(u.card)
        if cid:                                   # their card, birth date typed wrong
            return ("step_up", cid)
        res = self.name_dob_fuzzy(u)
        if res[0] == "link":
            return ("step_up", res[1])
        return res

    # What an impostor needs to open someone's case under each strategy.
    ATTACKS = {
        "knows_name_and_birthday": "Knows the person's name and birth date (a relative, an ex-partner, a data broker)",
        "has_skimmed_card_number": "Has the card number from a skimmer, but not the birth date",
        "has_card_and_birthday": "Has the card number and the birth date, but not the phone",
    }

    def opens_case(self, strategy: str, attack: str) -> bool:
        """True if that impostor gets linked without any check the real person controls."""
        knows_name = attack in ("knows_name_and_birthday", "has_card_and_birthday")
        knows_dob = attack in ("knows_name_and_birthday", "has_card_and_birthday")
        has_card = attack in ("has_skimmed_card_number", "has_card_and_birthday")
        if strategy.startswith("name_dob"):
            return knows_name and knows_dob
        if strategy == "card_only":
            return has_card
        if strategy in ("card_dob", "chain"):
            return has_card and knows_dob
        raise KeyError(strategy)
