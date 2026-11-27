"""
Feature Engineering Module
Extracts features from URLs for phishing detection
"""

import re
import pandas as pd
import numpy as np
from urllib.parse import urlparse
import sys
import os

# Add parent directory to path to import config
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.utils import setup_logger, get_url_metrics

logger = setup_logger(__name__)


class URLFeatureExtractor:
    """Extract features from URLs"""
    
    def __init__(self):
        self.feature_names = []
    
    def extract_url_features(self, url):
        """Extract comprehensive URL features"""
        try:
            features = get_url_metrics(url)
            return features
        except Exception as e:
            logger.error(f"Error extracting features from URL: {str(e)}")
            return None
    
    def extract_features_from_dataframe(self, df, url_column='url'):
        """Extract features from a DataFrame containing URLs"""
        logger.info(f"Extracting features from {len(df)} URLs...")
        
        features_list = []
        
        for idx, url in enumerate(df[url_column]):
            if idx % 1000 == 0:
                logger.info(f"Processed {idx}/{len(df)} URLs...")
            
            features = self.extract_url_features(url)
            if features:
                features_list.append(features)
            else:
                # If extraction fails, add default values
                features_list.append({key: 0 for key in self.feature_names})
        
        # Convert to DataFrame
        features_df = pd.DataFrame(features_list)
        
        # Store feature names
        self.feature_names = features_df.columns.tolist()
        
        logger.info(f"Feature extraction completed. Extracted {len(self.feature_names)} features")
        
        return features_df
    
    def add_advanced_features(self, df):
        """Add advanced engineered features"""
        logger.info("Adding advanced features...")
        
        # Ratio features
        df['digit_ratio'] = df['num_digits'] / (df['url_length'] + 1)
        df['special_char_ratio'] = (df['num_dots'] + df['num_hyphens'] + 
                                    df['num_underscores']) / (df['url_length'] + 1)
        
        # Domain to URL ratio
        df['domain_url_ratio'] = df['domain_length'] / (df['url_length'] + 1)
        
        # Path features
        df['has_long_path'] = (df['path_length'] > 50).astype(int)
        
        # Suspicious character combinations
        df['has_many_slashes'] = (df['num_slashes'] > 5).astype(int)
        df['has_many_dots'] = (df['num_dots'] > 3).astype(int)
        df['has_many_hyphens'] = (df['num_hyphens'] > 2).astype(int)
        
        # Parameter suspicious indicators
        df['has_many_params'] = (df['num_params'] > 3).astype(int)
        df['has_equals'] = (df['num_equals'] > 0).astype(int)
        
        logger.info("Advanced features added")
        
        return df
    
    def create_feature_dataset(self, df, url_column='url', label_column='label'):
        """Create complete feature dataset from raw URLs"""
        logger.info("Creating feature dataset...")
        
        # Extract base features
        features_df = self.extract_features_from_dataframe(df, url_column)
        
        # Add advanced features
        features_df = self.add_advanced_features(features_df)
        
        # Add label if present
        if label_column in df.columns:
            features_df[label_column] = df[label_column].values
        
        logger.info(f"Feature dataset created with shape: {features_df.shape}")
        
        return features_df


def create_sample_dataset(n_samples=1000):
    """Create a sample dataset for testing (when actual dataset is not available)"""
    logger.info(f"Creating sample dataset with {n_samples} samples...")
    
    np.random.seed(42)
    
    # Generate fake phishing URLs (simple patterns)
    phishing_urls = []
    for i in range(n_samples // 2):
        patterns = [
            f"http://{np.random.randint(100,255)}.{np.random.randint(100,255)}.{np.random.randint(1,255)}.{np.random.randint(1,255)}/login.php",
            f"http://secure-paypal-verify.com/update/account-{i}.html",
            f"https://www.paypal.com.security-check{i}.tk/signin/",
            f"http://verify-account-amazon{i}.ml/confirm.php?user={i}",
            f"https://mail-server-login.com/redirect?next=http://evil.com&id={i}"
        ]
        phishing_urls.append(np.random.choice(patterns))
    
    # Generate fake legitimate URLs
    legitimate_urls = []
    for i in range(n_samples // 2):
        patterns = [
            f"https://www.google.com/search?q=query{i}",
            f"https://github.com/user/repository{i}",
            f"https://www.amazon.com/product/{i}",
            f"https://stackoverflow.com/questions/{i}/question-title",
            f"https://www.wikipedia.org/wiki/Article_{i}"
        ]
        legitimate_urls.append(np.random.choice(patterns))
    
    # Create DataFrame
    df = pd.DataFrame({
        'url': phishing_urls + legitimate_urls,
        'label': [1] * len(phishing_urls) + [0] * len(legitimate_urls)
    })
    
    # Shuffle
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    
    logger.info("Sample dataset created successfully")
    
    return df


def main():
    """Main function for testing feature extraction"""
    # Test with sample URLs
    test_urls = [
        "https://www.google.com/search?q=test",
        "http://192.168.1.1/login.php",
        "http://secure-paypal.verify.tk/update.html",
        "https://github.com/user/repository"
    ]
    
    extractor = URLFeatureExtractor()
    
    print("\n" + "="*70)
    print(f"{'URL FEATURE EXTRACTION TEST':^70}")
    print("="*70)
    
    for url in test_urls:
        print(f"\nURL: {url}")
        print("-"*70)
        features = extractor.extract_url_features(url)
        if features:
            for key, value in features.items():
                print(f"  {key:.<30} {value}")
    
    print("="*70)
    
    # Create and save sample dataset
    sample_df = create_sample_dataset(1000)
    
    # Extract features
    feature_extractor = URLFeatureExtractor()
    features_df = feature_extractor.create_feature_dataset(sample_df)
    
    # Save sample dataset
    from config import DATA_DIR
    sample_path = DATA_DIR / "sample_dataset.csv"
    features_df.to_csv(sample_path, index=False)
    
    print(f"\n✅ Sample dataset created and saved to: {sample_path}")
    print(f"📊 Dataset shape: {features_df.shape}")
    print(f"📋 Features extracted: {len(feature_extractor.feature_names)}")


if __name__ == "__main__":
    main()