# AI models

Three independent scikit-learn models are trained on the synthetic demonstration dataset and saved with joblib under `backend/ml/models/`.

## Model 1 — crop disease risk

- Algorithm: `RandomForestClassifier`
- File: `disease_model.joblib`
- Output: risk class `LOW | MODERATE | HIGH | CRITICAL` and class probability
- Inputs: crop, crop age, temperature, humidity, rainfall, soil moisture, pH, N, P, K, pest pressure
- Wording: **estimated disease risk**, never a confirmed diagnosis

## Model 2 — irrigation requirement

- Algorithm: `RandomForestRegressor`
- File: `irrigation_model.joblib`
- Output: millimetres of irrigation
- Volume: litres = mm × 10,000 × hectares
- Level: `LOW | MODERATE | HIGH | URGENT` from the millimetre estimate

## Model 3 — yield

- Algorithm: `RandomForestRegressor`
- File: `yield_model.joblib`
- Output: tonnes per hectare
- Range method: predicted value ± 80th-percentile absolute residual on the held-out synthetic test set. This is **not** a statistical confidence interval.

## Training

```powershell
cd backend
python -m ml.training.generate_dataset
python -m ml.training.train_disease_model
python -m ml.training.train_irrigation_model
python -m ml.training.train_yield_model
```

Each script loads data, encodes categoricals with `OneHotEncoder` inside a `Pipeline`, trains, evaluates, and writes metrics JSON plus metadata JSON.

## Evaluation

Metrics are computed on a held-out 20% split of **synthetic** records.

The UI and `/api/models` must show:

> Evaluation performed on synthetic demonstration data.

Do not present these numbers as real-world agricultural accuracy.

## Explanations

Instance explanations combine crop-typical ranges with how far an input sits from those ranges. They describe associations used in the interface. They do not prove causality.
