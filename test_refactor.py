import sys
import os
sys.path.append(os.getcwd())

from src.utils import validate_url, normalize_url
from src.feature_engineering import URLFeatureExtractor

def test_validation():
    print("\nTesting URL Validation...")
    
    # Test cases
    test_urls = [
        ("google.com", True),  # Should be valid now (auto-prepend http)
        ("http://google.com", True),
        ("https://google.com", True),
        ("invalid-url", False),
        ("", False)
    ]
    
    all_passed = True
    for url, expected in test_urls:
        result = validate_url(url)
        status = "✅" if result == expected else "❌"
        print(f"{status} URL: '{url}' -> Valid: {result} (Expected: {expected})")
        if result != expected:
            all_passed = False
            
    return all_passed

def test_feature_extraction():
    print("\nTesting Feature Extraction...")
    
    extractor = URLFeatureExtractor()
    url = "google.com" # Should work with normalization
    
    features = extractor.extract_all_features(url)
    
    if features:
        print("✅ Features extracted successfully")
        
        # Check for advanced features
        advanced_keys = ['digit_ratio', 'special_char_ratio', 'domain_url_ratio']
        missing_keys = [k for k in advanced_keys if k not in features]
        
        if not missing_keys:
            print("✅ Advanced features present")
            print(f"   digit_ratio: {features.get('digit_ratio', 'N/A')}")
            return True
        else:
            print(f"❌ Missing advanced features: {missing_keys}")
            return False
    else:
        print("❌ Failed to extract features")
        return False

if __name__ == "__main__":
    print("="*50)
    print("VERIFICATION SCRIPT")
    print("="*50)
    
    v_passed = test_validation()
    f_passed = test_feature_extraction()
    
    print("\n" + "="*50)
    if v_passed and f_passed:
        print("✅ ALL TESTS PASSED")
    else:
        print("❌ SOME TESTS FAILED")
    print("="*50)
