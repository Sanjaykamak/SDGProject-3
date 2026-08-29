"""Train RandomForestRegressor for irrigation requirement prediction."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

from ml.catalog import IRRIGATION_FEATURES
from ml.training.common import irrigation_xy, load_dataset, make_regressor, numeric_of


MODELS = Path(__file__).resolve().parents[1] / "models"


def train() -> dict:
    MODELS.mkdir(parents=True, exist_ok=True)
    df = load_dataset()
    X, y = irrigation_xy(df)
    mask = X.notna().all(axis=1) & y.notna()
    X, y = X.loc[mask], y.loc[mask]
    categorical = ["crop", "soil_type"]
    numeric = numeric_of(IRRIGATION_FEATURES, categorical)
    pipe = make_regressor(categorical, numeric)

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    pipe.fit(X_train, y_train)
    pred = pipe.predict(X_test)
    mae = float(mean_absolute_error(y_test, pred))
    rmse = float(np.sqrt(mean_squared_error(y_test, pred)))
    r2 = float(r2_score(y_test, pred))

    metrics = {
        "task": "irrigation_requirement_regression",
        "algorithm": "RandomForestRegressor",
        "unit": "mm",
        "n_samples": int(len(X)),
        "n_train": int(len(X_train)),
        "n_test": int(len(X_test)),
        "mae": mae,
        "rmse": rmse,
        "r2": r2,
        "evaluation_note": "Evaluation performed on synthetic demonstration data.",
        "trained_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }

    importances = pipe.named_steps["model"].feature_importances_
    feat_names = pipe.named_steps["prep"].get_feature_names_out()
    top = sorted(zip(feat_names.tolist(), importances.tolist()), key=lambda x: x[1], reverse=True)[:20]
    metadata = {
        "name": "irrigation_model",
        "features": IRRIGATION_FEATURES,
        "categorical": categorical,
        "numeric": numeric,
        "target": "irrigation_required_mm",
        "feature_importances_top": [{"feature": n, "importance": v} for n, v in top],
        "disclaimer": "Model-based irrigation estimate. Does not replace agronomic advice.",
    }
    joblib.dump(pipe, MODELS / "irrigation_model.joblib")
    (MODELS / "irrigation_metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    (MODELS / "irrigation_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(json.dumps({"mae": mae, "rmse": rmse, "r2": r2}, indent=2))
    return metrics


if __name__ == "__main__":
    train()
