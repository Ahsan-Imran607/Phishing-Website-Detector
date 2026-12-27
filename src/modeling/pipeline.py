from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier


# Features used by our ML models
FEATURE_COLUMNS = [
    "DomainLength",
    "TLDLength",
    "NoOfSubDomain",
    "NoOfDigitsInDomain",
    "NoOfHyphensInDomain",
    "IsDomainIP"
]


def create_logistic_regression_pipeline():
    """Create a Logistic Regression pipeline."""

    return Pipeline([
        ("scaler", StandardScaler()),
        ("model", LogisticRegression(max_iter=1000, random_state=42))
    ])


def create_random_forest_pipeline(
    n_estimators=200,
    max_depth=None,
    min_samples_split=2
):
    """Create a configurable Random Forest pipeline."""

    return Pipeline([
        ("scaler", StandardScaler()),
        ("model", RandomForestClassifier(
            n_estimators=n_estimators,
            max_depth=max_depth,
            min_samples_split=min_samples_split,
            random_state=42,
            n_jobs=-1
        ))
    ])
