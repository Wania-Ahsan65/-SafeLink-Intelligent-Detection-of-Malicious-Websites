"""
SafeLink - Phishing Detection System
Source Package
"""

__version__ = "1.0.0"
__author__ = "FAST-NUCES Team"

from .utils import *
from .data_preprocessing import DataPreprocessor
from .feature_engineering import URLFeatureExtractor
from .model_training import PhishingDetectionModel