import pandas as pd

RAW = "data/processed/nba_games_with_trends.csv"
OUT = "data/processed/dims/dim_date.csv"

def build_dim_date():
    df = pd.read_csv(RAW, parse_dates=["game_date"])

    dim = pd.DataFrame()
    dim["date_id"] = df["game_date"].dt.strftime("%Y%m%d").astype(int)
    dim["game_date"] = df["game_date"]
    dim["year"] = df["game_date"].dt.year
    dim["month"] = df["game_date"].dt.month
    dim["day"] = df["game_date"].dt.day
    dim["week"] = df["game_date"].dt.isocalendar().week.astype(int)
    dim["season"] = df["season_id"].astype(str)

    dim = dim.drop_duplicates().reset_index(drop=True)

    dim.to_csv(OUT, index=False)
    print(f"[OK] Dimension DATE générée → {OUT}")

if __name__ == "__main__":
    build_dim_date()
