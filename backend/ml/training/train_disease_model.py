"""Train RandomForestClassifier for crop disease-risk prediction."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import label_binarize

from ml.catalog import DISEASE_FEATURES, RISK_LEVELS
from ml.training.common import disease_xy, load_dataset, make_classifier, numeric_of


MODELS = Path(__file__).resolve().parents[1] / "models"


def train() -> dict:
    MODELS.mkdir(parents=True, exist_ok=True)
    df = load_dataset().dropna(subset=DISEASE_FEATURES + ["disease_risk"])
    X, y = disease_xy(df)
    categorical = ["crop"]
    numeric = numeric_of(DISEASE_FEATURES, categorical)
    pipe = make_classifier(categorical, numeric)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    pipe.fit(X_train, y_train)
    pred = pipe.predict(X_test)
    proba = pipe.predict_proba(X_test)
    classes = list(pipe.named_steps["model"].classes_)

    y_bin = label_binarize(y_test, classes=classes)
    try:
        roc = float(roc_auc_score(y_bin, proba, average="weighted", multi_class="ovr"))
    except ValueError:
        roc = None

    metrics = {
        "task": "disease_risk_classification",
        "algorithm": "RandomForestClassifier",
        "n_samples": int(len(df)),
        "n_train": int(len(X_train)),
        "n_test": int(len(X_test)),
        "accuracy": float(accuracy_score(y_test, pred)),
        "precision_weighted": float(precision_score(y_test, pred, average="weighted", zero_division=0)),
        "recall_weighted": float(recall_score(y_test, pred, average="weighted", zero_division=0)),
        "f1_weighted": float(f1_score(y_test, pred, average="weighted", zero_division=0)),
        "roc_auc_weighted_ovr": roc,
        "per_class": classification_report(y_test, pred, output_dict=True, zero_division=0),
        "classes": classes,
        "evaluation_note": "Evaluation performed on synthetic demonstration data.",
        "trained_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }

    importances = pipe.named_steps["model"].feature_importances_
    feat_names = pipe.named_steps["prep"].get_feature_names_out()
    top = sorted(zip(feat_names.tolist(), importances.tolist()), key=lambda x: x[1], reverse=True)[:20]

    metadata = {
        "name": "disease_model",
        "features": DISEASE_FEATURES,
        "categorical": categorical,
        "numeric": numeric,
        "target": "disease_risk",
        "risk_levels": RISK_LEVELS,
        "feature_importances_top": [{"feature": n, "importance": v} for n, v in top],
        "disclaimer": "Disease RISK model. Does not diagnose a biological disease.",
    }

    joblib.dump(pipe, MODELS / "disease_model.joblib")
    (MODELS / "disease_metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    (MODELS / "disease_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(json.dumps({k: metrics[k] for k in ["accuracy", "f1_weighted", "roc_auc_weighted_ovr"]}, indent=2))
    return metrics


if __name__ == "__main__":
    train()
