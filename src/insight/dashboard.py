# src/insight/dashboard.py
import streamlit as st
import pandas as pd
from pathlib import Path

ANALYTICS = Path("data/processed/analytics")

st.title("NBA DataLake — Dashboard")

# Load aggregated dataset (Parquet)
team_season = pd.read_parquet(ANALYTICS / "team_season_performance.parquet")
team_month = pd.read_parquet(ANALYTICS / "team_monthly_trend.parquet")

team = st.selectbox("Team ID", sorted(team_season["team_id"].unique()))
season = st.selectbox("Season", sorted(team_season["season_id"].unique()))

# show KPIs
row = team_season[(team_season["team_id"]==team) & (team_season["season_id"]==season)]
st.metric("Points / game", f"{row['pts_pg'].values[0]:.2f}" if not row.empty else "N/A")

# time-series
ts = team_month[team_month["team_id"]==team]
st.line_chart(ts.set_index("month")[["pts_avg","trend_nba"]])
