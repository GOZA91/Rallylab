#!/usr/bin/env python3
"""Fetch permitted daily TT Elite & Czech Liga Pro fixtures using TT Lossbeater API.

Requires RALLYLAB_MATCHES_API_KEY GitHub Actions secret and a provider agreement
allowing fixture display in a public dashboard. Never publish the API key.
"""
import json
import os
import pathlib
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

BASE = "https://api.tt-lossbeater.com/v1/matches"
DEST = pathlib.Path(__file__).resolve().parents[1] / "updates" / "today.json"
LEAGUES = {"elite": "TT Elite Series", "czech": "Czech Liga Pro"}
ALLOWED_STATUS = {"scheduled", "live", "finished", "result_pending", "postponed", "cancelled", "walkover", "interrupted", "retired"}

def provider_matches(key, league, day):
    results = []
    for page in range(1, 11):
        params = urllib.parse.urlencode({"day": day, "league": league, "page": page, "per_page": 500})
        req = urllib.request.Request(BASE + "?" + params,
            headers={"x-api-key": key, "Accept": "application/json", "User-Agent": "RallyLab-Match-Calendar/1.0"})
        with urllib.request.urlopen(req, timeout=45) as resp:
            body = resp.read(10_000_001)
        if len(body) > 10_000_000:
            raise ValueError("Fixtures response exceeded 10MB")
        data = json.loads(body).get("data", {})
        rows = data.get("matches")
        if not isinstance(rows, list):
            raise ValueError("Unexpected provider response: missing matches array")
        results.extend(rows)
        if len(rows) < 500:
            break
    else:
        raise ValueError("Daily fixtures pagination limit reached")
    return results

def normalize(row, league):
    if not isinstance(row, dict) or row.get("duplicate_of"):
        return None
    name1 = str(row.get("home_name") or "").strip()
    name2 = str(row.get("away_name") or "").strip()
    start = str(row.get("kickoff") or "")
    status = str(row.get("status") or "scheduled").lower()
    ident = str(row.get("id") or "")
    if not name1 or not name2 or not ident or status not in ALLOWED_STATUS or not start:
        return None
    try:
        when = datetime.fromisoformat(start.replace("Z", "+00:00"))
        if when.tzinfo is None:
            raise ValueError("timestamp not timezone-aware")
    except ValueError:
        return None
    return {"id": ident, "league": LEAGUES[league], "a": name1, "b": name2,
            "start": when.astimezone(timezone.utc).isoformat().replace("+00:00", "Z"),
            "status": status, "setsA": row.get("sets_home"), "setsB": row.get("sets_away")}

def main():
    key = os.getenv("RALLYLAB_MATCHES_API_KEY", "").strip()
    if not key:
        print("Daily schedule API not connected; leaving placeholder or existing feed unchanged.")
        return
    # TT Lossbeater's trading days run 06:00–06:00 UTC.
    day = (datetime.now(timezone.utc) - timedelta(hours=6)).date()
    fixtures = {}
    for league in LEAGUES:
        for dt in (day, day + timedelta(days=1)):
            for row in provider_matches(key, league, dt.isoformat()):
                fixture = normalize(row, league)
                if fixture:
                    fixtures[fixture["id"]] = fixture
    out = {"format": "rallylab-fixtures-v1", "source": "TT Lossbeater",
           "generatedAt": datetime.now(timezone.utc).isoformat(),
           "configured": True,
           "fixtures": sorted(fixtures.values(), key=lambda x: (x["start"], x["league"], x["a"]))}
    DEST.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Saved {len(out['fixtures'])} TT Elite and Czech Liga Pro fixtures")

if __name__ == "__main__":
    main()
