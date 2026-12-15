#!/usr/bin/env python3
"""Merge complete TT Elite and Czech Liga Pro matches from permitted CSV/JSON feeds."""
import csv
import io
import json
import os
import pathlib
import sys
from datetime import datetime, timezone
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "updates" / "latest.json"
INBOX = ROOT / "inbox"
MAX_BYTES = 30_000_000

def valid_sets(sets):
    if not isinstance(sets, list) or len(sets) not in (3, 4, 5):
        return False
    wins = [0, 0]
    for idx, pair in enumerate(sets):
        if not isinstance(pair, list) or len(pair) != 2:
            return False
        a, b = pair
        if type(a) is not int or type(b) is not int:
            return False
        if min(a, b) < 0 or a == b or max(a, b) < 11 or abs(a - b) < 2:
            return False
        wins[0 if a > b else 1] += 1
        if max(wins) == 3 and idx < len(sets) - 1:
            return False
    return max(wins) == 3

def normalize(x, idx):
    if not isinstance(x, dict):
        raise ValueError(f"Record {idx}: expected object")
    date = str(x.get("date") or "").strip()
    p1 = str(x.get("p1", "")).strip()
    p2 = str(x.get("p2", "")).strip()
    if not p1 or not p2 or p1.casefold() == p2.casefold():
        raise ValueError(f"Record {idx}: invalid players")
    if date:
        try:
            if datetime.strptime(date, "%Y-%m-%d").strftime("%Y-%m-%d") != date:
                raise ValueError()
        except ValueError:
            raise ValueError(f"Record {idx}: invalid optional date") from None
    sets = x.get("sets")
    if not valid_sets(sets):
        raise ValueError(f"Record {idx}: invalid/incomplete best-of-five score")
    league = str(x.get("league") or "TT Elite Series").strip()
    if league not in ("TT Elite Series", "Czech Liga Pro"):
        raise ValueError(f"Record {idx}: unsupported league {league!r}")
    result = {
        "league": league, "date": date, "p1": p1, "p2": p2, "sets": sets,
        "time": str(x.get("time") or ""),
        "timeZone": str(x.get("timeZone") or ""),
        "source": str(x.get("source") or ""),
        "sourceUrl": str(x.get("sourceUrl") or "")
    }
    if x.get("matchId"):
        result["matchId"] = str(x["matchId"])
    return result

def read_csv(text):
    rdr = csv.DictReader(io.StringIO(text))
    required = {"player1", "player2"}
    required |= {f"s{i}_{p}" for i in (1, 2, 3) for p in ("p1", "p2")}
    if not rdr.fieldnames or not required.issubset(set(rdr.fieldnames)):
        raise ValueError("CSV must use the included weekly_csv_template.csv columns")
    out = []
    for idx, row in enumerate(rdr, 2):
        if not any((v or "").strip() for v in row.values()):
            continue
        sets = []
        for n in range(1, 6):
            a = (row.get(f"s{n}_p1") or "").strip()
            b = (row.get(f"s{n}_p2") or "").strip()
            if not a and not b:
                continue
            if not (a.isdecimal() and b.isdecimal()):
                raise ValueError(f"CSV row {idx}: invalid set {n}")
            sets.append([int(a), int(b)])
        out.append(normalize({
            "league": row.get("league") or "TT Elite Series",
            "date": row.get("date"), "p1": row.get("player1"),
            "p2": row.get("player2"), "sets": sets,
            "time": row.get("time_ct") or "",
            "timeZone": row.get("time_zone") or "",
            "source": row.get("source") or "Weekly import",
            "sourceUrl": row.get("source_url") or ""
        }, idx))
    return out

def parse(data):
    if len(data) > MAX_BYTES:
        raise ValueError("Feed too large")
    content = data.decode("utf-8-sig").strip()
    if not content:
        return []
    if content[0] in "{[":
        obj = json.loads(content)
        records = obj if isinstance(obj, list) else obj.get("records")
        if not isinstance(records, list):
            raise ValueError("JSON must include records array")
        return [normalize(x, idx) for idx, x in enumerate(records, 1)]
    return read_csv(content)

def dedup_key(record):
    names = sorted([record["p1"].strip().casefold(), record["p2"].strip().casefold()])
    backwards = record["p1"].strip().casefold() != names[0]
    oriented_sets = [s[::-1] if backwards else s for s in record["sets"]]
    return (record["league"], record["date"], record.get("time", ""), record.get("timeZone", ""),
            *names, json.dumps(oriented_sets, separators=(",", ":")))

def fetch_feed(url, secret_name="RALLYLAB_FEED_API_KEY"):
    if urlsplit(url).scheme != "https":
        raise ValueError("Feed URL must use HTTPS")
    headers = {"Accept": "application/json,text/csv", "User-Agent": "RallyLab-Weekly/1.0"}
    if os.environ.get(secret_name) or os.environ.get("RALLYLAB_FEED_API_KEY"):
        headers["x-api-key"] = os.environ.get(secret_name) or os.environ["RALLYLAB_FEED_API_KEY"]
    with urlopen(Request(url, headers=headers), timeout=45) as resp:
        data = resp.read(MAX_BYTES + 1)
    return parse(data)

def main():
    existing = [normalize(x, i) for i, x in enumerate(
        json.loads(OUTPUT.read_text(encoding="utf-8")).get("records", []), 1
    )]
    sources = []
    feed_url = os.environ.get("RALLYLAB_FEED_URL", "").strip()
    if feed_url:
        sources.append(("authorized TT Elite / combined feed", fetch_feed(feed_url)))
    czech_feed_url = os.environ.get("RALLYLAB_CZECH_FEED_URL", "").strip()
    if czech_feed_url:
        sources.append(("authorized Czech feed", fetch_feed(czech_feed_url, "RALLYLAB_CZECH_FEED_API_KEY")))
    for p in sorted(INBOX.glob("*")):
        if p.suffix.lower() in (".csv", ".json"):
            sources.append((p.name, parse(p.read_bytes())))
    if not sources:
        print("No feed configured and no files in inbox; history unchanged.")
        return
    seen = {dedup_key(x) for x in existing}
    added = skipped = 0
    for name, matches in sources:
        print(f"{name}: checked {len(matches)} validated matches")
        for row in matches:
            key = dedup_key(row)
            if key in seen:
                skipped += 1
            else:
                seen.add(key)
                existing.append(row)
                added += 1
    if not added:
        print(f"No new matches (skipped duplicates: {skipped}).")
        return
    existing.sort(key=lambda x: (x["date"], x["time"], x["p1"], x["p2"]))
    payload = {
        "format": "rallylab-results-v1",
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "lastRunAdded": added,
        "totalRecords": len(existing),
        "records": existing
    }
    OUTPUT.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Imported {added} matches; skipped {skipped} duplicates; total {len(existing)}")

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"Update failed; existing data preserved: {exc}", file=sys.stderr)
        sys.exit(1)
