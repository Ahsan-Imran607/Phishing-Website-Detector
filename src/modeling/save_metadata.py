"""Phase 8: save metadata next to the trained pipeline.

Run after train and evaluate:  python -m src.modeling.save_metadata
"""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import joblib
import sklearn

from src.modeling.pipeline import FEATURE_COLUMNS

# Fill these in with where your dataset came from.
DATASET_SOURCE = "PhiUSIIL Phishing URL Dataset, https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset"
DATASET_VERSION = "Downloaded on 2026-12-20"  # TODO: put your download date

MODEL_PATH = Path("models/best_pipeline.joblib")
DATA_PATH = Path("data/processed/phishing_cleaned.csv")
METRICS_PATH = Path("reports/metrics.json")
METADATA_PATH = Path("models/metadata.json")


def main():
    pipeline = joblib.load(MODEL_PATH)
    classifier = pipeline.steps[-1][1]

    metadata = {
        "model_name": type(classifier).__name__,
        "features": list(FEATURE_COLUMNS),
        "labels": {"0": "Legitimate", "1": "Phishing"},
        "training": {
            "split": "StratifiedGroupKFold, 1 of 5 folds held out for testing",
            "cross_validation": "5-fold StratifiedGroupKFold",
            "selection_metric": "F1 (phishing)",
            "random_state": 42,
            "parameters": classifier.get_params(),
        },
        "evaluation": json.loads(METRICS_PATH.read_text()),
        "dataset": {
            "source": DATASET_SOURCE,
            "version": DATASET_VERSION,
            "sha256": hashlib.sha256(DATA_PATH.read_bytes()).hexdigest(),
        },
        "scikit_learn_version": sklearn.__version__,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    METADATA_PATH.write_text(json.dumps(metadata, indent=2, default=str))
    print("Metadata saved to", METADATA_PATH)


if __name__ == "__main__":
    main()
