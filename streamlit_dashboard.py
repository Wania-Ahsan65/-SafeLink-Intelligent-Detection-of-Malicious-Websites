"""
Streamlit Dashboard for SafeLink
Visualization and Analysis of Phishing Detection System
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from config import *
from src.utils import load_model
from src.feature_engineering import URLFeatureExtractor
from src.feature_descriptions import FEATURE_DESCRIPTIONS, get_feature_description, get_feature_interpretation

# Page configuration
st.set_page_config(
    page_title="SafeLink Dashboard",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main {
        padding: 0rem 1rem;
    }
    .stMetric {
        background-color: #f0f2f6;
        padding: 15px;
        border-radius: 10px;
    }
    </style>
    """, unsafe_allow_html=True)


@st.cache_resource
def load_models():
    """Load trained models"""
    try:
        model = load_model(BEST_MODEL_PATH)
        scaler = load_model(SCALER_PATH)
        return model, scaler
    except:
        return None, None


@st.cache_data
def load_data():
    """Load processed dataset"""
    try:
        df = pd.read_csv(PROCESSED_DATA_PATH)
        return df
    except:
        return None


def predict_url(url, model, scaler):
    """Predict URL using loaded model"""
    extractor = URLFeatureExtractor()
    features = extractor.extract_url_features(url)
    
    if not features:
        return None
    
    # Convert to DataFrame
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
    
    # Scale features
    if scaler:
        features_scaled = scaler.transform(features_df)
        features_df_scaled = pd.DataFrame(features_scaled, columns=features_df.columns)
    else:
        features_df_scaled = features_df
    
    # Predict
    prediction = model.predict(features_df_scaled)[0]
    prediction_proba = model.predict_proba(features_df_scaled)[0]
    
    return {
        'prediction': 'Phishing' if prediction == 1 else 'Legitimate',
        'confidence': max(prediction_proba) * 100,
        'phishing_prob': prediction_proba[1] * 100,
        'legitimate_prob': prediction_proba[0] * 100,
        'features': features
    }


def main():
    # Header
    st.title("🛡️ SafeLink Dashboard")
    st.markdown("### Intelligent Phishing Detection System")
    
    # Sidebar
    st.sidebar.title("Navigation")
    page = st.sidebar.radio("Go to", ["🏠 Home", "🔍 Test Samples", "📚 Feature Explorer", "📊 Dataset Analysis", "📈 Model Performance"])
    
    # Load models and data
    model, scaler = load_models()
    data = load_data()
    
    if page == "🏠 Home":
        show_home(model, data)
    elif page == "🔍 Test Samples":
        show_scanner(model, scaler)
    elif page == "📚 Feature Explorer":
        show_feature_explorer()
    elif page == "📊 Dataset Analysis":
        show_dataset_analysis(data)
    elif page == "📈 Model Performance":
        show_model_performance(model, data)


def show_home(model, data):
    """Home page with overview"""
    st.markdown("---")
    
    # Determine target column name
    target_col = 'CLASS_LABEL' if (data is not None and 'CLASS_LABEL' in data.columns) else 'label'
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Model Status", "✅ Loaded" if model else "❌ Not Loaded")
    
    with col2:
        if data is not None:
            st.metric("Total Samples", f"{len(data):,}")
        else:
            st.metric("Total Samples", "N/A")
    
    with col3:
        if data is not None and target_col in data.columns:
            phishing_count = (data[target_col] == 1).sum()
            st.metric("Phishing URLs", f"{phishing_count:,}")
        else:
            st.metric("Phishing URLs", "N/A")
    
    with col4:
        if data is not None and target_col in data.columns:
            legitimate_count = (data[target_col] == 0).sum()
            st.metric("Legitimate URLs", f"{legitimate_count:,}")
        else:
            st.metric("Legitimate URLs", "N/A")
    
    st.markdown("---")
    
    # About section
    st.markdown("### 📖 About SafeLink")
    st.markdown("""
    SafeLink is an intelligent phishing detection system that uses machine learning to identify malicious websites.
    The system analyzes URL features and patterns to determine if a website is legitimate or potentially harmful.
    
    **Key Features:**
    - 🎯 Real-time URL analysis
    - 🤖 Multiple ML models (Random Forest, XGBoost, etc.)
    - 📊 Comprehensive feature extraction
    - 🎨 Interactive dashboard
    - 🔒 High accuracy detection
    
    **How it works:**
    1. Extract features from URL (length, special characters, domain info, etc.)
    2. Process features through trained ML model
    3. Predict if URL is phishing or legitimate
    4. Provide confidence score and detailed analysis
    """)
    
    st.markdown("---")
    
    # Instructions
    st.markdown("### 🚀 Quick Start")
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        **For Single URL Analysis:**
        1. Go to 🔍 Test Samples
        2. Enter the URL you want to check
        3. Click "Analyze URL"
        4. Review the results and confidence score
        """)
    
    with col2:
        st.markdown("""
        **For Dataset Analysis:**
        1. Go to 📊 Dataset Analysis
        2. Explore feature distributions
        3. View class balance and statistics
        4. Analyze feature correlations
        """)


def show_scanner(model, scaler):
    """Test Dataset Samples - Updated to work with actual dataset"""
    st.markdown("---")
    st.markdown("### 🔍 Test Dataset Samples")
    st.markdown("Test predictions on actual samples from the dataset (works with your trained model)")
    
    if model is None:
        st.error("⚠️ Model not loaded. Please train the model first!")
        st.code("python src/model_training.py")
        return
    
    # Load dataset
    try:
        df = pd.read_csv(DATA_DIR / "phishing_dataset.csv")
    except:
        st.error("⚠️ Dataset not found! Please ensure phishing_dataset.csv is in the data folder.")
        return
    
    # Data source selection
    st.markdown("#### Select Data Source")
    data_source = st.radio(
        "Choose which data to test on:",
        ["🌐 All Data (Full Dataset)", "🧪 Test Data Only (Unseen by Model)"],
        help="Test data is 20% of dataset held out during training - truly unseen samples!"
    )
    
    # Split data if test data is selected
    if data_source == "🧪 Test Data Only (Unseen by Model)":
        from sklearn.model_selection import train_test_split
        
        # Determine target column
        target_col = 'CLASS_LABEL' if 'CLASS_LABEL' in df.columns else 'label'
        
        # Split with same random state as training
        train_df, test_df = train_test_split(
            df, 
            test_size=0.2, 
            random_state=42, 
            stratify=df[target_col]
        )
        
        df = test_df.reset_index(drop=True)
        st.info(f"📊 Testing on **{len(df)} unseen samples** (20% test set) - These samples were NOT used during training!")
    else:
        st.info(f"📊 Testing on **{len(df)} total samples** from the full dataset")
    
    # Sample selection
    st.markdown("#### Select a Sample")
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        sample_idx = st.slider(
            "Sample Index:",
            min_value=0,
            max_value=len(df)-1,
            value=0,
            help=f"Select from 0 to {len(df)-1}"
        )
    
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🎲 Random", type="secondary"):
            sample_idx = np.random.randint(0, len(df))
            st.rerun()
    
    # Get the sample
    row = df.iloc[sample_idx]
    true_label = "Phishing" if row['CLASS_LABEL'] == 1 else "Legitimate"
    
    # Prepare features
    features = row.drop('CLASS_LABEL').to_frame().T
    if 'id' in features.columns:
        features = features.drop('id', axis=1)
    
    # Make prediction
    try:
        features_scaled = scaler.transform(features)
        prediction = model.predict(features_scaled)[0]
        prediction_proba = model.predict_proba(features_scaled)[0]
        
        predicted_label = "Phishing" if prediction == 1 else "Legitimate"
        confidence = float(max(prediction_proba) * 100)  # Convert to Python float
        
        # Display results
        st.markdown("---")
        st.markdown(f"### 📊 Sample #{sample_idx} Results")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("True Label", true_label)
        
        with col2:
            st.metric("Predicted", predicted_label)
        
        with col3:
            is_correct = (predicted_label == true_label)
            if is_correct:
                st.metric("Accuracy", "✓ Correct", delta="Match")
            else:
                st.metric("Accuracy", "✗ Wrong", delta="Mismatch", delta_color="inverse")
        
        # Prediction result box
        st.markdown("---")
        
        if predicted_label == "Phishing":
            st.error(f"⚠️ **PREDICTED: {predicted_label.upper()}**")
            st.warning("This sample has characteristics of a phishing website.")
        else:
            st.success(f"✅ **PREDICTED: {predicted_label.upper()}**")
            st.info("This sample appears to be a legitimate website.")
        
        # Confidence meter
        st.markdown("#### Confidence Score")
        st.progress(float(confidence / 100))  # Ensure Python float
        st.markdown(f"**{confidence:.1f}%** confidence")
        
        # Probabilities
        st.markdown("---")
        st.markdown("#### Classification Probabilities")
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Legitimate Probability", f"{float(prediction_proba[0]*100):.1f}%")
        with col2:
            st.metric("Phishing Probability", f"{float(prediction_proba[1]*100):.1f}%")
        
        # Visualize probabilities
        fig = go.Figure(data=[
            go.Bar(
                x=['Legitimate', 'Phishing'],
                y=[float(prediction_proba[0]*100), float(prediction_proba[1]*100)],
                marker_color=['#4CAF50', '#F44336'],
                text=[f"{float(prediction_proba[0]*100):.1f}%", f"{float(prediction_proba[1]*100):.1f}%"],
                textposition='auto',
            )
        ])
        
        fig.update_layout(
            title='Prediction Probabilities Breakdown',
            yaxis_title='Probability (%)',
            showlegend=False,
            height=350,
            yaxis_range=[0, 100]
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Show key features
        st.markdown("---")
        st.markdown("#### 🔑 Key Features")
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("NumDots", int(row.get('NumDots', 0)))
        with col2:
            st.metric("UrlLength", int(row.get('UrlLength', 0)))
        with col3:
            st.metric("NoHttps", "Yes" if int(row.get('NoHttps', 0)) == 1 else "No")
        with col4:
            st.metric("IpAddress", "Yes" if int(row.get('IpAddress', 0)) == 1 else "No")
        
        # Show all features in expander
        with st.expander("📋 View All 48 Features with Descriptions"):
            features_display = row.drop(['CLASS_LABEL', 'id'] if 'id' in row.index else ['CLASS_LABEL'])
            
            st.markdown("**💡 Tip:** Click on any feature to learn what it means!")
            
            # Create tabs for better organization
            feature_tabs = st.tabs(["📊 All Features Table", "🔍 Feature Details"])
            
            with feature_tabs[0]:
                features_df = pd.DataFrame({
                    'Feature': features_display.index,
                    'Value': features_display.values
                })
                st.dataframe(features_df, use_container_width=True, height=400)
            
            with feature_tabs[1]:
                # Interactive feature selection
                selected_feature = st.selectbox(
                    "Select a feature to learn more:",
                    options=list(features_display.index),
                    index=0
                )
                
                desc = get_feature_description(selected_feature)
                feature_value = features_display[selected_feature]
                
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    st.markdown(f"### {desc['name']}")
                    st.markdown(f"**Current Value:** `{feature_value}`")
                    
                    st.markdown("---")
                    st.markdown("**📝 Description:**")
                    st.write(desc['description'])
                    
                    st.markdown("**🧠 Why It Matters:**")
                    st.write(desc['interpretation'])
                    
                    st.markdown("**💡 Example:**")
                    st.info(desc['example'])
                
                with col2:
                    st.markdown("**📊 Value Ranges:**")
                    st.success(f"✅ Safe: {desc['safe_range']}")
                    st.error(f"⚠️ Suspicious: {desc['suspicious']}")
                    
                    # Interpret current value
                    interpretation = get_feature_interpretation(selected_feature, feature_value)
                    st.markdown("---")
                    st.markdown("**🎯 This Sample:**")
                    st.write(interpretation)
        
    except Exception as e:
        st.error(f"❌ Error making prediction: {str(e)}")
        st.error("Please ensure the model was trained with the same features as the dataset.")
    
    # Info box
    st.markdown("---")
    st.info("""
    **ℹ️ About This Demo:**
    - This interface works with the actual trained model (98% accuracy)
    - **All Data**: Test on full dataset (9,999 samples)
    - **Test Data Only**: Test on truly unseen samples (2,000 samples, 20% holdout) ⭐
    - All 48 features are used for prediction
    - Perfect for demonstrating model performance on unknown data
    """)


def show_feature_explorer():
    """Interactive Feature Explorer - Explain what each feature means"""
    st.markdown("---")
    st.markdown("## 📚 Feature Explorer")
    st.markdown("### Understanding Phishing Detection Features")
    
    st.info("""
    **👋 Welcome!** This page explains what each feature means in simple terms.
    Our model uses 48 different characteristics to detect phishing websites.
    Let's explore them together!
    """)
    
    # Feature categories
    st.markdown("---")
    st.markdown("### 📋 Feature Categories")
    
    categories = {
        "🔗 URL Structure (13 features)": [
            "NumDots", "SubdomainLevel", "PathLevel", "UrlLength", "NumDash",
            "NumDashInHostname", "AtSymbol", "TildeSymbol", "NumUnderscore",
            "NumPercent", "NumQueryComponents", "NumAmpersand", "NumHash"
        ],
        "🔒 Security Indicators (5 features)": [
            "NoHttps", "IpAddress", "InsecureForms", "HttpsInHostname", "EmbeddedBrandName"
        ],
        "🎭 Deception Tactics (6 features)": [
            "DomainInSubdomains", "DomainInPaths", "RandomString", "NumSensitiveWords",
            "FrequentDomainNameMismatch", "FakeLinkInStatusBar"
        ],
        "📄 Page Content (12 features)": [
            "PctExtHyperlinks", "PctExtResourceUrls", "ExtFavicon", "RelativeFormAction",
            "ExtFormAction", "AbnormalFormAction", "PctNullSelfRedirectHyperlinks",
            "RightClickDisabled", "PopUpWindow", "SubmitInfoToEmail", "IframeOrFrame",
            "MissingTitle"
        ],
        "🔢 Advanced Metrics (12 features)": [
            "HostnameLength", "PathLength", "QueryLength", "DoubleSlashInPath",
            "NumNumericChars", "ImagesOnlyInForm", "SubdomainLevelRT", "UrlLengthRT",
            "PctExtResourceUrlsRT", "AbnormalExtFormActionR", "ExtMetaScriptLinkRT",
            "PctExtNullSelfRedirectHyperlinksRT"
        ]
    }
    
    # Category tabs
    tabs = st.tabs(list(categories.keys()))
    
    for idx, (category_name, features) in enumerate(categories.items()):
        with tabs[idx]:
            st.markdown(f"### {category_name}")
            
            for feature in features:
                desc = get_feature_description(feature)
                
                with st.expander(f"🔍 {desc['name']} ({feature})"):
                    col1, col2 = st.columns([2, 1])
                    
                    with col1:
                        st.markdown(f"**📝 What it is:**")
                        st.write(desc['description'])
                        
                        st.markdown(f"**🧠 Why it matters:**")
                        st.write(desc['interpretation'])
                        
                        st.markdown(f"**💡 Example:**")
                        st.info(desc['example'])
                    
                    with col2:
                        st.markdown("**📊 Values:**")
                        st.success(f"✅ Safe: {desc['safe_range']}")
                        st.error(f"⚠️ Suspicious: {desc['suspicious']}")
    
    # Interactive example
    st.markdown("---")
    st.markdown("### 🎯 Try It Out: URL Anatomy")
    
    st.markdown("""
    Let's break down what makes a URL suspicious using a real example:
    """)
    
    # Example comparison
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### ✅ Legitimate URL")
        st.code("https://www.paypal.com/login")
        
        st.markdown("**Analysis:**")
        st.write("✅ **HTTPS** - Secure connection")
        st.write("✅ **2 dots** - Normal structure")
        st.write("✅ **Short** - Only 29 characters")
        st.write("✅ **No suspicious symbols** - Clean URL")
        st.write("✅ **Real domain** - paypal.com")
        st.write("✅ **Simple path** - /login")
        
    with col2:
        st.markdown("#### ⚠️ Phishing URL")
        st.code("http://secure-paypal-login.verify-account.com/auth/confirm")
        
        st.markdown("**Analysis:**")
        st.write("⚠️ **HTTP** - No encryption (NoHttps=1)")
        st.write("⚠️ **4 dots** - Too many (NumDots=4)")
        st.write("⚠️ **Long** - 61 characters (UrlLength=61)")
        st.write("⚠️ **Multiple dashes** - 'secure-paypal-login' (NumDash=3)")
        st.write("⚠️ **Sensitive words** - 'secure', 'login', 'verify', 'account'")
        st.write("⚠️ **Deep path** - /auth/confirm (PathLevel=2)")
        st.write("⚠️ **'paypal' in subdomain** - Not the real PayPal!")
    
    # Real-world examples
    st.markdown("---")
    st.markdown("### 🌐 Real-World Phishing Patterns")
    
    patterns = {
        "IP Address Trick": {
            "example": "http://192.168.1.1/paypal/login.php",
            "features": ["Uses IP instead of domain", "Real sites never use IP addresses", "IpAddress = 1"],
            "danger": "🚨 High Risk"
        },
        "Subdomain Trick": {
            "example": "paypal.com.verify-login.xyz",
            "features": ["Real domain in subdomain", "'paypal.com' is not the actual domain", "DomainInSubdomains = 1"],
            "danger": "🚨 High Risk"
        },
        "Path Trick": {
            "example": "evil-site.com/paypal/secure/login",
            "features": ["Trusted name in path", "Makes you think it's PayPal", "DomainInPaths = 1"],
            "danger": "⚠️ Medium Risk"
        },
        "Excessive Dashes": {
            "example": "secure-paypal-verify-account-login.com",
            "features": ["Many dashes (4+)", "Trying to look legitimate", "NumDash > 3"],
            "danger": "⚠️ Medium Risk"
        },
        "Long Random Strings": {
            "example": "paypal-xk9j2ls4q.com/verify",
            "features": ["Random characters", "Auto-generated domain", "RandomString = 1"],
            "danger": "🚨 High Risk"
        },
        "No HTTPS": {
            "example": "http://bankofamerica-login.com",
            "features": ["No secure connection", "Financial site should use HTTPS", "NoHttps = 1"],
            "danger": "🚨 High Risk"
        }
    }
    
    pattern_cols = st.columns(2)
    for idx, (pattern_name, pattern_info) in enumerate(patterns.items()):
        with pattern_cols[idx % 2]:
            with st.expander(f"{pattern_info['danger']} {pattern_name}"):
                st.code(pattern_info['example'])
                st.markdown("**Red Flags:**")
                for feature in pattern_info['features']:
                    st.write(f"• {feature}")
    
    # How it all works together
    st.markdown("---")
    st.markdown("### 🤖 How the Model Works")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("#### 1️⃣ Feature Extraction")
        st.write("Analyzes 48 different aspects of a website")
        st.write("📊 URL structure")
        st.write("🔒 Security indicators")
        st.write("📄 Page content")
        st.write("🎭 Deception tactics")
    
    with col2:
        st.markdown("#### 2️⃣ Pattern Recognition")
        st.write("Combines all features to find patterns")
        st.write("🧠 Trained on 9,999 examples")
        st.write("✅ 5,000 legitimate sites")
        st.write("⚠️ 5,000 phishing sites")
        st.write("📈 98% accuracy achieved")
    
    with col3:
        st.markdown("#### 3️⃣ Prediction")
        st.write("Makes final decision with confidence score")
        st.write("✅ Safe (>50% confidence)")
        st.write("⚠️ Phishing (>50% confidence)")
        st.write("📊 Usually 95-99% confidence")
        st.write("🎯 Very reliable predictions")
    
    # Key takeaways
    st.markdown("---")
    st.markdown("### 🎓 Key Takeaways")
    
    st.success("""
    **For Regular Users:**
    - ✅ Always check for HTTPS (lock icon)
    - ✅ Look for suspicious characters (many dots, dashes, @, etc.)
    - ✅ Verify the actual domain name (not subdomains)
    - ✅ Be careful with very long URLs
    - ✅ Watch for brand names in weird places
    """)
    
    st.info("""
    **How Our Model Helps:**
    - 🤖 Automatically checks all 48 features
    - ⚡ Instant analysis (no manual checking needed)
    - 🎯 98% accurate detection
    - 🔍 Catches tricks humans might miss
    - 📊 Provides confidence score for each prediction
    """)


def show_dataset_analysis(data):
    """Dataset analysis page"""
    st.markdown("---")
    st.markdown("### 📊 Dataset Analysis")
    
    if data is None:
        st.error("⚠️ Dataset not found. Please run preprocessing first!")
        st.code("python src/data_preprocessing.py")
        return
    
    # Determine target column name
    target_col = 'CLASS_LABEL' if 'CLASS_LABEL' in data.columns else 'label'
    
    # Dataset overview
    st.markdown("#### Dataset Overview")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Samples", f"{len(data):,}")
    with col2:
        st.metric("Features", f"{len(data.columns) - 2}")  # Excluding label and split
    with col3:
        if target_col in data.columns:
            st.metric("Phishing", f"{(data[target_col] == 1).sum():,}")
    with col4:
        if target_col in data.columns:
            st.metric("Legitimate", f"{(data[target_col] == 0).sum():,}")
    
    # Class distribution
    if target_col in data.columns:
        st.markdown("---")
        st.markdown("#### Class Distribution")
        
        class_counts = data[target_col].value_counts()
        fig = px.pie(
            values=class_counts.values,
            names=['Legitimate', 'Phishing'],
            title='Distribution of Phishing vs Legitimate URLs',
            color_discrete_sequence=['#00d2ff', '#ff0844']
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Feature statistics
    st.markdown("---")
    st.markdown("#### Feature Statistics")
    
    numeric_cols = data.select_dtypes(include=[np.number]).columns
    numeric_cols = [col for col in numeric_cols if col not in [target_col, 'split', 'id']]
    
    if numeric_cols:
        selected_feature = st.selectbox("Select feature to analyze:", numeric_cols)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Histogram
            fig = px.histogram(
                data, 
                x=selected_feature,
                color=target_col if target_col in data.columns else None,
                title=f'Distribution of {selected_feature}',
                color_discrete_map={0: '#00d2ff', 1: '#ff0844'},
                labels={0: 'Legitimate', 1: 'Phishing'}
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Box plot
            if target_col in data.columns:
                fig = px.box(
                    data,
                    x=target_col,
                    y=selected_feature,
                    title=f'Box Plot of {selected_feature}',
                    color=target_col,
                    color_discrete_map={0: '#00d2ff', 1: '#ff0844'},
                    labels={0: 'Legitimate', 1: 'Phishing'}
                )
                st.plotly_chart(fig, use_container_width=True)
    
    # Correlation matrix
    st.markdown("---")
    st.markdown("#### Feature Correlations")
    
    if numeric_cols:
        # Select top features for correlation
        selected_features = st.multiselect(
            "Select features for correlation analysis:",
            numeric_cols,
            default=numeric_cols[:10] if len(numeric_cols) > 10 else numeric_cols
        )
        
        if selected_features:
            corr_matrix = data[selected_features].corr()
            
            fig = px.imshow(
                corr_matrix,
                title='Feature Correlation Matrix',
                color_continuous_scale='RdBu',
                aspect='auto'
            )
            st.plotly_chart(fig, use_container_width=True)


def compute_test_metrics(model, data):
    """Evaluate the saved model on the held-out test split.

    Returns a dict with the metrics, confusion matrix, ROC curve points and the
    feature names used by the model, or None if the data cannot be evaluated.
    """
    from sklearn.metrics import (accuracy_score, precision_score, recall_score,
                                 f1_score, roc_auc_score, roc_curve, confusion_matrix)

    if model is None or data is None or 'split' not in data.columns:
        return None

    test = data[data['split'] == 'test']
    if test.empty:
        return None

    y_true = test['CLASS_LABEL']
    X_test = test.drop(columns=['split', 'CLASS_LABEL'])

    # Use exactly the features (and order) the model was trained on
    if hasattr(model, 'feature_names_in_'):
        X_test = X_test[list(model.feature_names_in_)]

    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]
    fpr, tpr, _ = roc_curve(y_true, y_prob)

    return {
        'n_test': len(test),
        'accuracy': accuracy_score(y_true, y_pred),
        'precision': precision_score(y_true, y_pred),
        'recall': recall_score(y_true, y_pred),
        'f1': f1_score(y_true, y_pred),
        'auc': roc_auc_score(y_true, y_prob),
        'cm': confusion_matrix(y_true, y_pred),   # [[TN, FP], [FN, TP]]
        'fpr': fpr,
        'tpr': tpr,
        'features': list(X_test.columns),
    }


def show_model_performance(model, data):
    """Model performance page: every number is computed from the saved model."""
    st.markdown("---")
    st.markdown("### 📈 Model Performance")

    if model is None or data is None:
        st.error("⚠️ Trained model or processed data not found. "
                 "Run `python src/data_preprocessing.py` and `python src/model_training.py` first.")
        return

    results = compute_test_metrics(model, data)
    if results is None:
        st.error("⚠️ Could not evaluate the model on the test split of `processed_data.csv`.")
        return

    st.caption(f"Model: **{type(model).__name__}** (saved as `best_model.pkl`). "
               f"All metrics below are computed live on the **{results['n_test']:,} held-out test samples** "
               f"that were not used for training.")

    # --- Headline metrics ---
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Accuracy", f"{results['accuracy'] * 100:.2f}%")
    c2.metric("Precision", f"{results['precision'] * 100:.2f}%")
    c3.metric("Recall", f"{results['recall'] * 100:.2f}%")
    c4.metric("F1-Score", f"{results['f1'] * 100:.2f}%")
    c5.metric("ROC-AUC", f"{results['auc']:.4f}")

    with st.expander("What do these metrics mean?"):
        st.markdown("""
        - **Accuracy**: share of all websites classified correctly.
        - **Precision**: of the sites flagged as phishing, how many really are phishing.
        - **Recall**: of the real phishing sites, how many were caught (most important for security).
        - **F1-Score**: balance between precision and recall.
        - **ROC-AUC**: how well the model separates the two classes at every threshold (1.0 is perfect, 0.5 is guessing).
        """)

    st.markdown("---")

    # --- Confusion matrix and ROC curve ---
    left, right = st.columns(2)
    tn, fp, fn, tp = results['cm'].ravel()

    with left:
        st.markdown("#### Confusion Matrix")
        fig_cm = px.imshow(
            results['cm'],
            x=['Predicted Legitimate', 'Predicted Phishing'],
            y=['Actually Legitimate', 'Actually Phishing'],
            text_auto=True,
            color_continuous_scale='Blues',
        )
        fig_cm.update_layout(height=420, coloraxis_showscale=False)
        st.plotly_chart(fig_cm, use_container_width=True)

    with right:
        st.markdown("#### ROC Curve")
        fig_roc = go.Figure()
        fig_roc.add_trace(go.Scatter(x=results['fpr'], y=results['tpr'], mode='lines',
                                     name=f"Model (AUC = {results['auc']:.4f})"))
        fig_roc.add_trace(go.Scatter(x=[0, 1], y=[0, 1], mode='lines',
                                     name='Random guessing', line=dict(dash='dash')))
        fig_roc.update_layout(height=420, xaxis_title='False Positive Rate',
                              yaxis_title='True Positive Rate')
        st.plotly_chart(fig_roc, use_container_width=True)

    n_phish = tp + fn
    n_legit = tn + fp
    st.info(
        f"**Errors:** the model missed **{fn}** of {n_phish} phishing sites "
        f"({fn / n_phish * 100:.1f}%, false negatives: the dangerous mistake) and wrongly flagged "
        f"**{fp}** of {n_legit} legitimate sites ({fp / n_legit * 100:.1f}%, false positives)."
    )

    st.markdown("---")

    # --- Real feature importance from the saved model ---
    st.markdown("#### Top 10 Important Features")
    if hasattr(model, 'feature_importances_'):
        importance = pd.Series(model.feature_importances_, index=results['features'])
        top = importance.sort_values(ascending=False).head(10).iloc[::-1]

        fig = go.Figure(go.Bar(
            x=top.values,
            y=top.index,
            orientation='h',
            marker=dict(color=top.values, colorscale='Viridis')
        ))
        fig.update_layout(
            title='Feature Importance Ranking (from the saved model)',
            xaxis_title='Importance Score',
            yaxis_title='Features',
            height=500
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("This model type does not expose feature importances.")

    # --- Comparison of all four models (made by the training notebook) ---
    comparison_img = MODEL_DIR / 'model_comparison.png'
    if comparison_img.exists():
        with st.expander("Comparison of all four trained models (from the EDA notebook)"):
            st.image(str(comparison_img), use_container_width=True)


if __name__ == "__main__":
    main()