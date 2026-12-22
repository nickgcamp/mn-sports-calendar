#!/usr/bin/env python3
"""Build iCal (.ics) feeds for Minnesota teams from ESPN's public schedule JSON.

Outputs (in docs/):
  minnesota.ics    - all teams combined
  <team>.ics       - one feed per team
"""
import json
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

TEAMS = [
    # key, sport path, espn abbrev, emoji, short name, game length (hours)
    {"key": "vikings", "path": "football/nfl", "abbr": "min", "emoji": "🏈", "name": "Vikings", "hours": 3},
    {"key": "timberwolves", "path": "basketball/nba", "abbr": "min", "emoji": "🏀", "name": "Timberwolves", "hours": 3},
    {"key": "wild", "path": "hockey/nhl", "abbr": "min", "emoji": "🏒", "name": "Wild", "hours": 3},
]
SEASON_TYPES = [1, 2, 3]  # preseason, regular season, postseason
BASE = "https://site.api.espn.com/apis/site/v2/sports/{path}/teams/{abbr}/schedule?seasontype={st}"
OUT = Path(__file__).resolve().parent.parent / "docs"


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "mn-sports-calendar/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def esc(text):
    return (str(text).replace("\\", "\\\\").replace(";", "\\;")
            .replace(",", "\\,").replace("\n", "\\n"))


def fold(line):
    """Fold lines at 75 octets per RFC 5545 without splitting UTF-8 characters."""
    out, cur = [], b""
    for ch in line:
        b = ch.encode("utf-8")
        limit = 75 if not out else 74
        if len(cur) + len(b) > limit:
            out.append(cur.decode("utf-8"))
            cur = b""
        cur += b
    out.append(cur.decode("utf-8"))
    return "\r\n ".join(out)


def ical_dt(dt):
    return dt.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def team_short(t):
    return t.get("shortDisplayName") or t.get("name") or t.get("displayName") or t.get("abbreviation", "")


def build_event(team, ev):
    comp = ev["competitions"][0]
    comps = {c["homeAway"]: c for c in comp["competitors"]}
    home, away = comps["home"], comps["away"]
    start = datetime.fromisoformat(ev["date"].replace("Z", "+00:00"))
    end = start + timedelta(hours=team["hours"])
    time_tbd = comp.get("timeValid") is False

    home_n, away_n = team_short(home["team"]), team_short(away["team"])
    neutral = comp.get("neutralSite")
    sep = "vs" if neutral else "@"
    summary = f"{team['emoji']} {away_n} {sep} {home_n}"

    status = (comp.get("status") or ev.get("status") or {}).get("type", {})
    details = []
    if status.get("completed"):
        def score(c):
            s = c.get("score")
            return s.get("displayValue") if isinstance(s, dict) else s
        us = home if home["team"]["abbreviation"].lower() == team["abbr"] else away
        result = "W" if us.get("winner") else ("L" if us.get("winner") is False else "")
        summary += f" ({away_n} {score(away)}, {home_n} {score(home)}{' ' + result if result else ''})"
        details.append(f"Final: {away['team'].get('displayName')} {score(away)}, {home['team'].get('displayName')} {score(home)}")
    elif status.get("name") in ("STATUS_POSTPONED", "STATUS_CANCELED"):
        summary += f" ({status.get('description', 'Postponed')})"

    details.append(f"{away['team'].get('displayName')} {sep} {home['team'].get('displayName')}")
    for c in (away, home):
        recs = c.get("record") or c.get("records") or []
        if recs:
            details.append(f"{team_short(c['team'])} record: {recs[0].get('displayValue', recs[0].get('summary', ''))}")
    tv = []
    for b in comp.get("broadcasts", []):
        name = (b.get("media") or {}).get("shortName") or ", ".join(b.get("names", []))
        if name and name not in tv:
            tv.append(name)
    if tv:
        details.append("📺 " + ", ".join(tv))
    if time_tbd:
        details.append("⏰ Start time TBD")
    if ev.get("seasonType", {}).get("name"):
        details.append(ev["seasonType"]["name"])
    links = [l.get("href") for l in ev.get("links", []) if l.get("href")]
    if links:
        details.append(links[0])

    venue = comp.get("venue") or {}
    addr = venue.get("address") or {}
    loc = ", ".join(x for x in [venue.get("fullName"), addr.get("city"), addr.get("state")] if x)

    lines = [
        "BEGIN:VEVENT",
        f"UID:espn-{team['key']}-{ev['id']}@mn-sports-calendar",
        f"DTSTAMP:{ical_dt(datetime.now(timezone.utc))}",
    ]
    if time_tbd:
        # ESPN parks TBD games at midnight Eastern; show them as all-day on that date
        day = start.astimezone(ZoneInfo("America/New_York")).date()
        lines += [f"DTSTART;VALUE=DATE:{day:%Y%m%d}",
                  f"DTEND;VALUE=DATE:{day + timedelta(days=1):%Y%m%d}"]
        summary += " (time TBD)"
    else:
        lines += [f"DTSTART:{ical_dt(start)}", f"DTEND:{ical_dt(end)}"]
    lines += [
        f"SUMMARY:{esc(summary)}",
    ]
    if loc:
        lines.append(f"LOCATION:{esc(loc)}")
    lines.append(f"DESCRIPTION:{esc(chr(10).join(details))}")
    if links:
        lines.append(f"URL:{links[0]}")
    lines += ["TRANSP:TRANSPARENT", "END:VEVENT"]
    return start, lines


def calendar(name, events):
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//mn-sports-calendar//EN",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        f"X-WR-CALNAME:{esc(name)}",
        "X-WR-TIMEZONE:America/Chicago",
        "REFRESH-INTERVAL;VALUE=DURATION:PT6H",
        "X-PUBLISHED-TTL:PT6H",
    ]
    for _, ev in sorted(events, key=lambda e: e[0]):
        lines += ev
    lines.append("END:VCALENDAR")
    return "\r\n".join(fold(l) for l in lines) + "\r\n"


def main():
    OUT.mkdir(exist_ok=True)
    combined, failures = [], 0
    for team in TEAMS:
        seen, evs = set(), []
        for st in SEASON_TYPES:
            url = BASE.format(path=team["path"], abbr=team["abbr"], st=st)
            try:
                data = fetch(url)
            except Exception as e:  # keep going if one season type is missing
                print(f"warn: {url}: {e}", file=sys.stderr)
                continue
            for ev in data.get("events", []):
                if ev["id"] in seen:
                    continue
                seen.add(ev["id"])
                try:
                    evs.append(build_event(team, ev))
                except Exception as e:
                    print(f"warn: event {ev.get('id')}: {e}", file=sys.stderr)
        print(f"{team['name']}: {len(evs)} games")
        if not evs:
            failures += 1
            continue  # don't overwrite a good file with an empty one
        (OUT / f"{team['key']}.ics").write_text(calendar(f"{team['emoji']} {team['name']}", evs), encoding="utf-8")
        combined += evs
    if combined:
        (OUT / "minnesota.ics").write_text(calendar("Minnesota Sports", combined), encoding="utf-8")
    if failures == len(TEAMS):
        sys.exit("no games fetched for any team")


if __name__ == "__main__":
    main()
