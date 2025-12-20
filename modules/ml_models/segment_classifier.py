"""
Segment Classifier Module for TikiAnalysis
===========================================

Sử dụng Decision Tree Classifier để:
1. Phân loại sản phẩm vào các phân khúc
2. Giải thích TẠI SAO sản phẩm thuộc phân khúc nào
3. Hiển thị Feature Importance - yếu tố nào quan trọng nhất
"""

import pandas as pd
import numpy as np
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import warnings
warnings.filterwarnings('ignore')


class SegmentClassifier:
    """
    Decision Tree Classifier để phân loại và giải thích phân khúc sản phẩm
    
    Ưu điểm:
    - Giải thích được TẠI SAO sản phẩm thuộc phân khúc
    - Feature Importance rõ ràng
    - Có thể visualize cây quyết định
    """
    
    def __init__(self, max_depth=5, min_samples_leaf=10):
        self.model = DecisionTreeClassifier(
            max_depth=max_depth,
            min_samples_leaf=min_samples_leaf,
            random_state=42
        )
        self.scaler = StandardScaler()
        self.label_encoder = LabelEncoder()
        self.feature_names = None
        self.is_fitted = False
        self.accuracy = None
        self.feature_importance = None
        self.classification_rules = []
        
    def prepare_features(self, df):
        """
        Chuẩn bị features cho classification
        """
        features = pd.DataFrame()
        
        # Price features
        if 'price' in df.columns:
            features['price'] = df['price']
            features['price_log'] = np.log1p(df['price'])
        
        # Rating features
        if 'rating_average' in df.columns:
            features['rating'] = df['rating_average']
        
        # Sales features
        if 'quantity_sold_value' in df.columns:
            features['quantity_sold'] = df['quantity_sold_value']
            features['quantity_log'] = np.log1p(df['quantity_sold_value'])
        
        # Revenue (derived)
        if 'price' in df.columns and 'quantity_sold_value' in df.columns:
            features['revenue'] = df['price'] * df['quantity_sold_value']
            features['revenue_log'] = np.log1p(features['revenue'])
        
        # Review count
        if 'review_count' in df.columns:
            features['review_count'] = df['review_count']
        
        # Discount
        if 'discount_rate' in df.columns:
            features['discount'] = df['discount_rate']
        elif 'original_price' in df.columns and 'price' in df.columns:
            features['discount'] = (df['original_price'] - df['price']) / df['original_price'].replace(0, 1)
        
        # Fill NaN
        features = features.fillna(0)
        
        self.feature_names = features.columns.tolist()
        return features
    
    def create_target_segments(self, df):
        """
        Tạo labels phân khúc dựa trên quy tắc business
        """
        segments = []
        
        for idx, row in df.iterrows():
            price = row.get('price', 0)
            quantity = row.get('quantity_sold_value', 0)
            rating = row.get('rating_average', 3.5)
            
            # Tính price quantile
            price_q = df['price'].quantile([0.25, 0.5, 0.75]).values
            qty_q = df['quantity_sold_value'].quantile([0.25, 0.5, 0.75]).values if 'quantity_sold_value' in df.columns else [50, 100, 200]
            
            # Phân loại logic
            if price >= price_q[2] and rating >= 4:
                segment = 'Premium'
            elif quantity >= qty_q[2] and price <= price_q[1]:
                segment = 'Best Seller'
            elif price <= price_q[0] and quantity >= qty_q[1]:
                segment = 'Value'
            elif rating >= 4.5:
                segment = 'High Quality'
            elif quantity <= qty_q[0]:
                segment = 'Slow Moving'
            else:
                segment = 'Standard'
            
            segments.append(segment)
        
        return segments
    
    def fit(self, df, target_column=None):
        """
        Huấn luyện Decision Tree Classifier
        
        Parameters:
        -----------
        df : DataFrame
            Dữ liệu sản phẩm
        target_column : str, optional
            Cột chứa labels phân khúc (nếu đã có sẵn)
        """
        # Chuẩn bị features
        X = self.prepare_features(df)
        
        # Tạo hoặc lấy labels
        if target_column and target_column in df.columns:
            y = df[target_column]
        else:
            y = self.create_target_segments(df)
        
        # Encode labels
        y_encoded = self.label_encoder.fit_transform(y)
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X_scaled, y_encoded, test_size=0.2, random_state=42
        )
        
        # Train model
        self.model.fit(X_train, y_train)
        
        # Evaluate
        y_pred = self.model.predict(X_test)
        self.accuracy = accuracy_score(y_test, y_pred)
        
        # Feature importance
        self.feature_importance = pd.DataFrame({
            'Feature': self.feature_names,
            'Importance': self.model.feature_importances_
        }).sort_values('Importance', ascending=False)
        
        # Cross validation score
        cv_scores = cross_val_score(self.model, X_scaled, y_encoded, cv=5)
        self.cv_mean = cv_scores.mean()
        self.cv_std = cv_scores.std()
        
        self.is_fitted = True
        
        return self
    
    def predict(self, df):
        """
        Dự đoán phân khúc cho dữ liệu mới
        """
        if not self.is_fitted:
            raise ValueError("Model chưa được huấn luyện. Hãy gọi fit() trước.")
        
        X = self.prepare_features(df)
        X_scaled = self.scaler.transform(X)
        
        predictions_encoded = self.model.predict(X_scaled)
        predictions = self.label_encoder.inverse_transform(predictions_encoded)
        
        return predictions
    
    def get_feature_importance(self):
        """
        Lấy Feature Importance
        """
        if not self.is_fitted:
            return pd.DataFrame()
        
        return self.feature_importance
    
    def get_model_metrics(self):
        """
        Lấy các metrics đánh giá model
        """
        if not self.is_fitted:
            return {}
        
        return {
            'accuracy': self.accuracy,
            'cv_mean': self.cv_mean,
            'cv_std': self.cv_std,
            'n_features': len(self.feature_names),
            'n_classes': len(self.label_encoder.classes_),
            'classes': list(self.label_encoder.classes_)
        }
    
    def get_decision_rules(self, max_rules=5):
        """
        Trích xuất các quy tắc quyết định chính từ cây
        """
        if not self.is_fitted:
            return []
        
        tree = self.model.tree_
        feature_names = self.feature_names
        class_names = self.label_encoder.classes_
        
        rules = []
        
        def extract_rules(node_id, depth, rule_parts):
            if depth > 3:  # Giới hạn độ sâu để đơn giản
                return
            
            if tree.feature[node_id] != -2:  # Không phải node lá
                feature = feature_names[tree.feature[node_id]]
                threshold = tree.threshold[node_id]
                
                # Nhánh trái (<=)
                left_rule = rule_parts + [f"{feature} <= {threshold:.2f}"]
                extract_rules(tree.children_left[node_id], depth + 1, left_rule)
                
                # Nhánh phải (>)
                right_rule = rule_parts + [f"{feature} > {threshold:.2f}"]
                extract_rules(tree.children_right[node_id], depth + 1, right_rule)
            else:
                # Node lá - lấy class dự đoán
                class_id = np.argmax(tree.value[node_id])
                class_name = class_names[class_id]
                samples = tree.n_node_samples[node_id]
                
                if len(rule_parts) > 0 and samples > 10:
                    rules.append({
                        'rule': ' AND '.join(rule_parts),
                        'segment': class_name,
                        'samples': samples
                    })
        
        extract_rules(0, 0, [])
        
        # Sắp xếp theo số samples và lấy top
        rules.sort(key=lambda x: x['samples'], reverse=True)
        return rules[:max_rules]
    
    def get_segment_labels(self):
        """Lấy danh sách các phân khúc"""
        if not self.is_fitted:
            return []
        return list(self.label_encoder.classes_)
