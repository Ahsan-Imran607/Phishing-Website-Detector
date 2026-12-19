import pandas as pd
import os

# Dataset path (relative to project root)
file_path = "data/raw/PhiUSIIL_Phishing_URL_Dataset.csv"

if not os.path.exists(file_path):
    print("ERROR: Dataset file not found!")

else:
    try:
        df = pd.read_csv(file_path)

        print("Dataset loaded successfully!")
        print("-" * 40)

        file_size = os.path.getsize(file_path) / (1024 * 1024)

        print("File size:", round(file_size, 2), "MB")
        print("Total rows:", df.shape[0])
        print("Total columns:", df.shape[1])

        print("\nColumn names:")
        print(df.columns.tolist())

        print("\nFirst 5 records:")
        print(df.head())

        print("\nDataset verification completed!")

    except Exception as e:
        print("ERROR while loading dataset:", e)
