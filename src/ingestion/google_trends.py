from pytrends.request import TrendReq
import pandas as pd
import os

def fetch_google_trends(keywords, timeframe="2010-01-01 2024-12-31"):
    pytrends = TrendReq()

    pytrends.build_payload(keywords, timeframe=timeframe)

    df = pytrends.interest_over_time()

    return df


def save_to_raw(df, filename):
    raw_path = "data/raw/"
    os.makedirs(raw_path, exist_ok=True)

    full_path = os.path.join(raw_path, filename)

    df.to_csv(full_path, index=True)
    print(f"Google Trends sauvegardé dans : {full_path}")


if __name__ == "__main__":
    keywords = ["NBA", "LeBron James", "Golden State Warriors", "NBA Finals"]
    
    df = fetch_google_trends(keywords)
    save_to_raw(df, "google_trends_nba.csv")
