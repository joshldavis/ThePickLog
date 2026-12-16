"""Locate check for H-SHORT1: could each v0.3 pick have been shorted on its entry day?

H-SHORT1's pass bar requires "a stated locate-feasibility rate", and nothing recorded one.
This logs, once per pick, what Alpaca's asset endpoint reports for the ticker on the pick's
trading date: tradable, shortable, easy_to_borrow. It runs in the paper-trader workflow's arm run
(13:40 UTC: 9:40am ET in summer, 8:40am ET in winter, later if GitHub's scheduler drifts),
so the reading is taken around the entry open.

Scope, stated plainly: these are Alpaca's own flags for its own inventory, read once a day.
They are not a street-wide locate, they carry no borrow fee, and a name Alpaca marks
shortable can still be unavailable at another broker (or the reverse). The log is
forward-only from the day this file is merged; no past pick can be checked after the fact.

Read-only: GET /v2/assets/{symbol} on the PAPER endpoint. It places no order.

    python locate_capture.py            # logs today's v0.3 picks not yet checked
    python locate_capture.py selftest
"""
import csv
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = "https://paper-api.alpaca.markets/v2"   # PAPER ONLY, read-only call
LOG = os.path.join(HERE, "locate_log.csv")
FIELDS = ["checked_at_utc", "trading_date", "pick_id", "ticker", "tradable",
          "shortable", "easy_to_borrow", "status", "note"]
ET = ZoneInfo("America/New_York")


def _asset(sym):
    k, s = os.environ.get("ALPACA_KEY_ID"), os.environ.get("ALPACA_SECRET_KEY")
    if not k or not s:
        return None, "no keys"
    req = urllib.request.Request(BASE + "/assets/" + urllib.parse.quote(sym, safe=""))
    req.add_header("APCA-API-KEY-ID", k)
    req.add_header("APCA-API-SECRET-KEY", s)
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.loads(r.read().decode()), None
    except urllib.error.HTTPError as e:
        return None, f"HTTP {e.code}"
    except Exception as e:  # noqa: BLE001 — logged, never crashes the workflow
        return None, type(e).__name__


def rows_for(picks, done, today, fetch=_asset):
    out = []
    for p in picks:
        if not (p.get("model_version") or "").startswith("v0.3"):
            continue
        if p.get("trading_date") != today or p.get("pick_id") in done:
            continue
        a, err = fetch(p["ticker"])
        now = datetime.now(timezone.utc).isoformat(timespec="seconds")
        if a is None:
            out.append({"checked_at_utc": now, "trading_date": today, "pick_id": p["pick_id"],
                        "ticker": p["ticker"], "tradable": "", "shortable": "",
                        "easy_to_borrow": "", "status": "", "note": err or ""})
        else:
            out.append({"checked_at_utc": now, "trading_date": today, "pick_id": p["pick_id"],
                        "ticker": p["ticker"], "tradable": str(bool(a.get("tradable"))),
                        "shortable": str(bool(a.get("shortable"))),
                        "easy_to_borrow": str(bool(a.get("easy_to_borrow"))),
                        "status": a.get("status", ""), "note": ""})
    return out


def main():
    if not os.environ.get("ALPACA_KEY_ID"):
        print("ALPACA keys not set — locate capture skipped.")
        return
    picks = list(csv.DictReader(open(os.path.join(HERE, "picks.csv"))))
    log = list(csv.DictReader(open(LOG))) if os.path.exists(LOG) else []
    # A failed check (blank shortable) is retried on a later run the same day.
    done = {r["pick_id"] for r in log if r.get("shortable") in ("True", "False")}
    today = datetime.now(ET).date().isoformat()
    new = rows_for(picks, done, today)
    if not new:
        print("locate capture: nothing new for", today)
        return
    exists = os.path.exists(LOG) and os.path.getsize(LOG) > 0
    with open(LOG, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if not exists:
            w.writeheader()
        w.writerows(new)
    print(f"locate capture: {len(new)} rows for {today}")


def selftest():
    picks = [{"pick_id": "a", "ticker": "AAA", "trading_date": "2027-01-04", "model_version": "v0.3-yf"},
             {"pick_id": "b", "ticker": "BBB", "trading_date": "2027-01-04", "model_version": "v0.2-yf"},
             {"pick_id": "c", "ticker": "CCC", "trading_date": "2027-01-03", "model_version": "v0.3-yf"},
             {"pick_id": "d", "ticker": "DDD", "trading_date": "2027-01-04", "model_version": "v0.3-yf"}]
    fake = {"AAA": ({"tradable": True, "shortable": True, "easy_to_borrow": False, "status": "active"}, None),
            "DDD": (None, "HTTP 404")}
    r = rows_for(picks, set(), "2027-01-04", fetch=lambda s: fake[s])
    assert [x["pick_id"] for x in r] == ["a", "d"]
    assert r[0]["shortable"] == "True" and r[0]["easy_to_borrow"] == "False"
    assert r[1]["shortable"] == "" and r[1]["note"] == "HTTP 404"
    assert rows_for(picks, {"a", "d"}, "2027-01-04", fetch=lambda s: fake[s]) == []
    print("locate_capture selftest: all checks passed")


if __name__ == "__main__":
    selftest() if sys.argv[1:] == ["selftest"] else main()
