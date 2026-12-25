"""Phase 7: evaluate the tuned pipeline on the untouched test set.

Run from the project root:  python -m src.evaluate
"""
import json
from pathlib import Path

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.inspection import permutation_importance
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    PrecisionRecallDisplay,
    RocCurveDisplay,
    accuracy_score,
    average_precision_score,
    classification_report,
    confusion_matrix,
    f1_score,
    make_scorer,
    precision_score,
    recall_score,
    roc_auc_score,
)

# PhiUSIIL uses 0 = phishing, 1 = legitimate. Change these if your data differs.
PHISHING, LEGITIMATE = 0, 1

MODEL_PATH = Path("models/best_pipeline.joblib")
X_TEST_PATH = Path("data/processed/X_test.csv")
Y_TEST_PATH = Path("data/processed/y_test.csv")
REPORT_DIR = Path("reports")


def main():
    REPORT_DIR.mkdir(exist_ok=True)

    model = joblib.load(MODEL_PATH)
    X_test = pd.read_csv(X_TEST_PATH)
    y_test = pd.read_csv(Y_TEST_PATH).squeeze("columns")

    y_pred = model.predict(X_test)
    phishing_col = list(model.classes_).index(PHISHING)
    phishing_prob = model.predict_proba(X_test)[:, phishing_col]
    is_phishing = (y_test == PHISHING).astype(int)

    labels = [LEGITIMATE, PHISHING]
    names = ["Legitimate", "Phishing"]
    matrix = confusion_matrix(y_test, y_pred, labels=labels)

    metrics = {
        "accuracy": accuracy_score(y_test, y_pred),
        "precision": precision_score(y_test, y_pred, pos_label=PHISHING),
        "recall": recall_score(y_test, y_pred, pos_label=PHISHING),
        "f1": f1_score(y_test, y_pred, pos_label=PHISHING),
        "roc_auc": roc_auc_score(is_phishing, phishing_prob),
        "pr_auc": average_precision_score(is_phishing, phishing_prob),
        "missed_phishing": int(matrix[1, 0]),
        "false_alarms": int(matrix[0, 1]),
        "false_positive_rate": float(matrix[0, 1] / matrix[0].sum()),
        "confusion_matrix": matrix.tolist(),
        "labels": names,
        "test_rows": len(y_test),
    }

    (REPORT_DIR / "metrics.json").write_text(json.dumps(metrics, indent=2))
    report = classification_report(y_test, y_pred, labels=labels,
                                target_names=names, digits=4)
    (REPORT_DIR / "classification_report.txt").write_text(report)
    print(report)
    for key in ("roc_auc", "pr_auc", "missed_phishing",
                "false_alarms", "false_positive_rate"):
        print(f"{key}: {metrics[key]:.4f}")

    ConfusionMatrixDisplay(matrix, display_labels=names).plot(cmap="Blues")
    plt.tight_layout()
    plt.savefig(REPORT_DIR / "confusion_matrix.png", dpi=150)
    plt.close()

    RocCurveDisplay.from_predictions(is_phishing, phishing_prob, name="PhishGuard")
    plt.tight_layout()
    plt.savefig(REPORT_DIR / "roc_curve.png", dpi=150)
    plt.close()

    PrecisionRecallDisplay.from_predictions(is_phishing, phishing_prob,
                                            name="PhishGuard")
    plt.tight_layout()
    plt.savefig(REPORT_DIR / "pr_curve.png", dpi=150)
    plt.close()

    # Permutation importance: how much phishing F1 drops when a feature is shuffled.
    sample = X_test.sample(min(len(X_test), 5000), random_state=42)
    result = permutation_importance(
        model, sample, y_test.loc[sample.index],
        scoring=make_scorer(f1_score, pos_label=PHISHING),
        n_repeats=5, random_state=42,
    )
    importance = pd.Series(result.importances_mean, index=X_test.columns)
    importance = importance.sort_values(ascending=False)
    importance.to_csv(REPORT_DIR / "feature_importance.csv",
                      header=["importance"], index_label="feature")
    importance.head(15).iloc[::-1].plot.barh()
    plt.xlabel("Drop in phishing F1")
    plt.tight_layout()
    plt.savefig(REPORT_DIR / "feature_importance.png", dpi=150)
    plt.close()


if __name__ == "__main__":
    main()
