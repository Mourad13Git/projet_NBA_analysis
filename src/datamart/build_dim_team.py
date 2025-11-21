import pandas as pd
import os

RAW = "data/processed/nba_games_with_trends.csv"
OUT = "data/processed/dims/dim_team.csv"

def build_dim_team():
    df = pd.read_csv(RAW)

    # Colonnes d'équipe (home + away si dispo)
    cols = [
        "team_id_home", "team_abbreviation_home", "team_name_home",
        "team_city_home", "team_conference_home", "team_division_home"
    ]

    # Filtrer uniquement les colonnes existantes (protection)
    cols = [c for c in cols if c in df.columns]

    dim = df[cols].drop_duplicates().reset_index(drop=True)

    # Renommer proprement
    rename_map = {
        "team_id_home": "team_id",
        "team_abbreviation_home": "team_abbreviation",
        "team_name_home": "team_name",
        "team_city_home": "team_city",
        "team_conference_home": "team_conference",
        "team_division_home": "team_division"
    }
    dim = dim.rename(columns=rename_map)

    dim.to_csv(OUT, index=False)
    print(f"[OK] Dimension TEAM générée → {OUT}")

if __name__ == "__main__":
    build_dim_team()
