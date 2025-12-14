"""
Market Segmentation Model for TikiAnalysis
==========================================

This module implements clustering algorithms to segment book products
based on pricing, sales performance, and customer behavior patterns.
"""

import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
import warnings
warnings.filterwarnings('ignore')

class MarketSegmentation:
    """
    Market Segmentation using K-Means clustering
    
    Features:
    - Product clustering based on price, sales, rating
    - Optimal cluster number selection
    - Segment profiling and analysis
    - Business insights generation
    """
    
    def __init__(self, n_clusters=5):
        self.n_clusters = n_clusters
        self.kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        self.scaler = StandardScaler()
        self.pca = PCA(n_components=2, random_state=42)
        self.cluster_profiles = {}
        self.segment_labels = {}
        self.is_fitted = False
        
    def prepare_clustering_features(self, df):
        """
        Prepare features for clustering analysis
        """
        df_cluster = df.copy()
        
        # Calculate percentile ranks within each category
        for category in df['category_name'].unique():
            mask = df_cluster['category_name'] == category
            df_cluster.loc[mask, 'price_percentile'] = df_cluster.loc[mask, 'price'].rank(pct=True) * 100
            df_cluster.loc[mask, 'sales_percentile'] = df_cluster.loc[mask, 'quantity_sold_value'].rank(pct=True) * 100
        
        # Additional features
        df_cluster['revenue'] = df_cluster['price'] * df_cluster['quantity_sold_value']
        df_cluster['discount_rate'] = ((df_cluster['original_price'] - df_cluster['price']) / df_cluster['original_price'] * 100).fillna(0)
        df_cluster['review_density'] = df_cluster['review_count'] / (df_cluster['quantity_sold_value'] + 1)
        
        # Select clustering features
        clustering_features = [
            'price_percentile',
            'sales_percentile', 
            'rating_average',
            'discount_rate',
            'review_density'
        ]
        
        return df_cluster[clustering_features].fillna(0)
    
    def find_optimal_clusters(self, X, max_clusters=10):
        """
        Find optimal number of clusters using elbow method and silhouette score
        """
        print("🔍 Tìm số cluster tối ưu...")
        
        inertias = []
        silhouette_scores = []
        K_range = range(2, min(max_clusters + 1, len(X) // 10))  # Ensure enough samples per cluster
        
        for k in K_range:
            kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
            kmeans.fit(X)
            inertias.append(kmeans.inertia_)
            
            silhouette_avg = silhouette_score(X, kmeans.labels_)
            silhouette_scores.append(silhouette_avg)
        
        # Find elbow point (simplified method)
        # Calculate rate of change of inertia
        rate_changes = []
        for i in range(1, len(inertias)):
            rate_changes.append(inertias[i-1] - inertias[i])
        
        # Find point where rate of change drops significantly
        optimal_k_elbow = K_range[np.argmax(rate_changes)] + 1
        
        # Best silhouette score
        optimal_k_silhouette = K_range[np.argmax(silhouette_scores)]
        
        print(f"📊 Số cluster tối ưu (Elbow): {optimal_k_elbow}")
        print(f"📊 Số cluster tối ưu (Silhouette): {optimal_k_silhouette}")
        
        return {
            'optimal_k_elbow': optimal_k_elbow,
            'optimal_k_silhouette': optimal_k_silhouette,
            'inertias': inertias,
            'silhouette_scores': silhouette_scores,
            'k_range': list(K_range)
        }
    
    def fit_predict(self, df, optimize_k=True):
        """
        Perform clustering on the dataset
        """
        print("🚀 Bắt đầu phân cụm sản phẩm...")
        
        # Prepare features
        X = self.prepare_clustering_features(df)
        print(f"📊 Số sản phẩm: {len(X)}, Số features: {len(X.columns)}")
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Find optimal clusters if requested
        if optimize_k and len(df) > 20:  # Need minimum samples
            cluster_info = self.find_optimal_clusters(X_scaled)
            # Use silhouette score as primary criterion
            self.n_clusters = cluster_info['optimal_k_silhouette']
            self.kmeans = KMeans(n_clusters=self.n_clusters, random_state=42, n_init=10)
        
        # Perform clustering
        cluster_labels = self.kmeans.fit_predict(X_scaled)
        
        # PCA for visualization
        X_pca = self.pca.fit_transform(X_scaled)
        
        # Add results to dataframe
        df_result = df.copy()
        df_result['cluster'] = cluster_labels
        df_result['pca_1'] = X_pca[:, 0]
        df_result['pca_2'] = X_pca[:, 1]
        
        # Analyze clusters
        self.cluster_profiles = self._analyze_clusters(df_result, X.columns)
        self.segment_labels = self._assign_segment_labels(self.cluster_profiles)
        
        # Add meaningful segment names
        df_result['segment'] = df_result['cluster'].map(self.segment_labels)
        
        self.is_fitted = True
        
        print(f"✅ Hoàn thành phân cụm thành {self.n_clusters} nhóm!")
        
        return df_result
    
    def _analyze_clusters(self, df, feature_columns):
        """
        Analyze characteristics of each cluster
        """
        profiles = {}
        
        for cluster_id in df['cluster'].unique():
            cluster_data = df[df['cluster'] == cluster_id]
            
            profile = {
                'size': len(cluster_data),
                'size_percentage': len(cluster_data) / len(df) * 100,
                'avg_price': cluster_data['price'].mean(),
                'avg_original_price': cluster_data['original_price'].mean(),
                'avg_rating': cluster_data['rating_average'].mean(),
                'avg_sales': cluster_data['quantity_sold_value'].mean(),
                'total_revenue': (cluster_data['price'] * cluster_data['quantity_sold_value']).sum(),
                'avg_review_count': cluster_data['review_count'].mean(),
                'avg_discount': ((cluster_data['original_price'] - cluster_data['price']) / cluster_data['original_price'] * 100).mean(),
                'top_categories': cluster_data['category_name'].value_counts().head(3).to_dict(),
                'price_range': {
                    'min': cluster_data['price'].min(),
                    'max': cluster_data['price'].max(),
                    'median': cluster_data['price'].median()
                }
            }
            
            profiles[cluster_id] = profile
        
        return profiles
    
    def _assign_segment_labels(self, profiles):
        """
        Assign meaningful labels to clusters based on their characteristics
        """
        labels = {}
        
        for cluster_id, profile in profiles.items():
            avg_price = profile['avg_price']
            avg_sales = profile['avg_sales']
            avg_rating = profile['avg_rating']
            avg_discount = profile['avg_discount']
            
            # Decision logic for labeling
            if avg_price > 200000 and avg_rating > 4.2:
                labels[cluster_id] = '💎 Premium Books'
            elif avg_sales > 500 and avg_rating > 4.0:
                labels[cluster_id] = '🔥 Best Sellers'
            elif avg_discount > 30:
                labels[cluster_id] = '💰 Budget Books' 
            elif avg_rating > 4.5:
                labels[cluster_id] = '⭐ High Quality'
            elif avg_price < 50000:
                labels[cluster_id] = '📚 Affordable Books'
            else:
                labels[cluster_id] = f'📖 Segment {cluster_id + 1}'
        
        return labels
    
    def get_segment_insights(self):
        """
        Generate business insights for each segment
        """
        if not self.is_fitted:
            raise ValueError("Model chưa được fit. Hãy gọi fit_predict() trước.")
        
        insights = {}
        
        for cluster_id, profile in self.cluster_profiles.items():
            segment_name = self.segment_labels[cluster_id]
            
            # Generate insights based on segment characteristics
            insights_list = []
            
            # Size insights
            if profile['size_percentage'] > 25:
                insights_list.append(f"Phân khúc lớn chiếm {profile['size_percentage']:.1f}% thị trường")
            elif profile['size_percentage'] < 10:
                insights_list.append(f"Phân khúc nhỏ chỉ chiếm {profile['size_percentage']:.1f}% thị trường")
            
            # Price insights
            if profile['avg_price'] > 200000:
                insights_list.append("Định vị cao cấp với giá trên 200k")
            elif profile['avg_price'] < 50000:
                insights_list.append("Định vị bình dân với giá dưới 50k")
            
            # Performance insights
            if profile['avg_rating'] > 4.5:
                insights_list.append("Chất lượng xuất sắc với rating trên 4.5")
            elif profile['avg_rating'] < 3.5:
                insights_list.append("Cần cải thiện chất lượng (rating dưới 3.5)")
            
            if profile['avg_sales'] > 500:
                insights_list.append("Doanh số rất cao trên 500 cuốn/sản phẩm")
            elif profile['avg_sales'] < 50:
                insights_list.append("Doanh số thấp, cần chiến lược marketing")
            
            # Discount insights
            if profile['avg_discount'] > 30:
                insights_list.append("Chiến lược giảm giá mạnh trên 30%")
            elif profile['avg_discount'] < 5:
                insights_list.append("Ít giảm giá, có thể tận dụng promotion")
            
            insights[cluster_id] = {
                'segment_name': segment_name,
                'insights': insights_list,
                'recommendations': self._generate_recommendations(profile)
            }
        
        return insights
    
    def _generate_recommendations(self, profile):
        """
        Generate business recommendations for a segment
        """
        recommendations = []
        
        # Price recommendations
        if profile['avg_discount'] < 10 and profile['avg_sales'] < 100:
            recommendations.append("💡 Thử nghiệm chiến lược giảm giá để tăng doanh số")
        
        if profile['avg_price'] > 150000 and profile['avg_rating'] < 4.0:
            recommendations.append("⚠️ Giá cao nhưng rating thấp - cần cải thiện chất lượng")
        
        if profile['avg_sales'] > 300 and profile['avg_discount'] > 25:
            recommendations.append("🔥 Sản phẩm hot có thể giảm mức giảm giá để tăng margin")
        
        # Marketing recommendations
        if profile['size_percentage'] < 15 and profile['avg_rating'] > 4.2:
            recommendations.append("📢 Phân khúc chất lượng cao nhưng nhỏ - tăng marketing")
        
        if profile['avg_review_count'] < 20:
            recommendations.append("📝 Số review thấp - khuyến khích khách hàng đánh giá")
        
        return recommendations
    
    def predict_segment(self, new_data):
        """
        Predict segment for new products
        """
        if not self.is_fitted:
            raise ValueError("Model chưa được fit!")
        
        X_new = self.prepare_clustering_features(new_data)
        X_new_scaled = self.scaler.transform(X_new)
        
        cluster_predictions = self.kmeans.predict(X_new_scaled)
        segment_predictions = [self.segment_labels[cluster] for cluster in cluster_predictions]
        
        return segment_predictions
    
    def get_cluster_summary(self):
        """
        Get summary statistics for all clusters
        """
        if not self.cluster_profiles:
            return None
        
        summary_data = []
        
        for cluster_id, profile in self.cluster_profiles.items():
            summary_data.append({
                'Cluster': cluster_id,
                'Segment': self.segment_labels[cluster_id],
                'Size': profile['size'],
                'Percentage': f"{profile['size_percentage']:.1f}%",
                'Avg_Price': f"{profile['avg_price']:,.0f}",
                'Avg_Rating': f"{profile['avg_rating']:.2f}",
                'Avg_Sales': f"{profile['avg_sales']:.0f}",
                'Total_Revenue': f"{profile['total_revenue']:,.0f}",
                'Avg_Discount': f"{profile['avg_discount']:.1f}%"
            })
        
        return pd.DataFrame(summary_data)
