"""
Batch URL Prediction Script
Test multiple URLs at once
"""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from config import *
from src.utils import load_model
from src.feature_engineering import URLFeatureExtractor
import pandas as pd

def predict_url(url, model, scaler, extractor):
    """Predict a single URL"""
    try:
        features = extractor.extract_url_features(url)
        if not features:
            return None
        
        features_df = pd.DataFrame([features])
        
        # Add advanced features
        features_df['digit_ratio'] = features_df['num_digits'] / (features_df['url_length'] + 1)
        features_df['special_char_ratio'] = (features_df['num_dots'] + features_df['num_hyphens'] + 
                                            features_df['num_underscores']) / (features_df['url_length'] + 1)
        features_df['domain_url_ratio'] = features_df['domain_length'] / (features_df['url_length'] + 1)
        features_df['has_long_path'] = (features_df['path_length'] > 50).astype(int)
        features_df['has_many_slashes'] = (features_df['num_slashes'] > 5).astype(int)
        features_df['has_many_dots'] = (features_df['num_dots'] > 3).astype(int)
        features_df['has_many_hyphens'] = (features_df['num_hyphens'] > 2).astype(int)
        features_df['has_many_params'] = (features_df['num_params'] > 3).astype(int)
        features_df['has_equals'] = (features_df['num_equals'] > 0).astype(int)
        
        if scaler:
            features_scaled = scaler.transform(features_df)
            features_df = pd.DataFrame(features_scaled, columns=features_df.columns)
        
        prediction = model.predict(features_df)[0]
        proba = model.predict_proba(features_df)[0]
        
        return {
            'url': url,
            'prediction': 'Phishing' if prediction == 1 else 'Legitimate',
            'confidence': max(proba) * 100,
            'phishing_prob': proba[1] * 100,
            'legitimate_prob': proba[0] * 100
        }
    except Exception as e:
        return {'url': url, 'error': str(e)}

def main():
    """Main function for batch prediction"""
    print("="*70)
    print("SafeLink - Batch URL Prediction")
    print("="*70)
    
    # Load model
    print("\n📦 Loading model...")
    model = load_model(BEST_MODEL_PATH)
    scaler = load_model(SCALER_PATH)
    
    if not model:
        print("❌ Model not found. Please train the model first:")
        print("   python src/model_training.py")
        return
    
    print("✅ Model loaded successfully!")
    
    # Initialize feature extractor
    extractor = URLFeatureExtractor()
    
    # Test URLs
    test_urls = [
        # Legitimate URLs
        "https://www.google.com",
        "https://www.github.com",
        "https://www.wikipedia.org",
        "https://www.stackoverflow.com",
        "https://www.amazon.com",
        "https://www.youtube.com",
        "https://www.linkedin.com",
        
        # Suspicious URLs
        "http://192.168.1.1/login.php",
        "http://secure-paypal-verify.com/update/account.html",
        "https://www.paypal.com.security-check.tk/signin/",
        "http://verify-account-amazon.ml/confirm.php?user=123",
        "https://mail-server-login.com/redirect?next=http://evil.com",
    ]
    
    print(f"\n🔍 Analyzing {len(test_urls)} URLs...")
    print("-"*70)
    
    results = []
    
    for i, url in enumerate(test_urls, 1):
        print(f"\n[{i}/{len(test_urls)}] {url}")
        
        result = predict_url(url, model, scaler, extractor)
        
        if result and 'error' not in result:
            pred = result['prediction']
            conf = result['confidence']
            
            # Color coding
            if pred == 'Phishing':
                emoji = '⚠️'
                color = 'RED'
            else:
                emoji = '✅'
                color = 'GREEN'
            
            print(f"  {emoji} Prediction: {pred}")
            print(f"  📊 Confidence: {conf:.1f}%")
            print(f"  🎯 Phishing Probability: {result['phishing_prob']:.1f}%")
            
            results.append(result)
        else:
            print(f"  ❌ Error: {result.get('error', 'Unknown error')}")
    
    print("\n" + "="*70)
    print("📊 SUMMARY")
    print("="*70)
    
    if results:
        # Create summary DataFrame
        df = pd.DataFrame(results)
        
        # Count predictions
        phishing_count = (df['prediction'] == 'Phishing').sum()
        legitimate_count = (df['prediction'] == 'Legitimate').sum()
        
        print(f"\nTotal URLs analyzed: {len(results)}")
        print(f"  ⚠️  Phishing: {phishing_count}")
        print(f"  ✅ Legitimate: {legitimate_count}")
        
        print(f"\nAverage Confidence: {df['confidence'].mean():.1f}%")
        
        # Save results
        output_path = DATA_DIR / "batch_predictions.csv"
        df.to_csv(output_path, index=False)
        print(f"\n💾 Results saved to: {output_path}")
        
        # Display detailed results
        print("\n" + "-"*70)
        print("DETAILED RESULTS")
        print("-"*70)
        print(df[['url', 'prediction', 'confidence']].to_string(index=False))
    
    print("\n" + "="*70)

if __name__ == "__main__":
    main()