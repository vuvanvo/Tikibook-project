"""
AI Prediction Center - Mô hình dự đoán và gợi ý giá
==================================================
Multi-model training, comparison và price recommendation system
"""

import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
import warnings
warnings.filterwarnings('ignore')

try:
    import xgboost as xgb
    HAS_XGBOOST = True
except ImportError:
    HAS_XGBOOST = False

def prepare_ml_features(df):
    """Chuẩn bị features cho ML models - CẬP NHẬT với discount features"""
    df_ml = df.copy()
    
    # Ensure original_price exists
    if 'original_price' not in df_ml.columns or df_ml['original_price'].isna().all():
        df_ml['original_price'] = df_ml['price'] * 1.2  # Fallback
    
    # Fill missing original_price with price (no discount)
    df_ml['original_price'] = df_ml['original_price'].fillna(df_ml['price'])
    
    # =================================
    # DISCOUNT FEATURES (MỚI - QUAN TRỌNG)
    # =================================
    
    # 1. Discount rate (tỷ lệ giảm giá 0-1)
    df_ml['discount_rate'] = (df_ml['original_price'] - df_ml['price']) / df_ml['original_price']
    df_ml['discount_rate'] = df_ml['discount_rate'].clip(0, 1)  # Giới hạn 0-100%
    
    # 2. Has discount (có giảm giá hay không - binary)
    df_ml['has_discount'] = (df_ml['original_price'] > df_ml['price']).astype(int)
    
    # 3. Discount amount (số tiền giảm)
    df_ml['discount_amount'] = df_ml['original_price'] - df_ml['price']
    df_ml['discount_amount'] = df_ml['discount_amount'].clip(lower=0)
    
    # 4. Discount category (phân loại mức giảm giá)
    def categorize_discount(rate):
        if rate == 0:
            return 0  # No discount
        elif rate < 0.1:
            return 1  # Low discount (<10%)
        elif rate < 0.3:
            return 2  # Medium discount (10-30%)
        else:
            return 3  # High discount (>30%)
    
    df_ml['discount_category'] = df_ml['discount_rate'].apply(categorize_discount)
    
    # =================================
    # OTHER FEATURES
    # =================================
    df_ml['name_length'] = df_ml['name'].astype(str).str.len()
    
    # Target variable: quantity_sold_value
    target = 'quantity_sold_value'
    
    # Features - UPDATED với discount features mới
    feature_cols = [
        'price', 'original_price', 'discount_rate', 'discount_amount', 
        'has_discount', 'discount_category',
        'rating_average', 'review_count', 'name_length', 'category_id'
    ]
    
    # Handle missing values
    for col in feature_cols:
        if col in df_ml.columns:
            df_ml[col] = df_ml[col].fillna(df_ml[col].median() if df_ml[col].dtype in ['float64', 'int64'] else 0)
        else:
            df_ml[col] = 0
    
    return df_ml[feature_cols], df_ml[target]


def train_and_compare_models(df):
    """Huấn luyện và so sánh multiple ML models"""
    
    # Prepare data
    X, y = prepare_ml_features(df)
    
    # Train-test split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Initialize models
    models = {}
    results = []
    
    # 1. Linear Regression
    lr = LinearRegression()
    lr.fit(X_train_scaled, y_train)
    lr_pred = lr.predict(X_test_scaled)
    
    models['Linear Regression'] = {'model': lr, 'scaler': scaler}
    results.append({
        'Mô hình': 'Linear Regression',
        'R2 Score': r2_score(y_test, lr_pred),
        'MAE': mean_absolute_error(y_test, lr_pred),
        'RMSE': np.sqrt(mean_squared_error(y_test, lr_pred))
    })
    
    # 2. Random Forest
    rf = RandomForestRegressor(n_estimators=100, random_state=42)
    rf.fit(X_train, y_train)  # RF doesn't need scaling
    rf_pred = rf.predict(X_test)
    
    models['Random Forest'] = {'model': rf, 'scaler': None}
    results.append({
        'Mô hình': 'Random Forest',
        'R2 Score': r2_score(y_test, rf_pred),
        'MAE': mean_absolute_error(y_test, rf_pred),
        'RMSE': np.sqrt(mean_squared_error(y_test, rf_pred))
    })
    
    # 3. XGBoost (if available)
    if HAS_XGBOOST:
        xgb_model = xgb.XGBRegressor(random_state=42)
        xgb_model.fit(X_train, y_train)
        xgb_pred = xgb_model.predict(X_test)
        
        models['XGBoost'] = {'model': xgb_model, 'scaler': None}
        results.append({
            'Mô hình': 'XGBoost',
            'R2 Score': r2_score(y_test, xgb_pred),
            'MAE': mean_absolute_error(y_test, xgb_pred),
            'RMSE': np.sqrt(mean_squared_error(y_test, xgb_pred))
        })
    
    # Create comparison DataFrame
    comparison_df = pd.DataFrame(results).sort_values('R2 Score', ascending=False)
    
    return comparison_df, models, X_test, y_test

def predict_single_product(model_dict, input_data):
    """Dự đoán cho 1 sản phẩm - CẬP NHẬT với discount features"""
    model = model_dict['model']
    scaler = model_dict['scaler']
    
    # Convert to DataFrame - UPDATED với 10 features
    feature_names = [
        'price', 'original_price', 'discount_rate', 'discount_amount', 
        'has_discount', 'discount_category',
        'rating_average', 'review_count', 'name_length', 'category_id'
    ]
    X_input = pd.DataFrame([input_data], columns=feature_names)
    
    # Apply scaling if needed
    if scaler is not None:
        X_input = scaler.transform(X_input)
    
    # Predict
    prediction = model.predict(X_input)[0]
    return max(0, prediction)  # Ensure non-negative

def get_feature_importance(model_dict):
    """Lấy feature importance - CẬP NHẬT với discount features"""
    model = model_dict['model']
    
    # UPDATED với 10 features
    feature_names = [
        'price', 'original_price', 'discount_rate', 'discount_amount', 
        'has_discount', 'discount_category',
        'rating_average', 'review_count', 'name_length', 'category_id'
    ]
    
    if hasattr(model, 'feature_importances_'):
        # Random Forest or XGBoost
        importance = model.feature_importances_
        imp_df = pd.DataFrame({
            'Feature': feature_names,
            'Importance': importance
        }).sort_values('Importance', ascending=True)
        return imp_df
    elif hasattr(model, 'coef_'):
        # Linear Regression
        importance = np.abs(model.coef_)
        imp_df = pd.DataFrame({
            'Feature': feature_names,
            'Importance': importance / importance.sum()  # Normalize
        }).sort_values('Importance', ascending=True)
        return imp_df
    else:
        return pd.DataFrame()

def recommend_price(model_dict, base_product_data, min_price=50000, max_price=500000, num_steps=50):
    """Gợi ý giá tối ưu bằng cách test nhiều mức giá"""
    
    # Generate price range
    price_range = np.linspace(min_price, max_price, num_steps)
    
    results = []
    for test_price in price_range:
        # Update input data với test price
        input_data = base_product_data.copy()
        input_data['price'] = test_price
        
        # Recalculate discount_rate
        if 'original_price' in input_data:
            input_data['discount_rate'] = max(0, (input_data['original_price'] - test_price) / input_data['original_price'])
        
        # Predict sales
        predicted_sales = predict_single_product(model_dict, input_data)
        predicted_revenue = test_price * predicted_sales
        
        results.append({
            'price': test_price,
            'predicted_sales': predicted_sales,
            'predicted_revenue': predicted_revenue
        })
    
    return pd.DataFrame(results)
