# NFL Stats Pipeline

Real-time NFL data ingestion and visualization dashboard.

## How it works

1. Data Fetcher (`fetch_data.py`) - Pulls live NFL scores and game data from ESPN API
2. SQLite Database - Stores games, scores, and status information
3. Streamlit Dashboard (`app.py`) - Visualizes live scores, analytics, and trends
4. Live Updates - Refresh button to pull latest data

## Features

- Real-time NFL game scores from ESPN API
- Live dashboard showing all current games
- Game status tracking (Scheduled, In Progress, Final)
- Analytics on highest-scoring games
- One-click data refresh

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
