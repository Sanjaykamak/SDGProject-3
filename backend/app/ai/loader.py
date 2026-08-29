from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

import joblib

from app.config.settings import MODELS_DIR


def _load_json(path: Path) -> dict:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


@lru_cache(maxsize=8)
def load_model(name: str):
    path = MODELS_DIR / f"{name}.joblib"
    if not path.exists():
        raise FileNotFoundError(f"Model not found: {path}")
    pipe = joblib.load(path)
    if hasattr(pipe, "named_steps") and "model" in pipe.named_steps:
        pipe.named_steps["model"].n_jobs = 1
    return pipe


def load_metrics(name: str) -> dict:
    return _load_json(MODELS_DIR / f"{name}_metrics.json")


def load_metadata(name: str) -> dict:
    return _load_json(MODELS_DIR / f"{name}_metadata.json")


def models_ready() -> bool:
    return all(
        (MODELS_DIR / f"{n}.joblib").exists()
        for n in ("disease_model", "irrigation_model", "yield_model")
    )


def clear_model_cache() -> None:
    load_model.cache_clear()
