"""Train all three AI CropGuard models."""

from ml.training.train_disease_model import train as train_disease
from ml.training.train_irrigation_model import train as train_irrigation
from ml.training.train_yield_model import train as train_yield


def main() -> None:
    print("Training disease-risk model...")
    train_disease()
    print("Training irrigation model...")
    train_irrigation()
    print("Training yield model...")
    train_yield()
    print("All models saved under backend/ml/models/")


if __name__ == "__main__":
    main()
