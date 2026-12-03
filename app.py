import streamlit as st
import sqlite3
import pandas as pd
import importlib
from datetime import datetime
from zoneinfo import ZoneInfo

import fetch_data

# Streamlit Cloud applies a push to the running app by re-running this script,
# but modules that are already imported stay as they were. Reload so a push that
# changes fetch_data.py takes effect without rebooting the app.
importlib.reload(fetch_data)

# ESPN sends kickoff times in UTC; show them in US Eastern, the NFL's standard.
EASTERN = ZoneInfo("America/New_York")


def format_kickoff(games):
    """Format each game's kickoff in Eastern time, or 'TBD' if ESPN has no time yet."""
    times = pd.to_datetime(games['date'], utc=True).dt.tz_convert(EASTERN)
    day = times.dt.strftime("%a %b %-d")
    clock = times.dt.strftime("%-I:%M %p ET").where(games['time_tbd'] == 0, "TBD")
    return day + ", " + clock

st.set_page_config(page_title="NFL Stats Pipeline", layout="wide")

st.title("🏈 Live NFL Stats Pipeline")
st.markdown("Real-time NFL scores, standings, and analytics")

# Load data from database
def load_games():
    conn = sqlite3.connect('nfl_stats.db')
    df = pd.read_sql_query("SELECT * FROM games ORDER BY date DESC", conn)
    conn.close()
    return df

def current_season_year():
    # The NFL season runs Sept–Feb, so Jan/Feb games belong to the previous year's season.
    now = datetime.now()
    return now.year if now.month >= 3 else now.year - 1

# The database isn't checked into git, so build it on first run (e.g. a fresh deploy).
# If init_db upgraded an older database, refetch so the new columns get filled in.
upgraded = fetch_data.init_db()
df = load_games()
if df.empty or upgraded:
    with st.spinner("Loading this season's games..."):
        fetch_data.backfill_season(current_season_year())
        fetch_data.fetch_nfl_data()
    df = load_games()

# Metrics
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Total Games", len(df))
with col2:
    finished = len(df[df['status'] == 'Final'])
    st.metric("Games Finished", finished)
with col3:
    st.metric("Last Updated", datetime.now(EASTERN).strftime("%-I:%M %p ET"))

# Live Scores
st.subheader("📊 Live Scores")
if len(df) > 0:
    display_df = df[['date', 'home_team', 'home_score', 'away_team', 'away_score', 'status']].copy()
    display_df['date'] = format_kickoff(df)
    display_df.columns = ['Date', 'Home', 'H Score', 'Away', 'A Score', 'Status']
    st.dataframe(display_df, width='stretch')
else:
    st.info("No games found")

# Top Scoring Teams
st.subheader("🔥 Highest Scoring Games")
df['total_points'] = df['home_score'] + df['away_score']
top_games = df.nlargest(5, 'total_points')[['date', 'home_team', 'home_score', 'away_team', 'away_score', 'total_points']].copy()
if len(top_games) > 0:
    top_games['date'] = format_kickoff(df.loc[top_games.index])
    st.dataframe(top_games, width='stretch')

# Refresh button
if st.button("🔄 Refresh Data"):
    fetch_data.fetch_nfl_data()
    st.success("Data updated!")
    st.rerun()
