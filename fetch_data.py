import requests
import sqlite3
from datetime import datetime

def init_db():
    conn = sqlite3.connect('nfl_stats.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS games
                 (id TEXT PRIMARY KEY, date TEXT, home_team TEXT, away_team TEXT, 
                  home_score INTEGER, away_score INTEGER, status TEXT, updated_at TEXT)''')
    conn.commit()
    conn.close()

def fetch_nfl_data():
    try:
        url = "https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard"
        response = requests.get(url, timeout=5)
        data = response.json()
        
        conn = sqlite3.connect('nfl_stats.db')
        c = conn.cursor()
        
        for event in data.get('events', []):
            game_id = event['id']
            date = event['date']
            home_team = event['competitions'][0]['competitors'][0]['team']['displayName']
            away_team = event['competitions'][0]['competitors'][1]['team']['displayName']
            home_score = event['competitions'][0]['competitors'][0].get('score', 0)
            away_score = event['competitions'][0]['competitors'][1].get('score', 0)
            status = event['status']['type'].get('description', 'Scheduled')
            
            c.execute('''INSERT OR REPLACE INTO games VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                      (game_id, date, home_team, away_team, home_score, away_score, status, datetime.now()))
        
        conn.commit()
        conn.close()
        print(f"Updated {len(data.get('events', []))} games")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    init_db()
    fetch_nfl_data()
