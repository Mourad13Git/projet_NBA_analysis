import pandas as pd

OUT = "data/processed/dims/dim_trends_topic.csv"

def build_dim_trends_topic():

    topics = {
        "NBA": "league",
        "LeBron James": "player",
        "Golden State Warriors": "team",
        "NBA Finals": "event"
    }

    dim = pd.DataFrame([
        {"topic_id": i+1, "topic_label": k, "topic_type": v}
        for i, (k, v) in enumerate(topics.items())
    ])

    dim.to_csv(OUT, index=False)
    print(f"[OK] Dimension TRENDS_TOPIC générée → {OUT}")

if __name__ == "__main__":
    build_dim_trends_topic()
