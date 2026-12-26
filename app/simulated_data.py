import pandas as pd
import random
from datetime import datetime, timedelta


def generate_demo_data():
    rng = random.Random(42)
    records = []

    for i in range(7):
        date = datetime.now() - timedelta(days=6 - i)

        records.append({
            "Date": date.strftime("%d %b"),
            "Legitimate": rng.randint(40, 100),
            "Phishing": rng.randint(10, 40)
        })

    return pd.DataFrame(records)