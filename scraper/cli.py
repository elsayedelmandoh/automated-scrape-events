"""Run the scraper and print what came back.

    python -m scraper.cli                 # this year, writes data/events.json
    python -m scraper.cli --year 2026 --out data/events.json
"""
import argparse
import datetime
import json
import os
import sqlite3
import sys
import time

from .fetch import fetch
from .models import FIELDS
from .sites import probe, visitqatar

VISIT_QATAR = "https://www.visitqatar.com/intl-en/events-calendar"


def completeness(events):
    counts = {}
    for f in FIELDS:
        if f in ("lat", "lon"):
            counts[f] = sum(1 for e in events if getattr(e, f) is not None)
        else:
            counts[f] = sum(1 for e in events if getattr(e, f))
    return counts


def dedupe(events):
    """The listing repeats each event, so keep one record per (title, start, end)."""
    seen, unique = set(), []
    for e in events:
        key = (e.title.strip().lower(), e.start_date, e.end_date, e.venue.strip().lower())
        if key in seen:
            continue
        seen.add(key)
        unique.append(e)
    return unique


def main(argv=None):
    ap = argparse.ArgumentParser(description="Scrape Qatar event listings into JSON.")
    ap.add_argument("--year", type=int, default=datetime.date.today().year,
                    help="year for dates the listing prints without one (it omits the current year)")
    ap.add_argument("--out", default="data/events.json")
    ap.add_argument("--report", default="data/site_report.json")
    ap.add_argument("--db", default="data/events.db",
                    help="SQLite file written with the plan's events table")
    args = ap.parse_args(argv)

    started = time.time()
    print(f"scraping {VISIT_QATAR}")
    status, final_url, body, elapsed, error = fetch(VISIT_QATAR)
    if error:
        print(f"  failed: {error}")
        return 1
    cards = visitqatar.parse(body, args.year)
    events = dedupe(cards)
    counts = completeness(events)
    print(f"  {status} {len(body):,} bytes in {elapsed:.2f}s")
    print(f"  {len(cards)} cards parsed, {len(events)} unique events after de-duplication")

    print("checking the other sites named in the plan")
    reports = [{"site": "Visit Qatar", "url": VISIT_QATAR, "requested": VISIT_QATAR,
                "final_url": final_url, "status": status, "bytes": len(body),
                "cards": len(cards), "events": len(events), "note": "parsed"}]
    print(f"  {'Visit Qatar':<18} {status} {len(body):>9,} bytes  {len(events):>2} events  parsed")
    for site, url in probe.SITES:
        if url == VISIT_QATAR:
            continue
        rep = probe.probe(site, url)
        reports.append({"site": rep.site, "url": rep.url, "requested": rep.requested,
                        "final_url": rep.final_url, "status": rep.status, "bytes": rep.bytes,
                        "cards": 0, "events": 0, "note": rep.note})
        print(f"  {site:<18} {rep.status} {rep.bytes:>9,} bytes  {0:>2} events  {rep.note}")

    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    payload = {
        "source": VISIT_QATAR,
        "scraped_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "year_used_for_undated": args.year,
        "cards_parsed": len(cards),
        "count": len(events),
        "completeness": counts,
        "events": [e.as_dict() for e in events],
    }
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=2)
    with open(args.report, "w", encoding="utf-8") as fh:
        json.dump({"scraped_at": payload["scraped_at"], "sites": reports}, fh, ensure_ascii=False, indent=2)

    os.makedirs(os.path.dirname(args.db) or ".", exist_ok=True)
    if os.path.exists(args.db):
        os.remove(args.db)
    con = sqlite3.connect(args.db)
    con.execute(
        "CREATE TABLE events ("
        " id INTEGER PRIMARY KEY,"
        " name TEXT, date TEXT, location TEXT, description TEXT,"
        " end_date TEXT, category TEXT, url TEXT, lat REAL, lon REAL)"
    )
    con.executemany(
        "INSERT INTO events (name, date, location, description, end_date, category, url, lat, lon)"
        " VALUES (?,?,?,?,?,?,?,?,?)",
        [(e.title, e.start_date, e.venue, e.description, e.end_date, e.category, e.url, e.lat, e.lon)
         for e in events],
    )
    con.commit()
    rows = con.execute("SELECT count(*) FROM events").fetchone()[0]
    con.close()

    print()
    print(f"events written to {args.out}: {len(events)}")
    print(f"rows written to {args.db}: {rows}")
    print("field completeness over those events:")
    for f in FIELDS:
        print(f"  {f:<12} {counts[f]:>3}/{len(events)}")
    print(f"total {time.time() - started:.2f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
