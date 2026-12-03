import argparse
import sqlite3
from datetime import datetime

import requests

DB_PATH = 'nfl_stats.db'
SCOREBOARD_URL = "https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard"
REGULAR_SEASON = 2
REGULAR_SEASON_WEEKS = 18


def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS games
                 (id TEXT PRIMARY KEY, date TEXT, home_team TEXT, away_team TEXT,
                  home_score INTEGER, away_score INTEGER, status TEXT, updated_at TEXT)''')
    conn.commit()
    conn.close()


def _get_events(params=None):
    response = requests.get(SCOREBOARD_URL, params=params, timeout=10)
    response.raise_for_status()
    return response.json().get('events', [])


def _save_events(events):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    now = datetime.now().isoformat(sep=' ')

    for event in events:
        comps = event['competitions'][0]['competitors']
        home = next(c for c in comps if c.get('homeAway') == 'home')
        away = next(c for c in comps if c.get('homeAway') == 'away')
        status = event['status']['type'].get('description', 'Scheduled')

        c.execute('''INSERT OR REPLACE INTO games VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                  (event['id'], event['date'],
                   home['team']['displayName'], away['team']['displayName'],
                   int(home.get('score') or 0), int(away.get('score') or 0),
                   status, now))

    conn.commit()
    conn.close()


def fetch_nfl_data():
    """Fetch the current week's games."""
    try:
        events = _get_events()
        _save_events(events)
        print(f"Updated {len(events)} games")
    except Exception as e:
        print(f"Error: {e}")


def backfill_season(year):
    """Fetch every regular-season week for the given season year."""
    total = 0
    for week in range(1, REGULAR_SEASON_WEEKS + 1):
        try:
            events = _get_events({'dates': year, 'seasontype': REGULAR_SEASON, 'week': week})
            _save_events(events)
            total += len(events)
            print(f"Week {week}: {len(events)} games")
        except Exception as e:
            print(f"Week {week}: error: {e}")
    print(f"Backfilled {total} games for the {year} regular season")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Load NFL games into nfl_stats.db")
    parser.add_argument('--backfill', type=int, metavar='YEAR',
                        help="load every regular-season week of YEAR instead of just the current week")
    args = parser.parse_args()

    init_db()
    if args.backfill:
        backfill_season(args.backfill)
    else:
        fetch_nfl_data()
