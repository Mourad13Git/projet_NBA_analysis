# src/datamart/build_aggregates.py
import pandas as pd
from pathlib import Path

RAW = Path("data/processed/nba_games_with_trends.csv")
OUT_DIR = Path("data/processed/analytics")
OUT_DIR.mkdir(parents=True, exist_ok=True)

def build_team_season_performance():
    df = pd.read_csv(RAW, parse_dates=["game_date"])
    # Exemple : calculer pts_pg, reb_pg, ast_pg, win_rate par team & season
    # On part du principe que pts_home / pts_away existent
    # Transformer dataset pour avoir une ligne par équipe par match (home + away)
    home_cols = ["game_id","season_id","team_id_home","pts_home","reb_home","ast_home","wl_home","game_date"]
    away_cols = ["game_id","season_id","team_id_away","pts_away","reb_away","ast_away","wl_away","game_date"]
    home = df[[c for c in home_cols if c in df.columns]].copy()
    home.columns = ["game_id","season_id","team_id","pts","reb","ast","wl","game_date"]
    away = df[[c for c in away_cols if c in df.columns]].copy()
    away.columns = ["game_id","season_id","team_id","pts","reb","ast","wl","game_date"]
    teams_games = pd.concat([home, away], ignore_index=True)
    teams_games["wl_flag"] = teams_games["wl"].apply(lambda x: 1 if str(x).upper()=="W" or x==1 else 0)
    agg = teams_games.groupby(["season_id","team_id"]).agg(
        games_played=("game_id","nunique"),
        pts_total=("pts","sum"),
        pts_pg=("pts","mean"),
        reb_pg=("reb","mean"),
        ast_pg=("ast","mean"),
        wins=("wl_flag","sum")
    ).reset_index()
    agg["win_rate"] = agg["wins"] / agg["games_played"]
    out = OUT_DIR / "team_season_performance.parquet"
    agg.to_parquet(out, index=False)
    print("Wrote", out)

def build_team_monthly_trend():
    df = pd.read_csv(RAW, parse_dates=["game_date"])
    # map game_date -> month
    df["month"] = df["game_date"].dt.to_period("M").dt.to_timestamp()
    # same home/away unpivot as above
    # compute points per team per month + mean Google Trends 'NBA' value
    # assume column "NBA" exists
    home = df[["game_id","team_id_home","pts_home","month","NBA"]].rename(
        columns={"team_id_home":"team_id","pts_home":"pts"}
    )
    away = df[["game_id","team_id_away","pts_away","month","NBA"]].rename(
        columns={"team_id_away":"team_id","pts_away":"pts"}
    )
    teams = pd.concat([home, away], ignore_index=True)
    agg = teams.groupby(["team_id","month"]).agg(
        games=("game_id","nunique"),
        pts_total=("pts","sum"),
        pts_avg=("pts","mean"),
        trend_nba=("NBA","mean")
    ).reset_index()
    out = OUT_DIR / "team_monthly_trend.parquet"
    agg.to_csv(str(out).replace(".parquet", ".csv"), index=False)




    print("Wrote", out)

if __name__=="__main__":
    build_team_season_performance()
    build_team_monthly_trend()
