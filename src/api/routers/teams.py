# src/api/routers/teams.py
from fastapi import APIRouter, Request, HTTPException
from fastapi.templating import Jinja2Templates
import pandas as pd
import numpy as np
from pathlib import Path
import os
from typing import List, Dict, Any

router = APIRouter()

# --- Paths (résolus relativement au fichier) ---
# src/api/routers/teams.py -> parents: routers (0), api (1), src (2), project root (3)
THIS_FILE = Path(__file__).resolve()
API_DIR = THIS_FILE.parents[1]               # .../src/api
TEMPLATES_DIR = API_DIR / "templates"        # .../src/api/templates
STATIC_DIR = API_DIR / "static"              # .../src/api/static

# Data file (project_root/data/processed/analytics/...)
PROJECT_ROOT = THIS_FILE.parents[3]
DATA_FILE = PROJECT_ROOT / "data" / "processed" / "analytics" / "team_season_performance.parquet"

# Jinja2 templates (point to src/api/templates)
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

# NOTE: do NOT mount static here using router.mount().
# Instead, mount static in main.py once (project root) so it's served under /static:
#    from fastapi.staticfiles import StaticFiles
#    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
# Then in templates use: <link rel="stylesheet" href="{{ url_for('static', path='style.css') }}">

# --- Data loading (lazy + cached) ---
_DF_CACHE: pd.DataFrame | None = None

def _load_dataframe() -> pd.DataFrame:
    global _DF_CACHE
    if _DF_CACHE is None:
        if not DATA_FILE.exists():
            raise FileNotFoundError(f"Data file not found: {DATA_FILE}")
        # read_parquet may require pyarrow/fastparquet; we assume CSV fallback was handled earlier.
        _DF_CACHE = pd.read_parquet(str(DATA_FILE))
    return _DF_CACHE

# --- Utility: clean dataframe for JSON ---
def _clean_df_for_json(df: pd.DataFrame) -> pd.DataFrame:
    """Return a copy of df where NaN/inf are replaced by None and floats rounded for readability."""
    df_clean = df.copy()

    # Replace inf/-inf with NaN, then replace NaN with None for JSON
    df_clean = df_clean.replace([np.inf, -np.inf], np.nan)

    # Round common float columns if they exist
    for col in ["pts_pg", "reb_pg", "ast_pg", "win_rate"]:
        if col in df_clean.columns:
            # avoid errors if column contains non-numeric values
            df_clean[col] = pd.to_numeric(df_clean[col], errors="coerce").round(2)

    # Replace remaining NaN with None (JSON serializable as null)
    df_clean = df_clean.where(pd.notnull(df_clean), None)

    return df_clean

# --- Data access function (public) ---
def get_team_season_stats(team_id: int) -> List[Dict[str, Any]]:
    """
    Return a list of dicts with season-level aggregates for a given team_id.
    This reads the cached parquet file, filters by team_id, cleans values for JSON.
    """
    try:
        df = _load_dataframe()
    except FileNotFoundError as e:
        raise HTTPException(status_code=500, detail=str(e))

    # Ensure team_id column exists
    if "team_id" not in df.columns:
        raise HTTPException(status_code=500, detail="team_id column not found in data")

    team_df = df[df["team_id"] == team_id]

    if team_df.empty:
        raise HTTPException(status_code=404, detail="Team not found")

    safe = _clean_df_for_json(team_df)

    # Optionally sort by season_id if present
    if "season_id" in safe.columns:
        safe = safe.sort_values(by="season_id")

    # Return list of dicts
    return safe.to_dict(orient="records")

# --- Routes ---

@router.get("/season/{team_id}", response_model=List[Dict[str, Any]])
def api_team_season_stats(team_id: int):
    """
    JSON API endpoint: /teams/season/{team_id}
    Returns season-by-season aggregated stats for the requested team_id.
    """
    return get_team_season_stats(team_id)


@router.get("/ui/{team_id}")
def show_team_ui(request: Request, team_id: int):
    """
    UI endpoint: /teams/ui/{team_id}
    Renders the Jinja2 template 'team_stats.html' located in src/api/templates.
    The template should reference the CSS as:
        <link rel="stylesheet" href="{{ url_for('static', path='style.css') }}">
    Make sure main.py mounts the static directory so /static/style.css is served.
    """
    data = get_team_season_stats(team_id)
    return templates.TemplateResponse("team_stats.html", {"request": request, "team_data": data})
