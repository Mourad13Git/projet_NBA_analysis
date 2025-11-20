import pandas as pd
import os

RAW_PATH = "data/raw/"
PROCESSED_PATH = "data/processed/"
os.makedirs(PROCESSED_PATH, exist_ok=True)

# Dictionnaire nettoyage par fichier
DROP_COLS = {
    "common_player_info.csv": ["player_slug", "display_first_last", "display_last_comma_first", "display_fi_last", "playercode"],
    "draft_combine_stats.csv": ["player_name", "height_wo_shoes_ft_in", "height_w_shoes_ft_in"] + [col for col in []],  # colonnes spot_* supprimées ensuite
    "draft_history.csv": ["organization", "organization_type", "player_profile_flag"],
    "game.csv": ["video_available_home", "video_available_away", "plus_minus_home", "plus_minus_away"],
    "game_info.csv": ["attendance", "game_time"],
    "game_summary.csv": ["gamecode", "natl_tv_broadcaster_abbreviation", "live_period", "live_pc_time", "live_period_time_bcast", "wh_status"],
    "inactive_players.csv": ["jersey_num", "team_city"],
    "line_score.csv": [col for col in [] if col.startswith("pts_ot")] + ["team_wins_losses_home", "team_wins_losses_away", "team_nickname_home", "team_nickname_away"],
    "officials.csv": ["jersey_num"],
    "other_stats.csv": [],
    "player.csv": [],
    "play_by_play.csv": ["video_available_flag"],
    "team.csv": ["state"],
    "team_details.csv": ["owner", "generalmanager", "facebook", "instagram", "twitter"],
    "team_history.csv": [],
    "team_info_common.csv": ["team_slug", "team_code", "min_year", "max_year", "league_id", "season_id"]
}

def clean_csv(filename):
    raw_file = os.path.join(RAW_PATH, filename)
    try:
        df = pd.read_csv(raw_file)
        print(f"Chargé {filename}, {len(df)} lignes")

        # Suppression colonnes inutiles
        cols_to_drop = DROP_COLS.get(filename, [])
        # Colonnes spot_* dans draft_combine_stats
        if filename == "draft_combine_stats.csv":
            cols_to_drop += [c for c in df.columns if c.startswith("spot_") or c.startswith("off_drib_") or c.startswith("on_move_")]
        df = df.drop(columns=[c for c in cols_to_drop if c in df.columns])

        # Normalisation colonnes
        df.columns = [col.strip().replace(" ", "_").lower() for col in df.columns]

        # Sauvegarde
        processed_file = os.path.join(PROCESSED_PATH, filename.replace(".csv", "_clean.csv"))
        df.to_csv(processed_file, index=False)
        print(f"→ {filename} nettoyé et sauvegardé dans {processed_file}\n")
    except Exception as e:
        print(f"Erreur sur {filename}: {e}")

def clean_google_trends():
    filename = "google_trends_nba.csv"
    raw_file = os.path.join(RAW_PATH, filename)
    try:
        df = pd.read_csv(raw_file)
        print(f"Chargé {filename}, {len(df)} lignes")
        if "isPartial" in df.columns:
            df = df.drop(columns=["isPartial"])
        df.columns = [col.strip().replace(" ", "_").lower() for col in df.columns]
        processed_file = os.path.join(PROCESSED_PATH, filename.replace(".csv", "_clean.csv"))
        df.to_csv(processed_file, index=True)
        print(f"→ Google Trends nettoyé et sauvegardé dans {processed_file}\n")
    except Exception as e:
        print(f"Erreur sur {filename}: {e}")

if __name__ == "__main__":
    # Nettoyage Kaggle
    for f in DROP_COLS.keys():
        clean_csv(f)
    # Nettoyage Google Trends
    clean_google_trends()
    print("=== ETL COMPLET TERMINÉ ✅ ===")
