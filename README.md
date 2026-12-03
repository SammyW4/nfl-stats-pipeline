# NFL Stats Pipeline

Real-time NFL data ingestion and visualization dashboard.

## How it works

1. Data Fetcher (`fetch_data.py`) - Pulls NFL scores and schedules from the ESPN API, either the current week or a full regular season
2. SQLite Database - Stores games, scores, status, and whether a kickoff time has been announced
3. Streamlit Dashboard (`app.py`) - Visualizes live scores, analytics, and trends
4. Live Updates - Refresh button to pull latest data

## Setup

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Usage

```bash
python fetch_data.py                 # load the current week's games
python fetch_data.py --backfill 2026 # load every regular-season week of 2026
streamlit run app.py                 # start the dashboard
```

`nfl_stats.db` isn't committed. It is created locally, and the dashboard loads the current season automatically on its first run. If the database was created by an older version, the app adds any missing columns and reloads the season once.

## Features

- Real-time NFL game scores from ESPN API
- Full regular-season backfill (all 18 weeks, 272 games)
- Live dashboard showing all games in the database
- Game status tracking (Scheduled, In Progress, Final)
- Kickoff times shown in US Eastern; games without an announced time show as TBD
- Analytics on highest-scoring games
- One-click data refresh
- Builds its own database on first run, so a fresh deploy needs no setup

## Tech Stack

- Python (data fetching and processing)
- SQLite (persistent data storage)
- Pandas (data manipulation)
- Streamlit (web dashboard)
- ESPN API (live sports data)

## Live Demo

https://nfl-stats-pipeline-yso6zhdgmoty3hj4yxezqt.streamlit.app/

## Why This Project

Demonstrates data engineering fundamentals: real-time API ingestion, data pipeline architecture, persistent storage, and production deployment.
