from pathlib import Path

import joblib
import pandas as pd

from sklearn.model_selection import (
    StratifiedGroupKFold,
    GridSearchCV,
    cross_val_score
)

from sklearn.metrics import make_scorer, f1_score

from src.modeling.pipeline import (
    create_logistic_regression_pipeline,
    create_random_forest_pipeline,
    FEATURE_COLUMNS
)


# Paths
PROCESSED_DATA_PATH = "data/processed/phishing_cleaned.csv"
MODEL_PATH = "models/best_pipeline.joblib"
X_TEST_PATH = "data/processed/X_test.csv"
Y_TEST_PATH = "data/processed/y_test.csv"


def load_and_split_data():
    """Load dataset and create group-aware training/testing sets."""

    # 1. Load processed dataset
    df = pd.read_csv(PROCESSED_DATA_PATH)

    # 2. Validate required columns
    for column in FEATURE_COLUMNS + ["label"]:
        if column not in df.columns:
            raise ValueError(f"Missing column: {column}")

    # 3. Separate features and target
    X = df[FEATURE_COLUMNS]
    y = df["label"]

    # 4. Group identical feature combinations
    groups = pd.util.hash_pandas_object(X, index=False)

    # 5. Create stratified group split (about 80/20)
    splitter = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)
    train_idx, test_idx = next(splitter.split(X, y, groups))

    # 6. Create training and testing sets
    X_train = X.iloc[train_idx].copy()
    X_test = X.iloc[test_idx].copy()
    y_train = y.iloc[train_idx].copy()
    y_test = y.iloc[test_idx].copy()
    groups_train = groups.iloc[train_idx].copy()

    # 7. Display split information
    print("Training records:", len(X_train))
    print("Testing records:", len(X_test))
    print("\nTraining class distribution:")
    print(y_train.value_counts().sort_index())
    print("\nTesting class distribution:")
    print(y_test.value_counts().sort_index())

    # 8. Verify no feature groups overlap
    overlap = set(groups_train) & set(groups.iloc[test_idx])
    print("\nOverlapping feature groups:", len(overlap))

    return X_train, X_test, y_train, y_test, groups_train


def get_phishing_f1_scorer():
    """Create an F1 scorer that treats phishing (label 0) as positive."""

    return make_scorer(f1_score, pos_label=0)


def tune_random_forest(X_train, y_train, groups_train):
    """Tune Random Forest using grouped cross-validation."""

    param_grid = {
        "model__n_estimators": [100, 200],
        "model__max_depth": [10, 20, None],
        "model__min_samples_split": [2, 5]
    }

    cv = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)

    grid_search = GridSearchCV(
        estimator=create_random_forest_pipeline(),
        param_grid=param_grid,
        scoring=get_phishing_f1_scorer(),
        cv=cv,
        n_jobs=1,
        verbose=1
    )

    grid_search.fit(X_train, y_train, groups=groups_train)

    print("\nBest Random Forest Parameters:")
    print(grid_search.best_params_)
    print("\nBest Cross-Validation F1 Score (Phishing):")
    print(grid_search.best_score_)

    return grid_search.best_estimator_, grid_search.best_score_


def select_best_model(X_train, y_train, groups_train, rf_model, rf_score):
    """Compare both models by CV score and return the fitted winner."""

    cv = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)
    logistic_model = create_logistic_regression_pipeline()

    logistic_scores = cross_val_score(
        logistic_model,
        X_train,
        y_train,
        groups=groups_train,
        cv=cv,
        scoring=get_phishing_f1_scorer(),
        n_jobs=1
    )
    logistic_mean = logistic_scores.mean()

    print("\nLogistic Regression fold F1 scores:", logistic_scores)
    print("\nModel Comparison:")
    print("Logistic Regression F1:", logistic_mean)
    print("Random Forest F1:", rf_score)

    if logistic_mean > rf_score:
        print("\nSelected: Logistic Regression")
        return logistic_model.fit(X_train, y_train)

    print("\nSelected: Random Forest")
    return rf_model


if __name__ == "__main__":

    # 1. Load and split dataset
    X_train, X_test, y_train, y_test, groups_train = load_and_split_data()

    # 2. Tune Random Forest
    rf_model, rf_score = tune_random_forest(X_train, y_train, groups_train)

    # 3. Select the best model using cross-validation
    best_model = select_best_model(
        X_train, y_train, groups_train, rf_model, rf_score
    )

    # 4. Save the selected model and test set
    Path(MODEL_PATH).parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(best_model, MODEL_PATH)
    X_test.to_csv(X_TEST_PATH, index=False)
    y_test.to_csv(Y_TEST_PATH, index=False)

    print("\nModel saved to", MODEL_PATH)
