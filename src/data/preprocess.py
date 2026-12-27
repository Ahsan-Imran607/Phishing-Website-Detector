
import pandas as pd

from src.features.url_features import extract_url_features


# File paths
RAW_DATA_PATH = "data/raw/PhiUSIIL_Phishing_URL_Dataset.csv"
PROCESSED_DATA_PATH = "data/processed/phishing_cleaned.csv"


def preprocess_dataset():
    """Load, clean, extract features and save the dataset."""

    # 1. Load original dataset
    df = pd.read_csv(RAW_DATA_PATH)

    print("Original records:", len(df))

    # 2. Validate required columns
    required_columns = ["URL", "label"]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(f"Missing column: {column}")

    # 3. Remove duplicate URLs
    df = df.drop_duplicates(subset="URL", keep="first").copy()

    print("Records after removing duplicates:", len(df))

    # 4. Validate target labels
    if df["label"].isnull().any():
        raise ValueError("Missing target labels found.")

    if not set(df["label"].unique()).issubset({0, 1}):
        raise ValueError("Unexpected target labels found.")

    # 5. Extract features from URLs
    extracted_features = df["URL"].apply(extract_url_features)

    features_df = pd.DataFrame(extracted_features.tolist())

    # 6. Add target column
    processed_df = features_df.copy()
    # Reverse the raw labels: 0 = legitimate, 1 = phishing
    processed_df["label"] = 1 - df["label"].values

    # 7. Check missing values
    if processed_df.isnull().any().any():
        raise ValueError("Missing values found in processed dataset.")

    # 8. Save processed dataset
    processed_df.to_csv(PROCESSED_DATA_PATH, index=False)

    print("\nPreprocessing completed successfully!")
    print("Final dataset shape:", processed_df.shape)
    print("Saved to:", PROCESSED_DATA_PATH)

    print("\nTarget distribution:")
    print(processed_df["label"].value_counts().sort_index())


if __name__ == "__main__":
    preprocess_dataset()
