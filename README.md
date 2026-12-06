# Minnesota Sports Calendar

Free, self-hosted calendar feeds for **Vikings 🏈, Timberwolves 🏀 and Wild 🏒** games.

- Schedules come from ESPN's public schedule JSON (no API key).
- A GitHub Action rebuilds the `.ics` files every 6 hours and commits any changes.
- GitHub Pages serves `docs/` so your phone can subscribe.

Each event has: a title like `🏈 Panthers @ Vikings` (final score added after the game),
the venue as the location, a 3-hour block, and notes with TV channel, records and an ESPN link.

## Feeds
| Feed | Path |
|---|---|
| All three teams | `docs/minnesota.ics` |
| Vikings | `docs/vikings.ics` |
| Timberwolves | `docs/timberwolves.ics` |
| Wild | `docs/wild.ics` |

Subscribe URL: `https://nickgcamp.github.io/mn-sports-calendar/minnesota.ics`

## iPhone
Settings → Apps → Calendar → Calendar Accounts → Add Account → Other → **Add Subscribed Calendar** → paste the URL → Next → Save.
(On older iOS: Settings → Calendar → Accounts.) Set "Fetch New Data" to hourly or "Automatically" for faster updates.

## Add a team
Add an entry to `TEAMS` in `scripts/build_feed.py` (ESPN sport path + team abbreviation), push, done.

## Run locally
```
python3 scripts/build_feed.py
```
