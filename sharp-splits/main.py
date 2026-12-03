"""Run the scrape, write the dashboard + history, and optionally email the report."""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

import requests

from splits import LEAGUES, fetch_league, find_signals, games_to_dicts
from report import render_email, render_page

TZ = ZoneInfo("America/Chicago")


def main() -> int:
    now = datetime.now(TZ)
    updated = now.strftime("%a %b %-d, %-I:%M %p CT")
    session = requests.Session()

    games, counts, failed = [], {}, []
    for league in LEAGUES:
        try:
            g = fetch_league(league, session, debug_dir="debug")
        except Exception as e:  # keep going if one league fails
            print(f"[{league}] failed: {e}", file=sys.stderr)
            failed.append(league)
            g = []
        print(f"[{league}] {len(g)} games")
        counts[league] = len(g)
        games.extend(g)

    signals = find_signals(games)
    game_dicts = games_to_dicts(games)
    print(f"{len(signals)} sharp sides")

    os.makedirs("docs", exist_ok=True)
    with open("docs/index.html", "w", encoding="utf-8") as f:
        f.write(render_page(signals, game_dicts, counts, updated))

    os.makedirs("data/history", exist_ok=True)
    snap = {"updated": now.isoformat(), "counts": counts, "signals": signals, "games": game_dicts}
    with open("data/latest.json", "w") as f:
        json.dump(snap, f, indent=1)
    with open(f"data/history/{now:%Y-%m-%d_%H%M}.json", "w") as f:
        json.dump(snap, f)

    if os.environ.get("SEND_EMAIL", "").lower() == "true":
        send_email(signals, counts, updated)

    # fail the run (so GitHub emails you) only if every league came back empty
    return 1 if not games else 0


def send_email(signals, counts, updated):
    key = os.environ.get("RESEND_API_KEY")
    to = os.environ.get("EMAIL_TO")
    if not key or not to:
        print("Email skipped: RESEND_API_KEY or EMAIL_TO not set")
        return
    page_url = os.environ.get("PAGE_URL", "")
    r = requests.post(
        "https://api.resend.com/emails",
        headers={"Authorization": f"Bearer {key}"},
        json={"from": os.environ.get("EMAIL_FROM", "Sharp Splits <onboarding@resend.dev>"),
              "to": [a.strip() for a in to.split(",")],
              "subject": f"Sharp Splits: {len(signals)} sides ({updated})",
              "html": render_email(signals, counts, updated, page_url)},
        timeout=30)
    print("Email:", r.status_code, r.text[:200])


if __name__ == "__main__":
    sys.exit(main())
