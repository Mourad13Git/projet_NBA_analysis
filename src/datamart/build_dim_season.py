import pandas as pd

RAW = "data/processed/nba_games_with_trends.csv"
OUT = "data/processed/dims/dim_season.csv"

def build_dim_season():
    df = pd.read_csv(RAW)

    dim = df[["season_id"]].drop_duplicates().reset_index(drop=True)

    dim["season_name"] = dim["season_id"].astype(str)
    dim["start_year"] = dim["season_id"] // 10000
    dim["end_year"] = (dim["season_id"] // 10000) + 1

    dim.to_csv(OUT, index=False)
    print(f"[OK] Dimension SEASON générée → {OUT}")

if __name__ == "__main__":
    build_dim_season()
