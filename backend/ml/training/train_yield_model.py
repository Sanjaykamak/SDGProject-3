"""Train RandomForestRegressor for crop yield prediction."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

from ml.catalog import YIELD_FEATURES
from ml.training.common import load_dataset, make_regressor, numeric_of, yield_xy


MODELS = Path(__file__).resolve().parents[1] / "models"


def train() -> dict:
    MODELS.mkdir(parents=True, exist_ok=True)
    df = load_dataset()
    X, y = yield_xy(df)
    mask = X.notna().all(axis=1) & y.notna()
    X, y = X.loc[mask], y.loc[mask]
    categorical = ["crop"]
    numeric = numeric_of(YIELD_FEATURES, categorical)
    pipe = make_regressor(categorical, numeric)

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    pipe.fit(X_train, y_train)
    pred = pipe.predict(X_test)
    mae = float(mean_absolute_error(y_test, pred))
    rmse = float(np.sqrt(mean_squared_error(y_test, pred)))
    r2 = float(r2_score(y_test, pred))

    residuals = np.abs(y_test.to_numpy() - pred)
    residual_p80 = float(np.percentile(residuals, 80))

    metrics = {
        "task": "yield_regression",
        "algorithm": "RandomForestRegressor",
        "unit": "tonnes_per_hectare",
        "n_samples": int(len(X)),
        "n_train": int(len(X_train)),
        "n_test": int(len(X_test)),
        "mae": mae,
        "rmse": rmse,
        "r2": r2,
        "residual_p80": residual_p80,
        "range_method": (
            "Expected range is predicted yield ± 80th-percentile absolute residual "
            "from the held-out synthetic test set (not a statistical confidence interval)."
        ),
        "evaluation_note": "Evaluation performed on synthetic demonstration data.",
        "trained_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }

    importances = pipe.named_steps["model"].feature_importances_
    feat_names = pipe.named_steps["prep"].get_feature_names_out()
    top = sorted(zip(feat_names.tolist(), importances.tolist()), key=lambda x: x[1], reverse=True)[:20]
    metadata = {
        "name": "yield_model",
        "features": YIELD_FEATURES,
        "categorical": categorical,
        "numeric": numeric,
        "target": "yield_tons_per_hectare",
        "residual_p80": residual_p80,
        "feature_importances_top": [{"feature": n, "importance": v} for n, v in top],
        "disclaimer": "Predicted yield on synthetic demonstration data. Not a field-validated forecast.",
    }
    joblib.dump(pipe, MODELS / "yield_model.joblib")
    (MODELS / "yield_metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    (MODELS / "yield_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(json.dumps({"mae": mae, "rmse": rmse, "r2": r2, "residual_p80": residual_p80}, indent=2))
    return metrics


if __name__ == "__main__":
    train()
