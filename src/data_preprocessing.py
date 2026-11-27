"""
Data Preprocessing Module
Handles data loading, cleaning, and preparation
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
import sys
import os

# Add parent directory to path to import config
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from config import *
from src.utils import setup_logger, save_model

logger = setup_logger(__name__)


class DataPreprocessor:
    """Class to handle all data preprocessing tasks"""
    
    def __init__(self):
        self.scaler = StandardScaler()
        self.feature_columns = None
        self.target_column = 'CLASS_LABEL'  # Updated for actual dataset
        
    def load_data(self, filepath):
        """Load dataset from CSV file"""
        try:
            df = pd.read_csv(filepath)
            logger.info(f"Dataset loaded successfully. Shape: {df.shape}")
            return df
        except Exception as e:
            logger.error(f"Error loading dataset: {str(e)}")
            return None
    
    def explore_data(self, df):
        """Perform basic data exploration"""
        print("\n" + "="*70)
        print(f"{'DATASET EXPLORATION':^70}")
        print("="*70)
        
        print(f"\nDataset Shape: {df.shape}")
        print(f"Number of Features: {df.shape[1] - 1}")
        print(f"Number of Samples: {df.shape[0]}")
        
        print("\n" + "-"*70)
        print("First Few Rows:")
        print("-"*70)
        print(df.head())
        
        print("\n" + "-"*70)
        print("Dataset Info:")
        print("-"*70)
        print(df.info())
        
        print("\n" + "-"*70)
        print("Statistical Summary:")
        print("-"*70)
        print(df.describe())
        
        print("\n" + "-"*70)
        print("Missing Values:")
        print("-"*70)
        missing = df.isnull().sum()
        print(missing[missing > 0] if missing.sum() > 0 else "No missing values found!")
        
        if self.target_column in df.columns:
            print("\n" + "-"*70)
            print("Class Distribution:")
            print("-"*70)
            print(df[self.target_column].value_counts())
            print(f"\nClass Balance: {df[self.target_column].value_counts(normalize=True)}")
        
        print("="*70 + "\n")
        
    def handle_missing_values(self, df):
        """Handle missing values in the dataset"""
        logger.info("Handling missing values...")
        
        # Check for missing values
        missing_count = df.isnull().sum().sum()
        
        if missing_count == 0:
            logger.info("No missing values found.")
            return df
        
        logger.info(f"Found {missing_count} missing values")
        
        # Fill numeric columns with median
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            if df[col].isnull().sum() > 0:
                df[col].fillna(df[col].median(), inplace=True)
        
        # Fill categorical columns with mode
        categorical_cols = df.select_dtypes(include=['object']).columns
        for col in categorical_cols:
            if df[col].isnull().sum() > 0:
                df[col].fillna(df[col].mode()[0], inplace=True)
        
        logger.info("Missing values handled successfully")
        return df
    
    def remove_duplicates(self, df):
        """Remove duplicate rows"""
        initial_shape = df.shape[0]
        df = df.drop_duplicates()
        removed = initial_shape - df.shape[0]
        
        if removed > 0:
            logger.info(f"Removed {removed} duplicate rows")
        else:
            logger.info("No duplicate rows found")
        
        return df
    
    def encode_target(self, df):
        """Encode target variable if necessary"""
        if self.target_column in df.columns:
            # Check unique values
            unique_vals = df[self.target_column].unique()
            logger.info(f"Target unique values: {unique_vals}")
            
            # If target is string/object, convert to numeric
            if df[self.target_column].dtype == 'object':
                logger.info("Encoding target variable...")
                # Assuming 'phishing' or 1 for phishing, 'legitimate' or 0 for legitimate
                df[self.target_column] = df[self.target_column].map({
                    'phishing': 1, 'legitimate': 0,
                    'Phishing': 1, 'Legitimate': 0,
                    1: 1, 0: 0
                })
            
            # If values are -1 and 1, convert -1 to 0
            if -1 in unique_vals:
                logger.info("Converting -1 to 0 for binary classification")
                df[self.target_column] = df[self.target_column].replace(-1, 0)
        
        return df
    
    def split_data(self, df, test_size=TEST_SIZE, random_state=RANDOM_STATE):
        """Split data into train and test sets"""
        logger.info(f"Splitting data: {(1-test_size)*100:.0f}% train, {test_size*100:.0f}% test")
        
        # Drop id column if it exists
        if 'id' in df.columns:
            df = df.drop('id', axis=1)
            logger.info("Dropped 'id' column")
        
        # Separate features and target
        X = df.drop(columns=[self.target_column])
        y = df[self.target_column]
        
        self.feature_columns = X.columns.tolist()
        
        # Split the data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state, stratify=y
        )
        
        logger.info(f"Training set size: {X_train.shape[0]}")
        logger.info(f"Test set size: {X_test.shape[0]}")
        
        return X_train, X_test, y_train, y_test
    
    def scale_features(self, X_train, X_test):
        """Scale features using StandardScaler"""
        logger.info("Scaling features...")
        
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Convert back to DataFrame
        X_train_scaled = pd.DataFrame(X_train_scaled, columns=X_train.columns, index=X_train.index)
        X_test_scaled = pd.DataFrame(X_test_scaled, columns=X_test.columns, index=X_test.index)
        
        logger.info("Feature scaling completed")
        
        return X_train_scaled, X_test_scaled
    
    def preprocess_pipeline(self, filepath, scale=True):
        """Complete preprocessing pipeline"""
        logger.info("Starting preprocessing pipeline...")
        
        # Load data
        df = self.load_data(filepath)
        if df is None:
            return None
        
        # Explore data
        self.explore_data(df)
        
        # Handle missing values
        df = self.handle_missing_values(df)
        
        # Remove duplicates
        df = self.remove_duplicates(df)
        
        # Encode target
        df = self.encode_target(df)
        
        # Split data
        X_train, X_test, y_train, y_test = self.split_data(df)
        
        # Scale features if requested
        if scale:
            X_train, X_test = self.scale_features(X_train, X_test)
            # Save scaler
            save_model(self.scaler, SCALER_PATH)
        
        logger.info("Preprocessing pipeline completed successfully")
        
        return X_train, X_test, y_train, y_test
    
    def save_processed_data(self, X_train, X_test, y_train, y_test, filepath):
        """Save processed data to CSV"""
        try:
            # Combine train and test data
            train_data = pd.concat([X_train, y_train], axis=1)
            test_data = pd.concat([X_test, y_test], axis=1)
            
            train_data['split'] = 'train'
            test_data['split'] = 'test'
            
            processed_data = pd.concat([train_data, test_data], axis=0)
            processed_data.to_csv(filepath, index=False)
            
            logger.info(f"Processed data saved to {filepath}")
            return True
        except Exception as e:
            logger.error(f"Error saving processed data: {str(e)}")
            return False


def main():
    """Main function to run preprocessing"""
    preprocessor = DataPreprocessor()
    
    # Run preprocessing pipeline
    result = preprocessor.preprocess_pipeline(DATASET_PATH, scale=True)
    
    if result:
        X_train, X_test, y_train, y_test = result
        
        # Save processed data
        preprocessor.save_processed_data(X_train, X_test, y_train, y_test, PROCESSED_DATA_PATH)
        
        print("\n✅ Data preprocessing completed successfully!")
        print(f"📁 Processed data saved to: {PROCESSED_DATA_PATH}")
        print(f"📁 Scaler saved to: {SCALER_PATH}")
    else:
        print("\n❌ Data preprocessing failed!")


if __name__ == "__main__":
    main()