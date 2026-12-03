"""Scrape DraftKings Network betting splits and find 'sharp' sides.

A sharp side = under 50% of tickets (bets) but over 50% of the money (handle).

The parser works on the page's visible text in order rather than on CSS class
names, so cosmetic redesigns of the page are less likely to break it.
"""
from __future__ import annotations

import re
import time
from dataclasses import dataclass, field, asdict

import requests
from bs4 import BeautifulSoup

BASE = "https://dknetwork.draftkings.com/draftkings-sportsbook-betting-splits/"

# DraftKings event group ids (tb_eg) and which date window to pull.
LEAGUES = {
    "NFL":   {"eg": 88808, "window": "n7days"},
    "NCAAF": {"eg": 87637, "window": "n7days"},
    "NBA":   {"eg": 42648, "window": "today"},
    "NCAAB": {"eg": 92483, "window": "today"},
}

HEADERS = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"),
    "Accept-Language": "en-US,en;q=0.9",
}

MARKETS = {"moneyline": "Moneyline", "spread": "Spread", "total": "Total",
           "run line": "Spread", "puck line": "Spread"}
HEADER_TOKENS = {"selection", "odds", "handle", "% handle", "handle %", "bets",
                 "% bets", "bets %", "money", "% money", "tickets", "% tickets"}

PCT_RE = re.compile(r"^(\d{1,3})\s?%$")
ODDS_RE = re.compile(r"^(?:[+-]\d{3,5}|EVEN|EV)$", re.I)
TIME_RE = re.compile(r"\b(Mon|Tue|Wed|Thu|Fri|Sat|Sun)\b.*\d{1,2}:\d{2}\s?[AP]M", re.I)
MATCHUP_RE = re.compile(r"^(.{2,45}?)\s+(?:@|vs\.?|at)\s+(.{2,45})$")


@dataclass
class Side:
    label: str
    odds: str
    handle: int
    bets: int


@dataclass
class Market:
    name: str
    sides: list[Side] = field(default_factory=list)


@dataclass
class Game:
    league: str
    matchup: str
    start: str
    markets: list[Market] = field(default_factory=list)


def _norm(s: str) -> str:
    return (s.replace("−", "-").replace("–", "-").replace(" ", " ")
             .strip())


def page_lines(html: str) -> list[str]:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "noscript", "svg"]):
        tag.decompose()
    text = soup.get_text("\n")
    return [l for l in (_norm(x) for x in text.split("\n")) if l]


def _is_time(line: str) -> bool:
    return bool(TIME_RE.search(line)) and len(line) < 60


def _market_of(line: str) -> str | None:
    return MARKETS.get(line.lower())


def _parse_market(lines: list[str], i: int, name: str) -> tuple[Market | None, int]:
    """Parse a market block starting right after its title line. Returns (market, next index)."""
    order: list[str] = []
    while i < len(lines) and lines[i].lower() in HEADER_TOKENS:
        tok = lines[i].lower()
        if "handle" in tok or "money" in tok:
            order.append("handle")
        elif "bets" in tok or "tickets" in tok:
            order.append("bets")
        i += 1
    if order != ["bets", "handle"]:
        order = ["handle", "bets"]  # page default: Handle column before Bets

    market = Market(name)
    while len(market.sides) < 2 and i < len(lines):
        pre: list[str] = []
        pcts: list[int] = []
        while i < len(lines) and len(pcts) < 2:
            line = lines[i]
            m = PCT_RE.match(line)
            if m:
                pcts.append(int(m.group(1)))
            elif pcts:  # text between the two percentages: not a splits row
                return None, i
            elif _market_of(line) or _is_time(line) or len(pre) > 4:
                return None, i
            else:
                pre.append(line)
            i += 1
        if len(pcts) < 2 or not pre:
            return None, i
        odds = pre.pop() if len(pre) > 1 and ODDS_RE.match(pre[-1]) else ""
        label = " ".join(pre)
        vals = dict(zip(order, pcts))
        market.sides.append(Side(label, odds, vals["handle"], vals["bets"]))

    if len(market.sides) != 2:
        return None, i
    # sanity: each column should total about 100
    h = sum(s.handle for s in market.sides)
    b = sum(s.bets for s in market.sides)
    if not (97 <= h <= 103 and 97 <= b <= 103):
        return None, i
    return market, i


def parse_page(html: str, league: str) -> list[Game]:
    lines = page_lines(html)
    games: list[Game] = []
    cur: Game | None = None
    i = 0
    while i < len(lines):
        line = lines[i]
        m = MATCHUP_RE.match(line)
        if m and "%" not in line:
            nxt = next((lines[j] for j in range(i + 1, min(i + 4, len(lines)))
                        if _is_time(lines[j])), None)
            if nxt:
                cur = Game(league, f"{m.group(1)} @ {m.group(2)}", nxt)
                games.append(cur)
                i += 1
                continue
        mk = _market_of(line)
        if mk and cur is not None and not any(x.name == mk for x in cur.markets):
            market, i = _parse_market(lines, i + 1, mk)
            if market:
                cur.markets.append(market)
            continue
        i += 1
    return [g for g in games if g.markets]


def fetch_league(league: str, session: requests.Session, max_pages: int = 25,
                 debug_dir: str | None = None) -> list[Game]:
    cfg = LEAGUES[league]
    seen: dict[str, Game] = {}
    for page in range(1, max_pages + 1):
        params = {"tb_eg": cfg["eg"], "tb_edate": cfg["window"], "tb_page": page}
        r = session.get(BASE, params=params, headers=HEADERS, timeout=30)
        r.raise_for_status()
        games = parse_page(r.text, league)
        if page == 1 and not games and debug_dir:
            import os
            os.makedirs(debug_dir, exist_ok=True)
            with open(f"{debug_dir}/{league}.html", "w", encoding="utf-8") as f:
                f.write(r.text)
            with open(f"{debug_dir}/{league}.txt", "w", encoding="utf-8") as f:
                f.write("\n".join(page_lines(r.text)))
        new = 0
        for g in games:
            key = f"{g.matchup}|{g.start}"
            if key not in seen:
                seen[key] = g
                new += 1
        if new == 0 or f"tb_page={page + 1}" not in r.text:
            break
        time.sleep(1.5)
    return list(seen.values())


def tier(gap: int) -> str:
    return "Strong" if gap >= 20 else "Solid" if gap >= 10 else "Lean"


def find_signals(games: list[Game]) -> list[dict]:
    out = []
    for g in games:
        for mk in g.markets:
            for s in mk.sides:
                if s.bets < 50 and s.handle > 50:
                    gap = s.handle - s.bets
                    out.append({"league": g.league, "matchup": g.matchup, "start": g.start,
                                "market": mk.name, "side": s.label, "odds": s.odds,
                                "bets": s.bets, "handle": s.handle, "gap": gap,
                                "tier": tier(gap)})
    out.sort(key=lambda x: -x["gap"])
    return out


def games_to_dicts(games: list[Game]) -> list[dict]:
    return [asdict(g) for g in games]
