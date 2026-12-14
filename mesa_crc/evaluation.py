"""Fixed-prediction metrics, intervals and stage summaries."""
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score, average_precision_score, balanced_accuracy_score, confusion_matrix


def stage_group(stage):
    if pd.isna(stage):
        return "Unknown"
    if stage in (1, 2):
        return "I–II"
    if stage in (3, 4):
        return "III–IV"
    return "Other"


def prediction_metrics(y, probabilities, predictions):
    tn, fp, fn, tp = confusion_matrix(y, predictions, labels=[0, 1]).ravel()
    return pd.Series({
        "ROC_AUC": roc_auc_score(y, probabilities),
        "Average_precision": average_precision_score(y, probabilities),
        "Sensitivity": tp / (tp + fn), "Specificity": tn / (tn + fp),
        "Balanced_accuracy": balanced_accuracy_score(y, predictions),
        "TN": tn, "FP": fp, "FN": fn, "TP": tp,
    })


def auc_interval(y, scores, iterations=2000):
    # Resample within classes to keep the observed case-control counts fixed.
    labels, scores = np.asarray(y), np.asarray(scores)
    positive, negative = np.flatnonzero(labels == 1), np.flatnonzero(labels == 0)
    rng = np.random.default_rng(42)
    estimates = []
    for _ in range(iterations):
        idx = np.concatenate([rng.choice(positive, len(positive), replace=True), rng.choice(negative, len(negative), replace=True)])
        estimates.append(roc_auc_score(labels[idx], scores[idx]))
    low, high = np.quantile(estimates, [0.025, 0.975])
    return pd.Series({"AUC": roc_auc_score(labels, scores), "CI_lower": low, "CI_upper": high})


def stage_table(predictions, clinical):
    detail = predictions.join(clinical[["Stage"]], how="left", validate="one_to_one")
    detail["stage_group"] = pd.to_numeric(detail["Stage"], errors="coerce").map(stage_group)
    result = detail.loc[detail["true_label"].eq(1)].groupby("stage_group").agg(
        cancer_count=("predicted_label", "size"), detected=("predicted_label", "sum")
    )
    result["missed"] = result["cancer_count"] - result["detected"]
    result["sensitivity"] = result["detected"] / result["cancer_count"]
    return result
