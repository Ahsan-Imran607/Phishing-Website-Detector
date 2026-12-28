import sys
import json
import joblib
import pandas as pd
import sklearn

from pathlib import Path
from functools import lru_cache
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parents[1]

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.features.url_features import extract_url_features


MODEL_PATH = ROOT / "models" / "best_pipeline.joblib"
METADATA_PATH = ROOT / "models" / "metadata.json"


def validate_url(url):

    url = url.strip()

    if not url:
        raise ValueError("Please enter a website URL.")

    if any(char.isspace() for char in url):
        raise ValueError("URL cannot contain spaces.")

    if "://" not in url:
        url = "https://" + url

    parsed = urlparse(url)

    if parsed.scheme not in ("http", "https"):
        raise ValueError("Only HTTP and HTTPS URLs are supported.")

    if not parsed.hostname:
        raise ValueError("Invalid website address.")

    if "." not in parsed.hostname and ":" not in parsed.hostname:
        raise ValueError("Please enter a valid domain.")

    if parsed.username is not None or parsed.password is not None:
        raise ValueError("URLs containing credentials are not supported.")

    # Check whether the port is valid.
    _ = parsed.port

    return url


@lru_cache(maxsize=1)
def load_model():

    if not MODEL_PATH.is_file():
        raise FileNotFoundError(
            f"Trained model not found: {MODEL_PATH}"
        )

    metadata = json.loads(
        METADATA_PATH.read_text(encoding="utf-8")
    )

    expected_version = metadata["scikit_learn_version"]

    if sklearn.__version__ != expected_version:
        raise RuntimeError(
            f"Model requires scikit-learn {expected_version}, "
            f"but installed version is {sklearn.__version__}."
        )

    model = joblib.load(MODEL_PATH)

    if set(model.classes_) != {0, 1}:
        raise RuntimeError("Unexpected model classification labels.")

    features = metadata["features"]

    if hasattr(model, "feature_names_in_"):
        if list(model.feature_names_in_) != features:
            raise RuntimeError("Model feature names do not match metadata.")

    return model, metadata


class PredictionBackend:

    @property
    def mode(self):
        return "Trained ML Model"

    @property
    def metadata(self):
        return load_model()[1]

    def predict(self, url):

        url = validate_url(url)

        model, metadata = load_model()

        indicators = extract_url_features(url)

        features = pd.DataFrame(
            [indicators],
            columns=metadata["features"]
        )

        label = int(model.predict(features)[0])

        probabilities = model.predict_proba(features)[0]

        scores = {
            int(cls): float(prob) * 100
            for cls, prob in zip(
                model.classes_,
                probabilities
            )
        }

        return {
            "url": url,
            "prediction": metadata["labels"][str(label)],
            "confidence": round(scores[label], 2),
            "phishing_probability": round(scores[1], 2),
            "legitimate_probability": round(scores[0], 2),
            "indicators": indicators,
            "mode": self.mode
        }


backend = PredictionBackend()