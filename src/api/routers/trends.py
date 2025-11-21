from fastapi import APIRouter, Request, HTTPException, Query
from fastapi.templating import Jinja2Templates
from pathlib import Path
import pandas as pd
import numpy as np
from typing import List, Dict, Any
from datetime import datetime

router = APIRouter()

# Paths
THIS_FILE = Path(__file__).resolve()
API_DIR = THIS_FILE.parents[1]                  # .../src/api
TEMPLATES_DIR = API_DIR / "templates"           # .../src/api/templates
PROJECT_ROOT = THIS_FILE.parents[3]             # project root (where data/ is)
DATA_FILE = PROJECT_ROOT / "data" / "processed" / "nba_games_with_trends.csv"

templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

# Load dataframe lazily
_DF_CACHE: pd.DataFrame | None = None
def _load_df() -> pd.DataFrame:
    global _DF_CACHE
    if _DF_CACHE is None:
        if not DATA_FILE.exists():
            raise FileNotFoundError(f"Data file not found: {DATA_FILE}")
        _DF_CACHE = pd.read_csv(str(DATA_FILE), parse_dates=["game_date"], low_memory=False)
    return _DF_CACHE

# Prepare team view
def _team_game_view(df: pd.DataFrame, team_id: int) -> pd.DataFrame:
    df_team = df[(df["team_id_home"] == team_id) | (df["team_id_away"] == team_id)].copy()
    if df_team.empty:
        return df_team

    idx = df_team.index
    df_team["pts"] = df_team["pts_home"].where(df_team["team_id_home"] == team_id, df_team["pts_away"])
    df_team["reb"] = df_team["reb_home"].where(df_team["team_id_home"] == team_id, df_team["reb_away"])
    df_team["ast"] = df_team["ast_home"].where(df_team["team_id_home"] == team_id, df_team["ast_away"])
    df_team["win"] = df_team["wl_home"].where(df_team["team_id_home"] == team_id, df_team["wl_away"])
    df_team["win"] = df_team["win"].apply(lambda x: 1 if str(x).upper().startswith("W") or x == True else 0)
    df_team["period"] = df_team["game_date"].dt.to_period("M").dt.to_timestamp()
    return df_team

# Aggregate per period
def _aggregate_time_series(df_team: pd.DataFrame, term_col: str) -> pd.DataFrame:
    if df_team.empty:
        return df_team

    if term_col not in df_team.columns:
        raise KeyError(f"Term column '{term_col}' not found in data")

    df_team = df_team.replace([np.inf, -np.inf], np.nan)
    agg = df_team.groupby("period").agg(
        games = ("game_id", "nunique"),
        avg_pts = ("pts", "mean"),
        avg_reb = ("reb", "mean"),
        avg_ast = ("ast", "mean"),
        wins = ("win", "sum"),
        avg_trend = (term_col, "mean")
    ).reset_index()
    agg["win_rate"] = agg["wins"] / agg["games"]

    # Round floats and replace NaN by None
    for c in ["avg_pts", "avg_reb", "avg_ast", "avg_trend", "win_rate"]:
        if c in agg.columns:
            agg[c] = pd.to_numeric(agg[c], errors="coerce").round(2)
    agg = agg.where(pd.notnull(agg), None)

    # Convert period to string YYYY-MM
    agg["period"] = agg["period"].apply(lambda x: x.strftime("%Y-%m") if isinstance(x, (pd.Timestamp, datetime)) else str(x))
    return agg

# Build series
def build_team_trend_series(team_id: int, term: str) -> List[Dict[str, Any]]:
    df = _load_df()
    team_df = _team_game_view(df, team_id)
    if team_df.empty:
        raise HTTPException(status_code=404, detail="Team not found or no games for this team")
    if term not in df.columns:
        raise HTTPException(status_code=404, detail=f"Trends column '{term}' not found in dataset")
    agg = _aggregate_time_series(team_df, term)
    return agg.to_dict(orient="records")

# Routes
@router.get("/team/{team_id}")
def api_trend_team(team_id: int, term: str = Query("LeBron James")):
    return build_team_trend_series(team_id, term)

@router.get("/ui/{team_id}")
def show_trend_ui(request: Request, team_id: int, term: str = Query("LeBron James")):
    series = build_team_trend_series(team_id, term)
    # Clean NaN and formatting for template
    for row in series:
        for key, value in row.items():
            if value is None:
                row[key] = "-"
    return templates.TemplateResponse(
        "trend_stats.html",
        {"request": request, "series": series, "term": term, "team_id": team_id}
    )
