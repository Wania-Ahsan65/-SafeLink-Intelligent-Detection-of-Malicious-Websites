# SafeLink: Project Architecture

## 1. Purpose

SafeLink is an offline, batch-oriented machine-learning pipeline that learns to separate phishing websites from legitimate ones. It covers the full ML lifecycle: data loading, cleaning, splitting, scaling, training multiple models, evaluation, model persistence, and an interactive dashboard for inspection.

## 2. High-level view

```mermaid
flowchart LR
    A[data/phishing_dataset.csv<br/>10,000 rows, 48 features] --> B[src/data_preprocessing.py<br/>clean, encode, split, scale]
    B --> C[(data/processed_data.csv)]
    B --> D[(models/scaler.pkl)]
    C --> E[src/model_training.py<br/>train + evaluate 4 models]
    E --> F[(models/best_model.pkl)]
    E --> G[models/*.png<br/>confusion matrices, ROC, importance]
    C --> H[streamlit_dashboard.py]
    F --> H
    D --> H
    F --> I[batch_predict.py]
    D --> I
```

The system has no server component and no database. All state lives in files: CSVs in `data/`, serialized objects and plots in `models/`.

## 3. Components

| Component | File | Responsibility |
| --- | --- | --- |
| Configuration | `config.py` | Paths, model hyperparameters, split size (`TEST_SIZE = 0.2`), `RANDOM_STATE = 42`, logging format |
| Utilities | `src/utils.py` | Logger setup, `save_model` / `load_model` (joblib), URL helpers (`get_url_metrics`, `validate_url`), pretty printers |
| Preprocessing | `src/data_preprocessing.py` | `DataPreprocessor`: load, explore, handle missing values, drop duplicates, encode target, split, scale, save |
| Feature engineering | `src/feature_engineering.py` | `URLFeatureExtractor`: derives 24 URL-string features and 9 engineered ratios/flags from a raw URL |
| Feature documentation | `src/feature_descriptions.py` | Plain-language descriptions of the dataset features, used by the dashboard |
| Training | `src/model_training.py` | `PhishingDetectionModel`: initialize, train, evaluate, compare, plot, save best model |
| Orchestration | `run_pipeline.py`, `load_data.py` | Run preprocessing then training |
| Inference | `batch_predict.py` | Loads model and scaler and predicts for a list of URLs |
| Presentation | `streamlit_dashboard.py` | Five-page dashboard (Home, Test Samples, Feature Explorer, Dataset Analysis, Model Performance) |
| Analysis | `notebooks/SafeLink_EDA_and_Results.ipynb` | Exploratory analysis and result plots |

## 4. Data flow

### 4.1 Input data

`data/phishing_dataset.csv`: 10,000 rows and 50 columns (`id`, 48 features, `CLASS_LABEL`). Classes are balanced at 5,000 / 5,000 and there are no missing values. Features fall into three groups:

- **URL and hostname structure:** `UrlLength`, `NumDots`, `NumDash`, `SubdomainLevel`, `PathLevel`, `IpAddress`, `AtSymbol`, `NoHttps`, `HostnameLength`, `QueryLength`, ...
- **Page content (needs the HTML):** `PctExtHyperlinks`, `PctExtResourceUrls`, `InsecureForms`, `ExtFormAction`, `IframeOrFrame`, `MissingTitle`, `RightClickDisabled`, `PopUpWindow`, `SubmitInfoToEmail`, ...
- **Derived flags with an `RT` suffix:** `SubdomainLevelRT`, `UrlLengthRT`, `PctExtResourceUrlsRT`, ...

### 4.2 Preprocessing (`DataPreprocessor.preprocess_pipeline`)

1. Load the CSV.
2. Print an exploration summary.
3. Fill missing values (median for numeric, mode for categorical). Nothing to fill for this dataset.
4. Drop duplicate rows.
5. Encode the target to 0/1 (handles string labels and -1/1 labels).
6. Drop the `id` column.
7. Stratified 80/20 split (`train_test_split`, `random_state=42`): 8,000 training and 2,000 test rows.
8. `StandardScaler` fitted on the training set only, then applied to the test set (no test-set statistics leak into scaling).
9. Save the scaler to `models/scaler.pkl` and both splits to `data/processed_data.csv` with a `split` column.

### 4.3 Training and evaluation (`PhishingDetectionModel`)

Four classifiers are trained on the same 8,000 scaled training rows, with hyperparameters taken from `config.py`:

| Model | Key hyperparameters |
| --- | --- |
| Random Forest | 100 trees, `max_depth=20`, `min_samples_split=5`, `min_samples_leaf=2` |
| XGBoost | 100 trees, `max_depth=10`, `learning_rate=0.1` |
| Logistic Regression | `max_iter=1000` |
| Decision Tree | `max_depth=15`, `min_samples_split=5` |

Each model is evaluated on the held-out test split with accuracy, precision, recall, F1, ROC-AUC, a confusion matrix and a classification report. The **best model is the one with the highest test F1**, and it is saved to `models/best_model.pkl`. Confusion matrices, ROC curves and feature-importance plots are written to `models/`.

### 4.4 Presentation and inference

- **Dashboard:** loads `best_model.pkl`, `scaler.pkl` and `processed_data.csv`. The "Test Samples" page predicts on rows from the dataset, so it uses exactly the 48 features the model was trained on.
- **`batch_predict.py`:** extracts URL-string features from raw URLs. See section 6 for why this does not currently match the trained model.

## 5. Design decisions

- **File-based persistence (joblib):** simple and sufficient for a single-user academic project. The trade-off is that `.pkl` files must be treated as trusted code (see SECURITY_ANALYSIS.md).
- **Multiple models behind one interface:** all four models share `fit` / `predict` / `predict_proba`, so adding a model means adding one entry to `config.MODELS` and `initialize_models`.
- **Central configuration:** paths and hyperparameters live in `config.py`, so experiments do not require touching module code.
- **Fixed random seed:** `RANDOM_STATE = 42` makes the split and tree models reproducible.
- **Stratified split:** keeps the class ratio identical in train and test.
- **Scaling with a saved scaler:** the same transformation can be applied at inference time. Tree models do not need scaling, but Logistic Regression does.

## 6. Known architectural gaps

| Gap | Where | Effect |
| --- | --- | --- |
| Training features (48, from the Kaggle dataset) differ from inference features (33, from `URLFeatureExtractor`) | `batch_predict.py`, unused `predict_url` in the dashboard | Raw-URL prediction raises a feature-name mismatch error. Only dataset rows can be scored today |
| Flask is listed in `requirements.txt` and `config.py`, and referenced by `run_pipeline.py`, `quick_start.py` and `test_imports.py`, but `app/flask_app.py` is not in the repository | Entry-point scripts | No web API exists |
| `quick_start.py` generates a synthetic sample dataset but then preprocesses the real dataset anyway | `quick_start.py` | Misleading flow; use the two commands in the README instead |
| Duplicate removal runs while the unique `id` column is still present | `DataPreprocessor.preprocess_pipeline` | No duplicates are ever removed (419 exist) |
| Cross-validation is implemented (`cross_validate_model`, `CV_FOLDS = 5`) but not called by `main()`; `VALIDATION_SIZE` is defined but unused | `model_training.py`, `config.py` | Model selection happens on the test set |

## 7. Suggested evolution

1. Train a **URL-only model** (features computable from the URL string) so that raw URLs can be scored, and keep the 48-feature model as the research baseline.
2. Move deduplication after dropping `id` and select the model with cross-validation or a validation split.
3. Add a small API (for example Flask or FastAPI) that wraps the URL-only model, with input validation and no page fetching.
4. Version the model files (hash or tag) and record the library versions used to produce them.
