#!/usr/bin/env python3
"""
SafeLink Quick Start Script
Automates the entire pipeline from data generation to model deployment
"""

import os
import sys
import subprocess
import time

# Change to script directory
os.chdir(os.path.dirname(os.path.abspath(__file__)))

def print_header(text):
    """Print formatted header"""
    print("\n" + "="*70)
    print(f"{text:^70}")
    print("="*70 + "\n")

def print_step(step_num, text):
    """Print step information"""
    print(f"\n{'='*70}")
    print(f"STEP {step_num}: {text}")
    print(f"{'='*70}\n")

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"Running: {description}")
    print(f"Command: {command}\n")
    
    try:
        result = subprocess.run(command, shell=True, check=True, 
                              capture_output=True, text=True)
        print(f"✅ {description} completed successfully!\n")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error during {description}:")
        print(e.stderr)
        return False

def main():
    """Main quick start function"""
    print_header("SafeLink - Quick Start Script")
    print("This script will set up and run the complete SafeLink system.")
    print("It will generate sample data, train models, and launch the web interface.\n")
    
    input("Press Enter to continue...")
    
    # Step 1: Generate Sample Data
    print_step(1, "Generating Sample Dataset")
    if not run_command("python src/feature_engineering.py", "Sample data generation"):
        print("Failed to generate sample data. Exiting.")
        return
    time.sleep(2)
    
    # Step 2: Preprocess Data
    print_step(2, "Preprocessing Dataset")
    
    # Check if dataset exists
    if not os.path.exists("data/sample_dataset.csv"):
        print("❌ Sample dataset not found. Please run Step 1 first.")
        return
    
    # Update config to use sample dataset
    print("Configuring to use sample dataset...")
    
    # Run preprocessing
    if not run_command("python src/data_preprocessing.py", "Data preprocessing"):
        print("⚠️  Preprocessing had issues, but continuing...")
    time.sleep(2)
    
    # Step 3: Train Models
    print_step(3, "Training Machine Learning Models")
    print("This may take a few minutes...")
    
    if not run_command("python src/model_training.py", "Model training"):
        print("❌ Model training failed. Exiting.")
        return
    time.sleep(2)
    
    # Step 4: Test Prediction
    print_step(4, "Testing Model Prediction")
    print("Testing with sample URLs...\n")
    
    test_code = """
import sys
sys.path.append('.')
from src.utils import load_model
from src.feature_engineering import URLFeatureExtractor
import pandas as pd

# Load model
model = load_model('models/best_model.pkl')
scaler = load_model('models/scaler.pkl')

# Test URLs
test_urls = [
    'https://www.google.com',
    'http://192.168.1.1/login.php',
    'https://github.com/user/repo'
]

extractor = URLFeatureExtractor()

print("\\nTesting Predictions:")
print("-" * 60)

for url in test_urls:
    features = extractor.extract_url_features(url)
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
    
    result = "PHISHING" if prediction == 1 else "LEGITIMATE"
    confidence = max(proba) * 100
    
    print(f"URL: {url}")
    print(f"Prediction: {result} (Confidence: {confidence:.1f}%)")
    print("-" * 60)
"""
    
    with open('test_prediction.py', 'w') as f:
        f.write(test_code)
    
    run_command("python test_prediction.py", "Prediction test")
    os.remove('test_prediction.py')
    time.sleep(2)
    
    # Step 5: Launch Application
    print_step(5, "Launching Web Application")
    
    print("Choose which application to launch:")
    print("1. Flask Web App (Simple interface)")
    print("2. Streamlit Dashboard (Advanced analytics)")
    print("3. Both")
    print("4. Skip")
    
    choice = input("\nEnter your choice (1-4): ").strip()
    
    if choice == '1':
        print("\n🚀 Launching Flask Web App...")
        print("The app will open at: http://localhost:5000")
        print("Press Ctrl+C to stop the server.\n")
        time.sleep(2)
        os.system("python app/flask_app.py")
    
    elif choice == '2':
        print("\n🚀 Launching Streamlit Dashboard...")
        print("The dashboard will open automatically in your browser.")
        print("Press Ctrl+C to stop the server.\n")
        time.sleep(2)
        os.system("streamlit run streamlit_dashboard.py")
    
    elif choice == '3':
        print("\n🚀 To launch both applications:")
        print("\nTerminal 1:")
        print("  python app/flask_app.py")
        print("\nTerminal 2:")
        print("  streamlit run streamlit_dashboard.py")
    
    # Final message
    print_header("Setup Complete!")
    print("✅ SafeLink system is ready to use!\n")
    
    print("📁 Generated Files:")
    print("  - data/sample_dataset.csv (Sample dataset)")
    print("  - data/processed_data.csv (Processed data)")
    print("  - models/best_model.pkl (Trained model)")
    print("  - models/scaler.pkl (Feature scaler)")
    print("  - models/*.png (Visualizations)\n")
    
    print("🚀 To launch applications manually:")
    print("  Flask Web App: python app/flask_app.py")
    print("  Streamlit Dashboard: streamlit run streamlit_dashboard.py\n")
    
    print("📖 For more information, see README.md\n")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Script interrupted by user.")
        print("You can run individual components manually.\n")
    except Exception as e:
        print(f"\n❌ An error occurred: {str(e)}")
        print("Please check the error message and try again.\n")