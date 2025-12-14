"""
Price Optimization Model for TikiAnalysis
==========================================

This module implements machine learning models for price prediction and optimization
to maximize revenue for book products on Tiki platform.
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import mean_absolute_error, r2_score, mean_squared_error
from scipy import stats
from scipy.optimize import minimize_scalar
import warnings
warnings.filterwarnings('ignore')

class PriceOptimizer:
    """
    Price Optimization Model for book products
    
    Features:
    - Price prediction based on product characteristics
    - Price elasticity calculation by category
    - Revenue optimization 
    - Competitive pricing analysis
    """
    
    def __init__(self):
        self.price_model = None
        self.best_model_name = None
        self.scalers = {}
        self.encoders = {}
        self.feature_importance = {}
        self.elasticity_by_category = {}
        self.is_trained = False
        
        # Model candidates
        self.models = {
            'RandomForest': RandomForestRegressor(
                n_estimators=100, 
                max_depth=15, 
                random_state=42,
                n_jobs=-1
            ),
            'GradientBoosting': GradientBoostingRegressor(
                n_estimators=100,
                learning_rate=0.1,
                max_depth=6,
                random_state=42
            )
        }
    
    def feature_engineering(self, df):
        """
        Create additional features for better price prediction
        """
        df_features = df.copy()
        
        # 1. Price-related features
        df_features['price_per_rating'] = df_features['price'] / (df_features['rating_average'] + 0.1)
        df_features['discount_amount'] = df_features['original_price'] - df_features['price']
        df_features['discount_percentage'] = ((df_features['original_price'] - df_features['price']) / df_features['original_price'] * 100).fillna(0)
        
        # 2. Text features
        df_features['title_length'] = df_features['name'].str.len()
        df_features['title_word_count'] = df_features['name'].str.split().str.len()
        
        # 3. Market position features
        for category in df_features['category_name'].unique():
            mask = df_features['category_name'] == category
            if mask.sum() > 1:  # Only if more than 1 product in category
                df_features.loc[mask, 'price_rank_in_category'] = df_features.loc[mask, 'price'].rank(pct=True)
                df_features.loc[mask, 'sales_rank_in_category'] = df_features.loc[mask, 'quantity_sold_value'].rank(pct=True)
        
        # Fill missing ranks with 0.5 (middle position)
        df_features['price_rank_in_category'] = df_features.get('price_rank_in_category', 0.5).fillna(0.5)
        df_features['sales_rank_in_category'] = df_features.get('sales_rank_in_category', 0.5).fillna(0.5)
        
        return df_features
    
    def prepare_features(self, df):
        """
        Prepare features for model training
        """
        df_processed = self.feature_engineering(df)
        
        # Select only numeric features that exist in the data
        available_numeric_features = []
        potential_features = [
            'rating_average', 'review_count', 'quantity_sold_value',
            'title_length', 'title_word_count', 'discount_percentage',
            'price_per_rating', 'price_rank_in_category', 'sales_rank_in_category'
        ]
        
        for feature in potential_features:
            if feature in df_processed.columns:
                available_numeric_features.append(feature)
        
        # Add category stats features that exist
        category_cols = [col for col in df_processed.columns if col.startswith('category_') and df_processed[col].dtype in ['int64', 'float64']]
        available_numeric_features.extend(category_cols)
        
        # Add seller stats features if available
        seller_cols = [col for col in df_processed.columns if col.startswith('seller_') and df_processed[col].dtype in ['int64', 'float64']]
        available_numeric_features.extend(seller_cols)
        
        # Process numeric features
        X_numeric = df_processed[available_numeric_features].fillna(0)
        
        # Ensure all columns are numeric
        for col in X_numeric.columns:
            X_numeric[col] = pd.to_numeric(X_numeric[col], errors='coerce').fillna(0)
        
        # Scale numeric features
        if not hasattr(self, 'numeric_scaler'):
            self.numeric_scaler = StandardScaler()
            X_numeric_scaled = self.numeric_scaler.fit_transform(X_numeric)
        else:
            X_numeric_scaled = self.numeric_scaler.transform(X_numeric)
        
        # Process categorical features
        categorical_features = []
        if 'category_name' in df_processed.columns:
            categorical_features.append('category_name')
        if 'seller_name' in df_processed.columns:
            categorical_features.append('seller_name')
        
        X_categorical_encoded = pd.DataFrame()
        for feature in categorical_features:
            if feature not in self.encoders:
                self.encoders[feature] = LabelEncoder()
                encoded = self.encoders[feature].fit_transform(df_processed[feature].fillna('Unknown'))
            else:
                # Handle unseen categories
                known_categories = self.encoders[feature].classes_
                df_feature_clean = df_processed[feature].fillna('Unknown')
                df_feature_clean = df_feature_clean.apply(
                    lambda x: x if x in known_categories else 'Unknown'
                )
                encoded = self.encoders[feature].transform(df_feature_clean)
            
            X_categorical_encoded[f'{feature}_encoded'] = encoded
        
        # Combine features
        feature_names = available_numeric_features + [f'{f}_encoded' for f in categorical_features]
        X_numeric_df = pd.DataFrame(X_numeric_scaled, columns=available_numeric_features, index=df_processed.index)
        
        if len(categorical_features) > 0:
            X_final = pd.concat([X_numeric_df, X_categorical_encoded], axis=1)
        else:
            X_final = X_numeric_df
        
        return X_final
    
    def train(self, df, target_column='price'):
        """
        Train the price prediction model
        """
        print("🚀 Bắt đầu huấn luyện mô hình dự đoán giá...")
        
        # Prepare features and target
        X = self.prepare_features(df)
        y = df[target_column]
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        # Train multiple models and select best
        best_score = 0
        results = {}
        
        for name, model in self.models.items():
            print(f"   Đang huấn luyện {name}...")
            
            # Cross-validation
            cv_scores = cross_val_score(model, X_train, y_train, cv=5, scoring='r2')
            avg_cv_score = cv_scores.mean()
            
            # Train on full training set
            model.fit(X_train, y_train)
            
            # Test set evaluation
            y_pred = model.predict(X_test)
            test_r2 = r2_score(y_test, y_pred)
            test_mae = mean_absolute_error(y_test, y_pred)
            test_rmse = np.sqrt(mean_squared_error(y_test, y_pred))
            
            results[name] = {
                'cv_r2_mean': avg_cv_score,
                'cv_r2_std': cv_scores.std(),
                'test_r2': test_r2,
                'test_mae': test_mae,
                'test_rmse': test_rmse
            }
            
            # Select best model based on CV score
            if avg_cv_score > best_score:
                best_score = avg_cv_score
                self.price_model = model
                self.best_model_name = name
        
        # Feature importance
        if hasattr(self.price_model, 'feature_importances_'):
            self.feature_importance = dict(zip(X.columns, self.price_model.feature_importances_))
            # Sort by importance
            self.feature_importance = dict(sorted(
                self.feature_importance.items(), 
                key=lambda x: x[1], 
                reverse=True
            ))
        
        self.is_trained = True
        
        print(f"✅ Hoàn thành! Mô hình tốt nhất: {self.best_model_name}")
        print(f"📊 R² Score: {best_score:.4f}")
        
        return {
            'best_model': self.best_model_name,
            'best_score': best_score,
            'all_results': results,
            'feature_importance': self.feature_importance
        }
    
    def predict_price(self, df):
        """
        Predict prices for products
        """
        if not self.is_trained:
            raise ValueError("Model chưa được huấn luyện. Hãy gọi train() trước.")
        
        X = self.prepare_features(df)
        predictions = self.price_model.predict(X)
        
        return predictions
    
    def calculate_price_elasticity(self, df):
        """
        Calculate price elasticity of demand by category
        """
        print("📈 Đang tính độ co giãn giá theo danh mục...")
        
        for category in df['category_name'].unique():
            category_data = df[df['category_name'] == category].copy()
            
            if len(category_data) > 10:  # Need sufficient data
                # Filter out outliers
                Q1_price = category_data['price'].quantile(0.25)
                Q3_price = category_data['price'].quantile(0.75)
                IQR = Q3_price - Q1_price
                
                price_filter = (
                    (category_data['price'] >= Q1_price - 1.5 * IQR) &
                    (category_data['price'] <= Q3_price + 1.5 * IQR)
                )
                
                category_data = category_data[price_filter]
                
                if len(category_data) > 5:
                    # Log transformation for elasticity calculation
                    log_price = np.log(category_data['price'] + 1)
                    log_quantity = np.log(category_data['quantity_sold_value'] + 1)
                    
                    # Linear regression: log(Q) = a + b*log(P)
                    slope, intercept, r_value, p_value, std_err = stats.linregress(log_price, log_quantity)
                    
                    self.elasticity_by_category[category] = {
                        'elasticity': slope,  # Price elasticity coefficient
                        'r_squared': r_value**2,
                        'p_value': p_value,
                        'significant': p_value < 0.05,
                        'sample_size': len(category_data)
                    }
        
        print(f"✅ Tính được độ co giãn cho {len(self.elasticity_by_category)} danh mục")
        return self.elasticity_by_category
    
    def optimize_price_for_revenue(self, product_data, price_range_factor=0.3):
        """
        Find optimal price to maximize revenue for a single product
        """
        if not self.elasticity_by_category:
            raise ValueError("Chưa tính toán price elasticity. Hãy gọi calculate_price_elasticity() trước.")
        
        category = product_data['category_name']
        current_price = product_data['price']
        current_quantity = product_data['quantity_sold_value']
        
        # Get elasticity for category
        if category not in self.elasticity_by_category:
            print(f"⚠️ Không có dữ liệu elasticity cho danh mục {category}")
            return None
        
        elasticity = self.elasticity_by_category[category]['elasticity']
        
        # Price bounds
        min_price = current_price * (1 - price_range_factor)
        max_price = current_price * (1 + price_range_factor)
        
        def revenue_function(price):
            """Calculate predicted revenue at given price"""
            price_ratio = price / current_price
            quantity_ratio = price_ratio ** elasticity
            predicted_quantity = current_quantity * quantity_ratio
            revenue = price * predicted_quantity
            return -revenue  # Negative for minimization
        
        # Optimize
        result = minimize_scalar(revenue_function, bounds=(min_price, max_price), method='bounded')
        
        optimal_price = result.x
        max_revenue = -result.fun
        current_revenue = current_price * current_quantity
        
        return {
            'product_id': product_data.get('id', 'Unknown'),
            'category': category,
            'current_price': current_price,
            'optimal_price': optimal_price,
            'price_change_percent': (optimal_price - current_price) / current_price * 100,
            'current_revenue': current_revenue,
            'optimal_revenue': max_revenue,
            'revenue_improvement_percent': (max_revenue - current_revenue) / current_revenue * 100,
            'elasticity': elasticity
        }
    
    def competitive_analysis(self, product_id, df):
        """
        Analyze competitive pricing position
        """
        product_data = df[df['id'] == product_id].iloc[0]
        category = product_data['category_name']
        current_price = product_data['price']
        
        # Get competitors in same category
        competitors = df[
            (df['category_name'] == category) & 
            (df['id'] != product_id)
        ].copy()
        
        if len(competitors) == 0:
            return None
        
        # Price statistics
        price_stats = {
            'min_price': competitors['price'].min(),
            'max_price': competitors['price'].max(),
            'mean_price': competitors['price'].mean(),
            'median_price': competitors['price'].median(),
            'q1_price': competitors['price'].quantile(0.25),
            'q3_price': competitors['price'].quantile(0.75)
        }
        
        # Market position
        price_percentile = (competitors['price'] < current_price).mean() * 100
        
        # Recommendation
        if price_percentile > 80:
            recommendation = "Giá cao - Cân nhắc giảm giá để cạnh tranh"
            risk_level = "High"
        elif price_percentile > 60:
            recommendation = "Giá khá cao - Theo dõi đối thủ"
            risk_level = "Medium"
        elif price_percentile < 20:
            recommendation = "Giá thấp - Có thể tăng giá"
            risk_level = "Low"
        else:
            recommendation = "Giá hợp lý - Duy trì vị thế"
            risk_level = "Low"
        
        return {
            'product_id': product_id,
            'category': category,
            'current_price': current_price,
            'competitor_count': len(competitors),
            'price_percentile': price_percentile,
            'competitor_stats': price_stats,
            'recommendation': recommendation,
            'risk_level': risk_level
        }
    
    def get_pricing_insights(self, df, top_n=10):
        """
        Generate pricing insights for top products
        """
        if not self.is_trained:
            raise ValueError("Model chưa được huấn luyện!")
        
        insights = []
        
        # Get top products by revenue
        df['revenue'] = df['price'] * df['quantity_sold_value']
        top_products = df.nlargest(top_n, 'revenue')
        
        for _, product in top_products.iterrows():
            # Price optimization
            price_opt = self.optimize_price_for_revenue(product)
            
            # Competitive analysis
            comp_analysis = self.competitive_analysis(product['id'], df)
            
            if price_opt and comp_analysis:
                insight = {
                    'product_id': product['id'],
                    'product_name': product['name'][:50] + "...",
                    'category': product['category_name'],
                    'current_price': product['price'],
                    'current_revenue': product['revenue'],
                    'optimal_price': price_opt['optimal_price'],
                    'revenue_improvement': price_opt['revenue_improvement_percent'],
                    'competitive_position': comp_analysis['price_percentile'],
                    'recommendation': comp_analysis['recommendation']
                }
                insights.append(insight)
        
        return pd.DataFrame(insights)
