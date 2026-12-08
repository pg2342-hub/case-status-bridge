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


def match(body):
    if not body.get("consent_id"):
        return 400, {"error": "consent_id required"}
    for key, c in CASES.items():
        if body.get("ebt_card_number") == c["card"]:
            if body.get("dob") == c["dob"]:
                tok = secrets.token_urlsafe(12)
                LINKS[tok] = key
                return 200, {"outcome": "linked", "link_token": tok}
            sess = secrets.token_urlsafe(8)
            CODES[sess] = key
            return 200, {"outcome": "code_sent", "code_session": sess}
    hits = [k for k, c in CASES.items() if c["dob"] == body.get("dob")
            and norm(body.get("last_name", "")) in norm(c["name"]).split()]
    if len(hits) == 1:
        sess = secrets.token_urlsafe(8)
        CODES[sess] = hits[0]
        return 200, {"outcome": "code_sent", "code_session": sess}
    return 200, {"outcome": "ambiguous" if hits else "not_found"}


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
            key = CODES.get(parts[2])
            if key and body.get("code") == CASES[key]["phone_code"]:
                tok = secrets.token_urlsafe(12)
                LINKS[tok] = key
                return self._send(200, {"outcome": "linked", "link_token": tok})
            return self._send(200, {"outcome": "failed"})
        self._send(404, {"error": "not found"})

    def do_GET(self):
        parts = self.path.strip("/").split("/")
        if len(parts) == 4 and parts[:2] == ["v1", "cases"] and parts[3] == "status":
            key = LINKS.get(parts[2])
            if not key:
                return self._send(410, {"error": "link not active"})
            return self._send(200, {"case_ref": parts[2][:6], "program": "NA", **CASES[key]["case"],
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
