"""
Utility Functions for SafeLink Project
"""

import re
import logging
import joblib
from urllib.parse import urlparse
import pandas as pd
import numpy as np
import sys
import os

# Add parent directory to path to import config
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from config import LOG_FORMAT, LOG_LEVEL

# Setup logging
logging.basicConfig(format=LOG_FORMAT, level=LOG_LEVEL)
logger = logging.getLogger(__name__)


def setup_logger(name):
    """Create and configure a logger"""
    logger = logging.getLogger(name)
    logger.setLevel(LOG_LEVEL)
    return logger


def save_model(model, filepath):
    """Save trained model to disk"""
    try:
        joblib.dump(model, filepath)
        logger.info(f"Model saved successfully to {filepath}")
        return True
    except Exception as e:
        logger.error(f"Error saving model: {str(e)}")
        return False


def load_model(filepath):
    """Load trained model from disk"""
    try:
        model = joblib.load(filepath)
        logger.info(f"Model loaded successfully from {filepath}")
        return model
    except Exception as e:
        logger.error(f"Error loading model: {str(e)}")
        return None


def has_ip_address(url):
    """Check if URL contains an IP address"""
    ip_pattern = re.compile(
        r'(([0-9]|[1-9][0-9]|1[0-9]{2}|2[0-4][0-9]|25[0-5])\.){3}'
        r'([0-9]|[1-9][0-9]|1[0-9]{2}|2[0-4][0-9]|25[0-5])'
    )
    return 1 if ip_pattern.search(url) else 0


def extract_domain(url):
    """Extract domain from URL"""
    try:
        parsed = urlparse(url)
        domain = parsed.netloc if parsed.netloc else parsed.path.split('/')[0]
        return domain
    except:
        return ""


def count_special_chars(url):
    """Count various special characters in URL"""
    counts = {
        'dots': url.count('.'),
        'hyphens': url.count('-'),
        'underscores': url.count('_'),
        'slashes': url.count('/'),
        'question_marks': url.count('?'),
        'equals': url.count('='),
        'at': url.count('@'),
        'ampersands': url.count('&'),
        'exclamations': url.count('!'),
        'spaces': url.count(' '),
        'tildes': url.count('~'),
        'commas': url.count(','),
        'plus': url.count('+'),
        'asterisks': url.count('*'),
        'hashtags': url.count('#'),
        'dollars': url.count('$'),
        'percents': url.count('%')
    }
    return counts


def get_url_metrics(url):
    """Get comprehensive URL metrics"""
    try:
        parsed = urlparse(url)
        
        metrics = {
            'url_length': len(url),
            'domain_length': len(parsed.netloc),
            'path_length': len(parsed.path),
            'has_https': 1 if parsed.scheme == 'https' else 0,
            'has_ip_address': has_ip_address(url),
            'num_digits': sum(c.isdigit() for c in url)
        }
        
        # Add special character counts
        special_counts = count_special_chars(url)
        for key, value in special_counts.items():
            metrics[f'num_{key}'] = value
        
        # Count URL parameters
        metrics['num_params'] = len(parsed.query.split('&')) if parsed.query else 0
        
        return metrics
    except Exception as e:
        logger.error(f"Error extracting URL metrics: {str(e)}")
        return None


def print_model_metrics(metrics_dict):
    """Pretty print model evaluation metrics"""
    print("\n" + "="*60)
    print(f"{'Model Performance Metrics':^60}")
    print("="*60)
    for metric, value in metrics_dict.items():
        print(f"{metric:.<40} {value:.4f}")
    print("="*60 + "\n")


def display_feature_importance(feature_names, importances, top_n=15):
    """Display top N important features"""
    indices = np.argsort(importances)[::-1][:top_n]
    
    print("\n" + "="*60)
    print(f"{'Top Feature Importances':^60}")
    print("="*60)
    for i, idx in enumerate(indices, 1):
        print(f"{i:2d}. {feature_names[idx]:.<40} {importances[idx]:.4f}")
    print("="*60 + "\n")


def validate_url(url):
    """Validate if the input is a proper URL"""
    url_pattern = re.compile(
        r'^(?:http|ftp)s?://'  # http:// or https://
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+(?:[A-Z]{2,6}\.?|[A-Z0-9-]{2,}\.?)|'  # domain
        r'localhost|'  # localhost
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # or IP
        r'(?::\d+)?'  # optional port
        r'(?:/?|[/?]\S+)$', re.IGNORECASE)
    return re.match(url_pattern, url) is not None