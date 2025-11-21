import pandas as pd

RAW = "data/processed/nba_games_with_trends.csv"
OUT = "data/processed/fact/fact_game_stats.csv"

def build_fact_games():
    df = pd.read_csv(RAW, parse_dates=["game_date"])

    # Attributs clés
    fact = pd.DataFrame()
    fact["game_id"] = df["game_id"]
    fact["team_id_home"] = df["team_id_home"]
    fact["season_id"] = df["season_id"]
    fact["date_id"] = df["game_date"].dt.strftime("%Y%m%d").astype(int)

    # Colonnes numériques -> métriques
    metrics = [
        c for c in df.columns
        if any(s in c for s in ["fg", "ft", "reb", "ast", "stl", "blk", "tov", "pts"])
    ]

    for m in metrics:
        fact[m] = df[m]

    # Google Trends
    trends_cols = ["NBA", "LeBron James", "Golden State Warriors", "NBA Finals"]
    for t in trends_cols:
        if t in df.columns:
            fact[t] = df[t]

    fact.to_csv(OUT, index=False)
    print(f"[OK] Table de faits générée → {OUT}")

if __name__ == "__main__":
    build_fact_games()
