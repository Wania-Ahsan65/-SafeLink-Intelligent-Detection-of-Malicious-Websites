# SafeLink: Intelligent Detection of Malicious Websites

A machine learning-based phishing detection system that classifies websites as legitimate or phishing using 48 URL and HTML-based features.

## Dataset
- **Source:** [Kaggle Phishing Dataset](https://www.kaggle.com/datasets/shashwatwork/phishing-dataset-for-machine-learning)
- **Size:** 10,000 records, 48 features + label
- **Classes:** Legitimate / Phishing (balanced, 5,000 each)

## Features
48 URL and page-based features including URL length, number of dots/dashes, presence of IP address, HTTPS, subdomain level, sensitive words, external hyperlinks, iframe usage, and more.

## Models & Results

Evaluated on a held-out test set of 2,000 samples (80/20 stratified split, seed 42).

| Model | Accuracy | Precision | Recall | F1 |
|---|---|---|---|---|
| Random Forest | **98.50%** | 98.50% | 98.50% | 0.985 |
| XGBoost (saved model) | 98.45% | 98.31% | 98.60% | 0.9845 |
| Decision Tree | 96.40% | 96.22% | 96.60% | 0.964 |
| Logistic Regression | 95.20% | 94.49% | 96.00% | 0.952 |

Random Forest and XGBoost are effectively tied (30 vs 31 errors out of 2,000). The saved `models/best_model.pkl` is the XGBoost model (ROC-AUC 0.9987).

## Project Structure
```
├── data/                  # Dataset (raw + processed)
├── src/                   # Preprocessing, feature engineering, training
├── models/                # Saved models + visualizations
├── notebooks/             # EDA & results notebook
├── docs/                  # Architecture and security analysis
├── streamlit_dashboard.py # Analytics dashboard
├── batch_predict.py       # Batch URL prediction
├── verify_results.py      # Recomputes the saved model's test metrics
├── config.py              # Settings
└── requirements.txt       # Dependencies
```

## Usage
```bash
pip install -r requirements.txt
python src/data_preprocessing.py        # Preprocess data
python src/model_training.py            # Train and evaluate models
streamlit run streamlit_dashboard.py    # Dashboard
```

Tip: if the pinned versions in `requirements.txt` do not install (Python 3.12 or newer), run `pip install pandas numpy scikit-learn xgboost matplotlib seaborn joblib plotly streamlit`.

## Documentation
- [Architecture](docs/ARCHITECTURE.md): design, modules and data flow
- [Security analysis](docs/SECURITY_ANALYSIS.md): results, findings and lessons learned

## Tech Stack
Python, scikit-learn, XGBoost, pandas, Plotly, Streamlit
