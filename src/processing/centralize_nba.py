import pandas as pd
from pathlib import Path

RAW = Path("data/raw")
PROCESSED = Path("data/processed")
PROCESSED.mkdir(parents=True, exist_ok=True)

# -----------------------------
# 1. Charger les jeux de données NBA
# -----------------------------
games = pd.read_csv(RAW / "game.csv", parse_dates=["game_date"])
teams = pd.read_csv(RAW / "team.csv")
players = pd.read_csv(RAW / "player.csv")

# -----------------------------
# 2. Charger Google Trends
# -----------------------------
trends = pd.read_csv("data/raw/google_trends_nba.csv", parse_dates=["date"])


# Renommer "date" → "trend_date" pour éviter conflits
trends = trends.rename(columns={"date": "trend_date"})

# -----------------------------
# 3. Normaliser les dates des jeux NBA
# -----------------------------
games["game_date"] = pd.to_datetime(games["game_date"])
games["game_month"] = games["game_date"].dt.to_period("M").dt.to_timestamp()

trends["trend_month"] = trends["trend_date"].dt.to_period("M").dt.to_timestamp()

# -----------------------------
# 4. Fusion NBA + Google Trends
# -----------------------------
games_merged = games.merge(
    trends[["trend_month", "NBA", "LeBron James", "Golden State Warriors", "NBA Finals"]],
    left_on="game_month",
    right_on="trend_month",
    how="left"
)

# Nettoyage des colonnes techniques
games_merged = games_merged.drop(columns=["trend_month"])

# -----------------------------
# 5. Sauvegarde
# -----------------------------
output_path = PROCESSED / "nba_games_with_trends.csv"
games_merged.to_csv(output_path, index=False)

print(f"Centralisation terminée. Fichier généré : {output_path}")
