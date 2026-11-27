"""
Model Training Module
Trains and evaluates multiple machine learning models
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.linear_model import LogisticRegression
from xgboost import XGBClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, classification_report, roc_auc_score, roc_curve
)
from sklearn.model_selection import cross_val_score
import matplotlib.pyplot as plt
import seaborn as sns
import sys
import os

# Add parent directory to path to import config
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from config import *
from src.utils import setup_logger, save_model, print_model_metrics, display_feature_importance

logger = setup_logger(__name__)


class PhishingDetectionModel:
    """Class to train and evaluate phishing detection models"""
    
    def __init__(self):
        self.models = {}
        self.trained_models = {}
        self.best_model = None
        self.best_model_name = None
        self.results = {}
        
    def initialize_models(self):
        """Initialize all machine learning models"""
        logger.info("Initializing models...")
        
        self.models = {
            'Random Forest': RandomForestClassifier(**MODELS['random_forest']),
            'XGBoost': XGBClassifier(**MODELS['xgboost']),
            'Logistic Regression': LogisticRegression(**MODELS['logistic_regression']),
            'Decision Tree': DecisionTreeClassifier(**MODELS['decision_tree'])
        }
        
        logger.info(f"Initialized {len(self.models)} models")
    
    def train_model(self, model, X_train, y_train, model_name):
        """Train a single model"""
        logger.info(f"Training {model_name}...")
        
        try:
            model.fit(X_train, y_train)
            logger.info(f"{model_name} training completed")
            return model
        except Exception as e:
            logger.error(f"Error training {model_name}: {str(e)}")
            return None
    
    def evaluate_model(self, model, X_test, y_test, model_name):
        """Evaluate model performance"""
        logger.info(f"Evaluating {model_name}...")
        
        try:
            # Make predictions
            y_pred = model.predict(X_test)
            y_pred_proba = model.predict_proba(X_test)[:, 1] if hasattr(model, 'predict_proba') else None
            
            # Calculate metrics
            metrics = {
                'Accuracy': accuracy_score(y_test, y_pred),
                'Precision': precision_score(y_test, y_pred),
                'Recall': recall_score(y_test, y_pred),
                'F1-Score': f1_score(y_test, y_pred),
                'ROC-AUC': roc_auc_score(y_test, y_pred_proba) if y_pred_proba is not None else 0
            }
            
            # Confusion matrix
            cm = confusion_matrix(y_test, y_pred)
            
            # Classification report
            report = classification_report(y_test, y_pred, target_names=['Legitimate', 'Phishing'])
            
            logger.info(f"{model_name} evaluation completed")
            
            return {
                'metrics': metrics,
                'confusion_matrix': cm,
                'classification_report': report,
                'predictions': y_pred,
                'prediction_proba': y_pred_proba
            }
        except Exception as e:
            logger.error(f"Error evaluating {model_name}: {str(e)}")
            return None
    
    def cross_validate_model(self, model, X, y, cv=CV_FOLDS):
        """Perform cross-validation"""
        logger.info("Performing cross-validation...")
        
        scores = cross_val_score(model, X, y, cv=cv, scoring='accuracy')
        
        logger.info(f"Cross-validation scores: {scores}")
        logger.info(f"Mean CV Score: {scores.mean():.4f} (+/- {scores.std() * 2:.4f})")
        
        return scores
    
    def train_all_models(self, X_train, y_train):
        """Train all models"""
        logger.info("Training all models...")
        
        self.initialize_models()
        
        for model_name, model in self.models.items():
            trained_model = self.train_model(model, X_train, y_train, model_name)
            if trained_model:
                self.trained_models[model_name] = trained_model
        
        logger.info("All models trained successfully")
    
    def evaluate_all_models(self, X_test, y_test):
        """Evaluate all trained models"""
        logger.info("Evaluating all models...")
        
        for model_name, model in self.trained_models.items():
            results = self.evaluate_model(model, X_test, y_test, model_name)
            if results:
                self.results[model_name] = results
        
        logger.info("All models evaluated successfully")
    
    def compare_models(self):
        """Compare performance of all models"""
        print("\n" + "="*90)
        print(f"{'MODEL COMPARISON':^90}")
        print("="*90)
        
        comparison_df = pd.DataFrame()
        
        for model_name, results in self.results.items():
            metrics = results['metrics']
            comparison_df[model_name] = pd.Series(metrics)
        
        print(comparison_df.T.to_string())
        print("="*90 + "\n")
        
        # Find best model based on F1-score
        f1_scores = comparison_df.loc['F1-Score']
        best_model_name = f1_scores.idxmax()
        
        self.best_model_name = best_model_name
        self.best_model = self.trained_models[best_model_name]
        
        print(f"🏆 Best Model: {best_model_name} (F1-Score: {f1_scores[best_model_name]:.4f})")
        
        return comparison_df
    
    def plot_confusion_matrices(self, save_path=None):
        """Plot confusion matrices for all models"""
        n_models = len(self.results)
        fig, axes = plt.subplots(2, 2, figsize=(12, 10))
        axes = axes.ravel()
        
        for idx, (model_name, results) in enumerate(self.results.items()):
            cm = results['confusion_matrix']
            
            sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                       xticklabels=['Legitimate', 'Phishing'],
                       yticklabels=['Legitimate', 'Phishing'],
                       ax=axes[idx])
            axes[idx].set_title(f'{model_name}\nConfusion Matrix')
            axes[idx].set_ylabel('True Label')
            axes[idx].set_xlabel('Predicted Label')
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            logger.info(f"Confusion matrices saved to {save_path}")
        
        plt.show()
    
    def plot_roc_curves(self, X_test, y_test, save_path=None):
        """Plot ROC curves for all models"""
        plt.figure(figsize=(10, 8))
        
        for model_name, model in self.trained_models.items():
            if hasattr(model, 'predict_proba'):
                y_pred_proba = model.predict_proba(X_test)[:, 1]
                fpr, tpr, _ = roc_curve(y_test, y_pred_proba)
                auc = roc_auc_score(y_test, y_pred_proba)
                
                plt.plot(fpr, tpr, label=f'{model_name} (AUC = {auc:.3f})')
        
        plt.plot([0, 1], [0, 1], 'k--', label='Random Classifier')
        plt.xlabel('False Positive Rate')
        plt.ylabel('True Positive Rate')
        plt.title('ROC Curves - Model Comparison')
        plt.legend(loc='lower right')
        plt.grid(alpha=0.3)
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            logger.info(f"ROC curves saved to {save_path}")
        
        plt.show()
    
    def plot_feature_importance(self, feature_names, save_path=None):
        """Plot feature importance for tree-based models"""
        tree_models = ['Random Forest', 'XGBoost', 'Decision Tree']
        available_tree_models = [m for m in tree_models if m in self.trained_models]
        
        if not available_tree_models:
            logger.warning("No tree-based models available for feature importance")
            return
        
        fig, axes = plt.subplots(1, len(available_tree_models), 
                                figsize=(6*len(available_tree_models), 6))
        
        if len(available_tree_models) == 1:
            axes = [axes]
        
        for idx, model_name in enumerate(available_tree_models):
            model = self.trained_models[model_name]
            importances = model.feature_importances_
            
            # Get top 15 features
            indices = np.argsort(importances)[-15:]
            
            axes[idx].barh(range(len(indices)), importances[indices])
            axes[idx].set_yticks(range(len(indices)))
            axes[idx].set_yticklabels([feature_names[i] for i in indices])
            axes[idx].set_xlabel('Importance')
            axes[idx].set_title(f'{model_name}\nTop 15 Features')
            axes[idx].grid(alpha=0.3, axis='x')
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            logger.info(f"Feature importance plot saved to {save_path}")
        
        plt.show()
    
    def save_best_model(self, filepath=BEST_MODEL_PATH):
        """Save the best performing model"""
        if self.best_model:
            save_model(self.best_model, filepath)
            logger.info(f"Best model ({self.best_model_name}) saved to {filepath}")
            return True
        else:
            logger.warning("No best model found to save")
            return False
    
    def generate_report(self, X_test, y_test, feature_names):
        """Generate comprehensive model report"""
        print("\n" + "="*90)
        print(f"{'COMPREHENSIVE MODEL REPORT':^90}")
        print("="*90)
        
        # Model comparison
        self.compare_models()
        
        # Best model details
        print("\n" + "-"*90)
        print(f"BEST MODEL DETAILS: {self.best_model_name}")
        print("-"*90)
        
        best_results = self.results[self.best_model_name]
        print_model_metrics(best_results['metrics'])
        
        print("\nClassification Report:")
        print(best_results['classification_report'])
        
        # Feature importance for best model (if tree-based)
        if hasattr(self.best_model, 'feature_importances_'):
            display_feature_importance(feature_names, self.best_model.feature_importances_)
        
        print("="*90 + "\n")


def main():
    """Main function to train and evaluate models"""
    logger.info("Starting model training pipeline...")
    
    # Load processed data
    try:
        df = pd.read_csv(PROCESSED_DATA_PATH)
        
        # Determine target column name
        target_col = 'CLASS_LABEL' if 'CLASS_LABEL' in df.columns else 'label'
        
        # Split back into train and test
        train_df = df[df['split'] == 'train'].drop('split', axis=1)
        test_df = df[df['split'] == 'test'].drop('split', axis=1)
        
        X_train = train_df.drop(target_col, axis=1)
        y_train = train_df[target_col]
        X_test = test_df.drop(target_col, axis=1)
        y_test = test_df[target_col]
        
        logger.info("Data loaded successfully")
        
    except Exception as e:
        logger.error(f"Error loading data: {str(e)}")
        logger.info("Please run data_preprocessing.py first!")
        return
    
    # Initialize model trainer
    trainer = PhishingDetectionModel()
    
    # Train all models
    trainer.train_all_models(X_train, y_train)
    
    # Evaluate all models
    trainer.evaluate_all_models(X_test, y_test)
    
    # Generate comprehensive report
    trainer.generate_report(X_test, y_test, X_train.columns.tolist())
    
    # Plot visualizations
    trainer.plot_confusion_matrices(MODEL_DIR / 'confusion_matrices.png')
    trainer.plot_roc_curves(X_test, y_test, MODEL_DIR / 'roc_curves.png')
    trainer.plot_feature_importance(X_train.columns.tolist(), MODEL_DIR / 'feature_importance.png')
    
    # Save best model
    trainer.save_best_model()
    
    print("\n✅ Model training completed successfully!")
    print(f"📁 Best model saved to: {BEST_MODEL_PATH}")
    print(f"📊 Visualizations saved to: {MODEL_DIR}")


if __name__ == "__main__":
    main()