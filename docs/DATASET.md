# Dataset

**Name:** AI CropGuard Synthetic Demonstration Dataset  
**Label:** SYNTHETIC DEMONSTRATION DATA

This dataset is generated in code (`backend/ml/training/generate_dataset.py`). It is **not**:

- Telangana government data
- Indian agriculture department data
- Real farm or farmer reports
- Real field-sensor streams
- Real disease surveys

## Size and coverage

- Target: 5,000–8,000 daily farm records
- 18 demonstration farming zones in Telangana
- Crops: Rice, Wheat, Maize, Cotton, Tomato, Chilli, Groundnut, Sugarcane

## Location list (demonstration)

Sangareddy, Medak, Nizamabad, Karimnagar, Warangal, Khammam, Nalgonda, Mahbubnagar, Siddipet, Jagtial, Suryapet, Adilabad, Vikarabad, Kamareddy, Rangareddy, Peddapalli, Mancherial, Hyderabad peri-urban.

Coordinates are illustrative map points, not surveyed field centroids.

## Relationships encoded (with noise)

- Higher humidity and wet canopies → higher disease-risk labels
- High temperature + low soil moisture → higher irrigation requirement
- Moisture near crop-typical range → healthier scores
- Extreme moisture → stress
- Adequate NPK → higher yield potential
- Severe disease pressure → lower yield
- Poor soil conditions → lower yield

Gaussian/gamma noise is added so the mapping is not perfectly deterministic.

## Files

- `data/synthetic_cropguard_dataset.csv`
- `data/dataset_metadata.json`
- copy at `backend/ml/data/synthetic_cropguard_dataset.csv`

User CSV uploads are stored separately as **USER DATA** and are not silently mixed into the training set.
