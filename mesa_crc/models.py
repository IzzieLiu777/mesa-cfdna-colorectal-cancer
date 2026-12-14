"""Baseline pipelines and cross-validation definitions."""
import pandas as pd
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.feature_selection import VarianceThreshold, SelectKBest, f_classif
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, StratifiedGroupKFold, cross_validate

SCORING = {"roc_auc": "roc_auc", "average_precision": "average_precision", "balanced_accuracy": "balanced_accuracy"}


def classifier():
    # Retain liblinear to match the reference calculation.
    return LogisticRegression(C=1.0, solver="liblinear", max_iter=2000, random_state=42)


def baseline():
    return Pipeline([
        ("impute", SimpleImputer(strategy="median")),
        ("remove_constant", VarianceThreshold()),
        ("select", SelectKBest(score_func=f_classif, k=100)),
        ("scale", StandardScaler()),
        ("model", classifier()),
    ])


def metadata_model():
    return Pipeline([("impute", SimpleImputer(strategy="median")), ("scale", StandardScaler()), ("model", classifier())])


def random_cv():
    return StratifiedKFold(n_splits=5, shuffle=True, random_state=42)


def source_splits(X, y, clinical):
    groups = clinical.loc[X.index, "Site"].astype("string").str.strip()
    if groups.isna().any() or groups.eq("").any():
        raise ValueError("Source grouping requires nonmissing sites")
    cv = StratifiedGroupKFold(n_splits=3, shuffle=True, random_state=42)
    splits = list(cv.split(X, y, groups=groups))
    for train, test in splits:
        if not set(groups.iloc[train]).isdisjoint(groups.iloc[test]):
            raise ValueError("Source overlap across a fold")
        if y.iloc[train].nunique() != 2 or y.iloc[test].nunique() != 2:
            raise ValueError("Single-class fold: AUC is not defined")
    return splits


def cv_table(model, X, y, cv):
    scores = cross_validate(model, X, y, cv=cv, scoring=SCORING, n_jobs=1, error_score="raise")
    table = pd.DataFrame({
        "ROC_AUC": scores["test_roc_auc"],
        "Average_precision": scores["test_average_precision"],
        "Balanced_accuracy": scores["test_balanced_accuracy"],
    }, index=range(1, len(scores["test_roc_auc"]) + 1))
    table.index.name = "Fold"
    return table


def metadata_features(clinical):
    table = clinical.copy()
    table["sex_M"] = table["Gender"].astype("string").str.strip().str.upper().map({"M": 1, "F": 0})
    if table["sex_M"].isna().any():
        raise ValueError("Unknown gender encoding; inspect instead of silently imputing")
    for name in ("Age", "Sequencing Coverage", "Lambda DNA Methylation Ratio"):
        table[name] = pd.to_numeric(table[name], errors="raise")
    return table
