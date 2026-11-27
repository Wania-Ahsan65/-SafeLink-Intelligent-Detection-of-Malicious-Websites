"""
Run Complete SafeLink Pipeline with Actual Dataset
This script runs the entire pipeline from preprocessing to model training
"""

import sys
import subprocess
import time
import os

# Change to script directory
os.chdir(os.path.dirname(os.path.abspath(__file__)))

def print_header(text):
    """Print formatted header"""
    print("\n" + "="*70)
    print(f"{text:^70}")
    print("="*70 + "\n")

def run_step(description, command):
    """Run a pipeline step"""
    print(f"\n{'='*70}")
    print(f"▶ {description}")
    print(f"{'='*70}\n")
    
    try:
        result = subprocess.run(command, shell=True, check=True)
        print(f"\n✅ {description} completed successfully!\n")
        return True
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Error in {description}")
        print(f"Error: {e}\n")
        return False

def main():
    """Main pipeline execution"""
    print_header("SafeLink - Complete Pipeline")
    print("This will run the complete phishing detection pipeline")
    print("using your actual dataset.\n")
    
    input("Press Enter to start...")
    
    # Step 1: Data Preprocessing
    if not run_step("Step 1: Data Preprocessing", 
                    "python src/data_preprocessing.py"):
        print("⚠️  Failed at preprocessing. Please check the error and try again.")
        return
    
    time.sleep(2)
    
    # Step 2: Model Training
    if not run_step("Step 2: Model Training & Evaluation", 
                    "python src/model_training.py"):
        print("⚠️  Failed at model training. Please check the error and try again.")
        return
    
    time.sleep(2)
    
    # Step 3: Summary
    print_header("Pipeline Complete!")
    print("✅ All steps completed successfully!\n")
    
    print("📁 Generated Files:")
    print("  • data/processed_data.csv - Preprocessed dataset")
    print("  • models/best_model.pkl - Trained model")
    print("  • models/scaler.pkl - Feature scaler")
    print("  • models/*.png - Visualizations\n")
    
    print("🚀 Next Steps:")
    print("  1. Launch Flask app: python app/flask_app.py")
    print("  2. View dashboard: streamlit run streamlit_dashboard.py")
    print("  3. Run batch test: python batch_predict.py")
    print("  4. View EDA notebook: jupyter notebook notebooks/SafeLink_EDA_and_Results.ipynb\n")
    
    print("="*70)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Pipeline interrupted by user.\n")
    except Exception as e:
        print(f"\n❌ Error: {str(e)}\n")