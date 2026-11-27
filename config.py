"""
SafeLink Configuration File
Contains all project settings and hyperparameters
"""

import os
from pathlib import Path

# Project Paths
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
MODEL_DIR = BASE_DIR / "models"
NOTEBOOK_DIR = BASE_DIR / "notebooks"

# Create directories if they don't exist
DATA_DIR.mkdir(exist_ok=True)
MODEL_DIR.mkdir(exist_ok=True)
NOTEBOOK_DIR.mkdir(exist_ok=True)

# Dataset Configuration
DATASET_URL = "https://www.kaggle.com/datasets/shashwatwork/phishing-dataset-for-machine-learning"
DATASET_PATH = DATA_DIR / "phishing_dataset.csv"
PROCESSED_DATA_PATH = DATA_DIR / "processed_data.csv"

# Model Configuration
MODELS = {
    'random_forest': {
        'n_estimators': 100,
        'max_depth': 20,
        'min_samples_split': 5,
        'min_samples_leaf': 2,
        'random_state': 42
    },
    'xgboost': {
        'n_estimators': 100,
        'max_depth': 10,
        'learning_rate': 0.1,
        'random_state': 42
    },
    'logistic_regression': {
        'max_iter': 1000,
        'random_state': 42
    },
    'decision_tree': {
        'max_depth': 15,
        'min_samples_split': 5,
        'random_state': 42
    }
}

# Training Configuration
TEST_SIZE = 0.2
VALIDATION_SIZE = 0.1
RANDOM_STATE = 42
CV_FOLDS = 5

# Feature Engineering
URL_FEATURES = [
    'url_length',
    'num_dots',
    'num_hyphens',
    'num_underscores',
    'num_slashes',
    'num_question_marks',
    'num_equals',
    'num_at',
    'num_ampersands',
    'num_exclamations',
    'num_spaces',
    'num_tildes',
    'num_commas',
    'num_plus',
    'num_asterisks',
    'num_hashtags',
    'num_dollars',
    'num_percents',
    'has_ip_address',
    'has_https',
    'domain_length',
    'path_length',
    'num_digits',
    'num_params'
]

# Flask App Configuration
FLASK_HOST = '0.0.0.0'
FLASK_PORT = 5000
FLASK_DEBUG = True

# Model Paths
BEST_MODEL_PATH = MODEL_DIR / "best_model.pkl"
SCALER_PATH = MODEL_DIR / "scaler.pkl"

# Logging
LOG_LEVEL = "INFO"
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'