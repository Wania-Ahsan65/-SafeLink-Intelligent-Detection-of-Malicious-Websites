# SafeLink: Intelligent Detection of Malicious Websites

A machine learning-based phishing detection system that classifies URLs as legitimate or phishing using 48 URL and HTML-based features.

## Dataset
- **Source:** Kaggle Phishing Dataset
- **Size:** 10,000 records, 48 features + label
- **Classes:** Legitimate / Phishing (balanced)

## Features
48 URL-based features including URL length, number of dots/dashes, presence of IP address, HTTPS, subdomain level, sensitive words, external hyperlinks, iframe usage, and more.

## Models & Results

| Model | Accuracy |
|---|---|
| Random Forest | **98%** |
| XGBoost | ~97% |
| Logistic Regression | ~93% |
| Decision Tree | ~95% |

## Project Structure
```
├── data/                  # Dataset (raw + processed)
├── src/                   # Preprocessing, feature engineering, training
├── models/                # Saved models + visualizations
├── notebooks/             # EDA & results notebook
├── streamlit_dashboard.py # Analytics dashboard
├── batch_predict.py       # Batch URL prediction
├── config.py              # Settings
└── requirements.txt       # Dependencies
```

## Usage
```bash
pip install -r requirements.txt
python quick_start.py           # Full pipeline
streamlit run streamlit_dashboard.py  # Dashboard
```

## Tech Stack
Python, scikit-learn, XGBoost, pandas, Streamlit, Flask