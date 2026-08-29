from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from ml.catalog import DISEASE_FEATURES, IRRIGATION_FEATURES, YIELD_FEATURES


def dataset_paths() -> tuple[Path, Path]:
    backend = Path(__file__).resolve().parents[2]
    project_root = backend.parent
    primary = project_root / "data" / "synthetic_cropguard_dataset.csv"
    secondary = backend / "ml" / "data" / "synthetic_cropguard_dataset.csv"
    return primary, secondary


def load_dataset() -> pd.DataFrame:
    primary, secondary = dataset_paths()
    if primary.exists():
        return pd.read_csv(primary)
    if secondary.exists():
        return pd.read_csv(secondary)
    raise FileNotFoundError(
        "Synthetic dataset not found. Run: python -m ml.training.generate_dataset"
    )


def make_classifier(categorical: list[str], numeric: list[str]) -> Pipeline:
    pre = ColumnTransformer(
        transformers=[
            ("cat", OneHotEncoder(handle_unknown="ignore"), categorical),
            ("num", "passthrough", numeric),
        ]
    )
    model = RandomForestClassifier(
        n_estimators=180,
        max_depth=14,
        min_samples_leaf=4,
        random_state=42,
        n_jobs=1,
        class_weight="balanced_subsample",
    )
    return Pipeline([("prep", pre), ("model", model)])


def make_regressor(categorical: list[str], numeric: list[str]) -> Pipeline:
    pre = ColumnTransformer(
        transformers=[
            ("cat", OneHotEncoder(handle_unknown="ignore"), categorical),
            ("num", "passthrough", numeric),
        ]
    )
    model = RandomForestRegressor(
        n_estimators=180,
        max_depth=14,
        min_samples_leaf=4,
        random_state=42,
        n_jobs=1,
    )
    return Pipeline([("prep", pre), ("model", model)])


def split_xy(df: pd.DataFrame, features: list[str], target: str):
    X = df[features].copy()
    y = df[target].copy()
    return X, y


def numeric_of(features: list[str], categorical: list[str]) -> list[str]:
    return [f for f in features if f not in categorical]


def disease_xy(df: pd.DataFrame):
    return split_xy(df, DISEASE_FEATURES, "disease_risk")


def irrigation_xy(df: pd.DataFrame):
    work = df.copy()
    if "evapotranspiration" not in work.columns:
        work["evapotranspiration"] = (
            work["temperature"] * 0.18 + work["wind_speed"] * 0.35 - work["humidity"] * 0.02
        ).clip(1, 18)
    return split_xy(work, IRRIGATION_FEATURES, "irrigation_required_mm")


def yield_xy(df: pd.DataFrame):
    return split_xy(df, YIELD_FEATURES, "yield_tons_per_hectare")


def set_seed(seed: int = 42) -> np.random.Generator:
    return np.random.default_rng(seed)
