"""
Data Loader - Works with both real dataset and sample data
"""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from config import *
from src.data_preprocessing import DataPreprocessor

def main():
    """Load and preprocess data - works with sample or real dataset"""
    print("="*70)
    print("SafeLink - Data Preprocessing")
    print("="*70)
    
    preprocessor = DataPreprocessor()
    
    # Try to load real dataset first, fall back to sample
    dataset_to_use = None
    
    if DATASET_PATH.exists():
        print(f"\n✅ Found dataset at: {DATASET_PATH}")
        dataset_to_use = DATASET_PATH
    elif (DATA_DIR / "sample_dataset.csv").exists():
        print(f"\n⚠️  Real dataset not found at: {DATASET_PATH}")
        print(f"📊 Using sample dataset instead...")
        dataset_to_use = DATA_DIR / "sample_dataset.csv"
    else:
        print(f"\n❌ No dataset found!")
        print(f"Please either:")
        print(f"  1. Download dataset and place at: {DATASET_PATH}")
        print(f"  2. Generate sample data: python src/feature_engineering.py")
        return
    
    print(f"\nProcessing: {dataset_to_use.name}")
    print("-"*70)
    
    # Run preprocessing
    result = preprocessor.preprocess_pipeline(dataset_to_use, scale=True)
    
    if result:
        X_train, X_test, y_train, y_test = result
        
        # Save processed data
        preprocessor.save_processed_data(X_train, X_test, y_train, y_test, PROCESSED_DATA_PATH)
        
        print("\n" + "="*70)
        print("✅ Data Preprocessing Completed Successfully!")
        print("="*70)
        print(f"\n📊 Dataset Statistics:")
        print(f"  Total samples: {len(X_train) + len(X_test)}")
        print(f"  Training samples: {len(X_train)}")
        print(f"  Test samples: {len(X_test)}")
        print(f"  Features: {len(X_train.columns)}")
        print(f"\n📁 Files Created:")
        print(f"  Processed data: {PROCESSED_DATA_PATH}")
        print(f"  Scaler: {SCALER_PATH}")
        print("\n🚀 Next Step:")
        print("  Run model training: python src/model_training.py")
        print("="*70)
    else:
        print("\n❌ Data preprocessing failed!")

if __name__ == "__main__":
    main()