import json
import threading
import urllib.request
from http.server import HTTPServer

from mock_api.server import H


def call(port, method, path, body=None):
    req = urllib.request.Request(f"http://127.0.0.1:{port}{path}", method=method,
                                 data=json.dumps(body).encode() if body else None)
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read() or b"{}") if r.status != 204 else {}
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def test_link_status_unlink():
    srv = HTTPServer(("127.0.0.1", 0), H)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    s, r = call(port, "POST", "/v1/match", {"first_name": "Dwayne", "last_name": "Carter", "dob": "1969-11-02",
                                            "ebt_card_number": "6000000000000002", "consent_id": "c1"})
    assert r["outcome"] == "linked"
    s, st = call(port, "GET", f"/v1/cases/{r['link_token']}/status")
    assert s == 200 and st["mac"]["first_notice"] == "2027-01-04"
    # wrong birth date with the right card: a code goes to the phone on the case, no link yet
    s, r2 = call(port, "POST", "/v1/match", {"first_name": "Dwayne", "last_name": "Carter", "dob": "1969-02-11",
                                             "ebt_card_number": "6000000000000002", "consent_id": "c1"})
    assert r2["outcome"] == "check_phone" and "link_token" not in r2
    s, r3 = call(port, "POST", f"/v1/match/{r2['code_session']}/verify", {"code": "246810"})
    assert r3["outcome"] == "linked"
    # someone not on SNAP gets the same answer as someone who is, and the code never works
    s, r5 = call(port, "POST", "/v1/match", {"first_name": "Nobody", "last_name": "Here", "dob": "1990-01-01",
                                             "consent_id": "c1"})
    assert r5["outcome"] == r2["outcome"] and r5["message"] == r2["message"]
    for _ in range(3):
        call(port, "POST", f"/v1/match/{r5['code_session']}/verify", {"code": "246810"})
    s, r6 = call(port, "POST", f"/v1/match/{r5['code_session']}/verify", {"code": "246810"})
    assert r6["outcome"] == "failed"
    # no consent, no match
    s, r4 = call(port, "POST", "/v1/match", {"first_name": "A", "last_name": "B", "dob": "1990-01-01"})
    assert s == 400
    s, _ = call(port, "DELETE", f"/v1/links/{r['link_token']}")
    s, _ = call(port, "GET", f"/v1/cases/{r['link_token']}/status")
    assert s == 410
    srv.shutdown()
