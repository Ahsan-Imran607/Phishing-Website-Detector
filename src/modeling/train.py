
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


# Dataset path
PROCESSED_DATA_PATH = "data/processed/phishing_cleaned.csv"


def load_and_split_data():
    """Load dataset and create group-aware training/testing sets."""

    # 1. Load processed dataset
    df = pd.read_csv(PROCESSED_DATA_PATH)

    # 2. Validate required columns
    required_columns = FEATURE_COLUMNS + ["label"]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(f"Missing column: {column}")

    # 3. Separate features and target
    X = df[FEATURE_COLUMNS]
    y = df["label"]

    # 4. Group identical feature combinations
    groups = pd.util.hash_pandas_object(
        X, index=False
    )

    # 5. Create stratified group split
    splitter = StratifiedGroupKFold(
        n_splits=5,
        shuffle=True,
        random_state=42
    )

    train_idx, test_idx = next(
        splitter.split(X, y, groups)
    )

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

    return make_scorer(
        f1_score,
        pos_label=0
    )


def tune_random_forest(X_train, y_train, groups_train):
    """Tune Random Forest using grouped cross-validation."""

    random_forest = create_random_forest_pipeline()

    param_grid = {
        "model__n_estimators": [100, 200],
        "model__max_depth": [10, 20, None],
        "model__min_samples_split": [2, 5]
    }

    cv = StratifiedGroupKFold(
        n_splits=5,
        shuffle=True,
        random_state=42
    )

    grid_search = GridSearchCV(
        estimator=random_forest,
        param_grid=param_grid,
        scoring=get_phishing_f1_scorer(),
        cv=cv,
        n_jobs=1,
        verbose=1
    )

    grid_search.fit(
        X_train,
        y_train,
        groups=groups_train
    )

    print("\nBest Random Forest Parameters:")
    print(grid_search.best_params_)

    print("\nBest Cross-Validation F1 Score (Phishing):")
    print(grid_search.best_score_)

    print("\nSelected Random Forest Configuration:")
    print(grid_search.best_estimator_)

    return grid_search.best_estimator_, grid_search.best_score_


def compare_models_cv(X_train, y_train, groups_train, rf_best_score):
    """Compare Logistic Regression and tuned Random Forest CV scores."""

    cv = StratifiedGroupKFold(
        n_splits=5,
        shuffle=True,
        random_state=42
    )

    scorer = get_phishing_f1_scorer()

    # Evaluate Logistic Regression
    logistic_model = create_logistic_regression_pipeline()

    logistic_scores = cross_val_score(
        logistic_model,
        X_train,
        y_train,
        groups=groups_train,
        cv=cv,
        scoring=scorer,
        n_jobs=1
    )

    logistic_mean = logistic_scores.mean()

    print("\nLogistic Regression")
    print("Fold F1 scores:", logistic_scores)
    print("Mean F1 score:", logistic_mean)

    # Random Forest score already obtained from GridSearchCV
    print("\nTuned Random Forest")
    print("Best Cross-Validation F1 Score:", rf_best_score)

    # Compare both models
    print("\nModel Comparison:")
    print("Logistic Regression F1:", logistic_mean)
    print("Random Forest F1:", rf_best_score)

    if rf_best_score > logistic_mean:
        print("\nRandom Forest performed better in cross-validation.")
    elif logistic_mean > rf_best_score:
        print("\nLogistic Regression performed better in cross-validation.")
    else:
        print("\nBoth models have equal cross-validation scores.")


if __name__ == "__main__":

    # 1. Load and split dataset
    X_train, X_test, y_train, y_test, groups_train = load_and_split_data()

    # 2. Tune Random Forest
    best_random_forest, rf_best_score = tune_random_forest(
        X_train,
        y_train,
        groups_train
    )

    # 3. Compare models using cross-validation
    compare_models_cv(
        X_train,
        y_train,
        groups_train,
        rf_best_score
    )

    print("\nModel training, tuning and comparison completed!")
