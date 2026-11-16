#!/usr/bin/env python3
"""Weekly GBIF refresh for the Reef Shark Tracker — Bali & Lombok.

Fetches the Bali-Lombok reef-shark occurrence search from GBIF, merges it
into sightings.json (deduplicated on GBIF's occurrence key), and updates the
meta block (last_checked, totals, per-species counts, date range).

Usage:
    python3 scripts/update_sightings.py [--out sightings.json]

Exit code 0, and prints "changed" or "unchanged":
  - changed   : new records were added (or records changed) — commit the file.
  - unchanged : the GBIF total is the same as sightings.json — commit nothing.

Data source (no API key needed):
https://api.gbif.org/v1/occurrence/search?taxonKey=2418054&taxonKey=2417981&taxonKey=2418064&decimalLongitude=114,117&decimalLatitude=-9.5,-8&hasCoordinate=true&limit=300

These are sighting records, not live tracking — reef sharks here are
mostly resident on one reef. Some records have no event date; those are
kept (date: null) and sorted last.
"""
import argparse
import json
import sys
import urllib.request
from datetime import date
from pathlib import Path

QUERY_URL = (
    "https://api.gbif.org/v1/occurrence/search"
    "?taxonKey=2418054&taxonKey=2417981&taxonKey=2418064"
    "&decimalLongitude=114,117&decimalLatitude=-9.5,-8"
    "&hasCoordinate=true&limit=300"
)
COMMON_NAMES = {
    "Triaenodon obesus": "Whitetip reef shark",
    "Carcharhinus melanopterus": "Blacktip reef shark",
    "Carcharhinus amblyrhynchos": "Grey reef shark",
}


def fetch_all(url):
    """Fetch every page of the GBIF search (limit=300 per page)."""
    records = []
    offset = 0
    while True:
        page_url = f"{url}&offset={offset}"
        with urllib.request.urlopen(page_url, timeout=60) as resp:
            page = json.load(resp)
        records.extend(page.get("results", []))
        if page.get("endOfRecords") or not page.get("results"):
            break
        offset += len(page["results"])
        if offset > 10000:  # safety stop; the box has ~170 records
            raise RuntimeError("GBIF pagination ran past 10,000 records")
    return records


def compact(raw):
    event_date = raw.get("eventDate")
    if event_date:
        event_date = str(event_date)[:10]
    elif raw.get("year"):
        # Keep only what GBIF actually gives us — never invent a month/day.
        # A year-only record stays "YYYY"; a year+month record stays "YYYY-MM".
        parts = [str(raw["year"])]
        if raw.get("month"):
            parts.append(str(raw["month"]).zfill(2))
            if raw.get("day"):
                parts.append(str(raw["day"]).zfill(2))
        event_date = "-".join(parts)
    species = raw.get("species") or raw.get("scientificName", "").split(" (")[0]
    return {
        "k": raw["key"],
        "sp": species,
        "cn": COMMON_NAMES.get(species, species),
        "lat": raw.get("decimalLatitude"),
        "lon": raw.get("decimalLongitude"),
        "date": event_date,
        "loc": raw.get("locality") or "",
        "src": raw.get("datasetName") or "GBIF occurrence record",
        "basis": raw.get("basisOfRecord") or "",
        "inst": raw.get("institutionCode") or "",
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="sightings.json")
    args = parser.parse_args()
    out_path = Path(args.out)

    raw = fetch_all(QUERY_URL)
    fetched = [compact(r) for r in raw if r.get("decimalLatitude") is not None]
    # Dedupe on GBIF occurrence key, keep the first copy of each.
    seen = {}
    for rec in fetched:
        seen.setdefault(rec["k"], rec)
    # Sort dated records newest-first, undated last.
    dated = sorted(
        [r for r in seen.values() if r["date"]], key=lambda r: r["date"], reverse=True
    )
    undated = [r for r in seen.values() if not r["date"]]
    records = dated + undated

    counts = {}
    for rec in records:
        counts[rec["cn"]] = counts.get(rec["cn"], 0) + 1
    dates = [r["date"] for r in records if r["date"]]
    data = {
        "meta": {
            "source": "GBIF occurrence search",
            "query_url": QUERY_URL,
            "last_checked": date.today().isoformat(),
            "total": len(records),
            "counts": counts,
            "date_range": {
                "earliest": min(dates) if dates else None,
                "latest": max(dates) if dates else None,
            },
            "note": "Sighting records, not live tracking.",
        },
        "records": records,
    }

    previous = None
    if out_path.exists():
        try:
            previous = json.loads(out_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            previous = None

    if previous == data:
        print(f"unchanged: {len(records)} records, last checked {data['meta']['last_checked']}")
        return 0

    out_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    new_keys = 0
    if previous:
        old_keys = {r["k"] for r in previous.get("records", [])}
        new_keys = len([r for r in records if r["k"] not in old_keys])
    print(
        f"changed: {len(records)} records ({new_keys} new), "
        f"last checked {data['meta']['last_checked']}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
