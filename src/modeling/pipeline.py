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


def create_random_forest_pipeline():
    """Create a Random Forest pipeline."""

    return Pipeline([
        ("model", RandomForestClassifier(
            n_estimators=200,
            random_state=42,
            n_jobs=-1
        ))
    ])
