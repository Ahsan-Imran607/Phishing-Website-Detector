from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


# Features used by our ML models
FEATURE_COLUMNS = [
    "DomainLength",
    "TLDLength",
    "NoOfSubDomain",
    "NoOfDigitsInDomain",
    "NoOfHyphensInDomain",
    "IsDomainIP"
]


def build_preprocessor(scale=False):
    """
    Preprocessing step shared by every model:
    fill missing values with the median, and optionally standardise.
    (Tree models do not need scaling; Logistic Regression does.)
    """

    steps = [("imputer", SimpleImputer(strategy="median"))]

    if scale:
        steps.append(("scaler", StandardScaler()))

    return ColumnTransformer([
        ("numeric", Pipeline(steps), FEATURE_COLUMNS)
    ])


def create_logistic_regression_pipeline():
    """Create a Logistic Regression pipeline (preprocessing + model)."""

    return Pipeline([
        ("preprocessor", build_preprocessor(scale=True)),
        ("model", LogisticRegression(max_iter=1000, random_state=42))
    ])


def create_random_forest_pipeline(
    n_estimators=200,
    max_depth=None,
    min_samples_split=2
):
    """Create a configurable Random Forest pipeline (preprocessing + model)."""

    return Pipeline([
        ("preprocessor", build_preprocessor(scale=False)),
        ("model", RandomForestClassifier(
            n_estimators=n_estimators,
            max_depth=max_depth,
            min_samples_split=min_samples_split,
            random_state=42,
            n_jobs=-1
        ))
    ])
