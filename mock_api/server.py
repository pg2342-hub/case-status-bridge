"""Mock state case-status API (stdlib only). Serves the synthetic households in scripts/demo_cases.py.

Run:  python mock_api/server.py   then
      curl -s localhost:8787/v1/match -d '{"first_name":"Dwayne","last_name":"Carter","dob":"1969-11-02",
           "ebt_card_number":"6000000000000002","consent_id":"c1"}'
      curl -s localhost:8787/v1/cases/<link_token>/status
"""
from __future__ import annotations

import json
import secrets
import sys
from datetime import date
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from scripts.demo_cases import PERSONAS  # noqa: E402
from bridge.match import norm  # noqa: E402

CASES = {}
for key, name, dob, card, today, case in PERSONAS:
    CASES[key] = {"name": name, "dob": dob, "card": card, "case": case, "phone_code": "246810"}
LINKS, CODES = {}, {}


MAX_TRIES = 3
SAME = {"outcome": "check_phone",
        "message": "If we found one case that matches, we sent a code to the phone on that case."}


def _code_session(key):
    sess = secrets.token_urlsafe(8)
    CODES[sess] = {"key": key, "tries": 0}
    return sess


def match(body):
    """Linked at once on card + a birth date on the case. Every other outcome (code sent, not found,
    two possible cases) gets the same answer, so a lookup never reveals whether someone is on SNAP."""
    if not body.get("consent_id"):
        return 400, {"error": "consent_id required"}
    for key, c in CASES.items():
        if body.get("ebt_card_number") == c["card"]:
            if body.get("dob") == c["dob"]:
                tok = secrets.token_urlsafe(12)
                LINKS[tok] = key
                return 200, {"outcome": "linked", "link_token": tok}
            return 200, {**SAME, "code_session": _code_session(key)}
    hits = [k for k, c in CASES.items() if c["dob"] == body.get("dob")
            and norm(body.get("last_name", "")) in norm(c["name"]).split()]
    # A session id comes back either way; it only works if a code really went out.
    return 200, {**SAME, "code_session": _code_session(hits[0] if len(hits) == 1 else None)}


def verify(sess, code):
    s = CODES.get(sess)
    if not s or s["tries"] >= MAX_TRIES:
        return {"outcome": "failed", "next": "call the phone line"}
    s["tries"] += 1
    if s["key"] and code == CASES[s["key"]]["phone_code"]:
        tok = secrets.token_urlsafe(12)
        LINKS[tok] = s["key"]
        CODES.pop(sess)
        return {"outcome": "linked", "link_token": tok}
    return {"outcome": "failed", "tries_left": MAX_TRIES - s["tries"]}


class H(BaseHTTPRequestHandler):
    def _send(self, code, obj):
        b = json.dumps(obj, indent=1).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(b)

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        parts = self.path.strip("/").split("/")
        if parts == ["v1", "match"]:
            return self._send(*match(body))
        if len(parts) == 4 and parts[:2] == ["v1", "match"] and parts[3] == "verify":
            return self._send(200, verify(parts[2], body.get("code")))
        self._send(404, {"error": "not found"})

    def do_GET(self):
        parts = self.path.strip("/").split("/")
        if len(parts) == 4 and parts[:2] == ["v1", "cases"] and parts[3] == "status":
            key = LINKS.get(parts[2])
            if not key:
                return self._send(410, {"error": "link not active"})
            ref = "c-" + __import__("hashlib").sha256(("app:" + key).encode()).hexdigest()[:10]
            return self._send(200, {"case_ref": ref, "program": "NA", **CASES[key]["case"],
                                    "as_of": date.today().isoformat() + "T06:00:00Z"})
        self._send(404, {"error": "not found"})

    def do_DELETE(self):
        parts = self.path.strip("/").split("/")
        if len(parts) == 3 and parts[:2] == ["v1", "links"]:
            LINKS.pop(parts[2], None)
            self.send_response(204)
            self.end_headers()
            return
        self._send(404, {"error": "not found"})

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8787), H).serve_forever()
