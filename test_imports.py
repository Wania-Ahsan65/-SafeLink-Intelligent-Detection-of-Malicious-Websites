"""
Test Imports - Verify all imports work correctly
"""

import sys
import os

# Change to script directory
os.chdir(os.path.dirname(os.path.abspath(__file__)))

print("="*70)
print("Testing Imports")
print("="*70)

print("\n1. Testing config import...")
try:
    from config import *
    print("   ✅ config imported successfully")
except Exception as e:
    print(f"   ❌ Error importing config: {e}")
    sys.exit(1)

print("\n2. Testing src.utils import...")
try:
    from src.utils import setup_logger
    print("   ✅ src.utils imported successfully")
except Exception as e:
    print(f"   ❌ Error importing src.utils: {e}")
    sys.exit(1)

print("\n3. Testing src.data_preprocessing import...")
try:
    from src.data_preprocessing import DataPreprocessor
    print("   ✅ src.data_preprocessing imported successfully")
except Exception as e:
    print(f"   ❌ Error importing src.data_preprocessing: {e}")
    sys.exit(1)

print("\n4. Testing src.feature_engineering import...")
try:
    from src.feature_engineering import URLFeatureExtractor
    print("   ✅ src.feature_engineering imported successfully")
except Exception as e:
    print(f"   ❌ Error importing src.feature_engineering: {e}")
    sys.exit(1)

print("\n5. Testing src.model_training import...")
try:
    from src.model_training import PhishingDetectionModel
    print("   ✅ src.model_training imported successfully")
except Exception as e:
    print(f"   ❌ Error importing src.model_training: {e}")
    sys.exit(1)

print("\n" + "="*70)
print("✅ All imports working correctly!")
print("="*70)
print("\nYou can now run:")
print("  python run_pipeline.py")
print("  python load_data.py")
print("  python app/flask_app.py")
print("="*70)