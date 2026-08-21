import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="NFL Stats Pipeline", layout="wide")

st.title("🏈 Live NFL Stats Pipeline")
st.markdown("Real-time NFL scores, standings, and analytics")

# Load data from database
def load_games():
    conn = sqlite3.connect('nfl_stats.db')
    df = pd.read_sql_query("SELECT * FROM games ORDER BY date DESC", conn)
    conn.close()
    return df

df = load_games()

# Metrics
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Total Games", len(df))
with col2:
    finished = len(df[df['status'] == 'Final'])
    st.metric("Games Finished", finished)
with col3:
    st.metric("Last Updated", datetime.now().strftime("%I:%M %p"))

# Live Scores
st.subheader("📊 Live Scores")
if len(df) > 0:
    display_df = df[['date', 'home_team', 'home_score', 'away_team', 'away_score', 'status']].copy()
    display_df.columns = ['Date', 'Home', 'H Score', 'Away', 'A Score', 'Status']
    st.dataframe(display_df, use_container_width=True)
else:
    st.info("No games found")

# Top Scoring Teams
st.subheader("🔥 Highest Scoring Games")
df['total_points'] = df['home_score'] + df['away_score']
top_games = df.nlargest(5, 'total_points')[['date', 'home_team', 'home_score', 'away_team', 'away_score', 'total_points']]
if len(top_games) > 0:
    st.dataframe(top_games, use_container_width=True)

# Refresh button
if st.button("🔄 Refresh Data"):
    import fetch_data
    fetch_data.init_db()
    fetch_data.fetch_nfl_data()
    st.success("Data updated!")
    st.rerun()
