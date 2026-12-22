# Minnesota Sports Calendar

Free, self-hosted calendar feeds for **Vikings 🏈, Timberwolves 🏀 and Wild 🏒** games.

- Schedules come from ESPN's public schedule JSON (no API key).
- A GitHub Action rebuilds the `.ics` files every 6 hours and commits any changes.
- Your phone subscribes straight to the raw file URL on GitHub (no hosting setup).

Each event has: a title like `🏈 Panthers @ Vikings` (final score and W/L added after the game; "time TBD" games show as all-day),
the venue as the location, a 3-hour block, and notes with TV channel, records and an ESPN link.

## Feeds
| Feed | Path |
|---|---|
| All three teams | `docs/minnesota.ics` |
| Vikings | `docs/vikings.ics` |
| Timberwolves | `docs/timberwolves.ics` |
| Wild | `docs/wild.ics` |

Subscribe URL: `https://raw.githubusercontent.com/nickgcamp/mn-sports-calendar/main/docs/minnesota.ics`

Per-team feeds use the same URL with `vikings.ics`, `timberwolves.ics` or `wild.ics` at the end.

## iPhone
Settings → Apps → Calendar → Calendar Accounts → Add Account → Other → **Add Subscribed Calendar** → paste the URL → Next → Save.
(On older iOS: Settings → Calendar → Accounts.) Set "Fetch New Data" to hourly or "Automatically" for faster updates.

## Add a team
Add an entry to `TEAMS` in `scripts/build_feed.py` (ESPN sport path + team abbreviation), push, done.

## Run locally
```
python3 scripts/build_feed.py
```
