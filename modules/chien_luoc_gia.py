"""
Chiến lược giá và định vị thị trường
===================================
Module phân tích benchmarking giá, phân cụm ML và competitive positioning
"""

import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE
from sklearn.ensemble import IsolationForest
import warnings
warnings.filterwarnings('ignore')

def calculate_price_benchmarks(df):
    """
    Tính toán price corridors (khoảng giá) cho từng danh mục
    """
    # Group by category và tính các quartile
    benchmark_stats = df.groupby('category_name')['price'].agg([
        'count', 'mean', 'median', 'std',
        lambda x: x.quantile(0.25),  # Q1
        lambda x: x.quantile(0.75),  # Q3
        'min', 'max'
    ]).round(0)
    
    benchmark_stats.columns = ['product_count', 'mean_price', 'median_price', 'std_price', 'q1', 'q3', 'min_price', 'max_price']
    benchmark_stats = benchmark_stats.reset_index()
    
    # Thêm IQR và outlier boundaries
    benchmark_stats['iqr'] = benchmark_stats['q3'] - benchmark_stats['q1']
    benchmark_stats['lower_whisker'] = benchmark_stats['q1'] - 1.5 * benchmark_stats['iqr']
    benchmark_stats['upper_whisker'] = benchmark_stats['q3'] + 1.5 * benchmark_stats['iqr']
    
    # Tạo df mở rộng để vẽ boxplot
    df_expanded = df.merge(benchmark_stats[['category_name', 'q1', 'q3', 'median_price']], on='category_name')
    
    return df_expanded, benchmark_stats

def plot_price_benchmark_box(df_bench):
    """Vẽ boxplot price corridors"""
    fig = px.box(
        df_bench, 
        x='category_name', 
        y='price',
        title="Price Corridors by Category (Khoảng giá cạnh tranh)",
        labels={'price': 'Giá (VND)', 'category_name': 'Danh mục'}
    )
    
    fig.update_layout(
        height=500,
        xaxis_tickangle=-45,
        template='plotly_dark',
        showlegend=False
    )
    
    return fig

def perform_ml_segmentation(df):
    """
    Thực hiện ML clustering với KMeans + t-SNE visualization
    """
    # Chuẩn bị features
    feature_cols = ['price', 'rating_average', 'review_count', 'quantity_sold_value', 'category_id']
    
    # Xử lý missing values
    df_ml = df[feature_cols].copy()
    df_ml = df_ml.fillna(df_ml.median())
    
    # Feature engineering
    df_ml['price_log'] = np.log1p(df_ml['price'])
    df_ml['review_density'] = df_ml['review_count'] / (df_ml['quantity_sold_value'] + 1)
    # Tránh chia cho 0 bằng cách thêm epsilon nhỏ
    df_ml['price_per_rating'] = df_ml['price'] / (df_ml['rating_average'] + 1e-8)
    
    # Xử lý infinity và NaN values
    df_ml = df_ml.replace([np.inf, -np.inf], np.nan)
    df_ml = df_ml.fillna(df_ml.median())
    
    # Scaling
    scaler = StandardScaler()
    features_for_ml = ['price_log', 'rating_average', 'review_count', 'quantity_sold_value', 'review_density', 'price_per_rating']
    
    # Kiểm tra và xử lý outliers cực đoan
    df_ml_clean = df_ml[features_for_ml].copy()
    for col in features_for_ml:
        # Clip outliers ở 99.5% percentile
        upper_limit = df_ml_clean[col].quantile(0.995)
        lower_limit = df_ml_clean[col].quantile(0.005)
        df_ml_clean[col] = np.clip(df_ml_clean[col], lower_limit, upper_limit)
    
    X_scaled = scaler.fit_transform(df_ml_clean)
    
    # Kiểm tra lại sau scaling
    X_scaled = np.nan_to_num(X_scaled, nan=0.0, posinf=0.0, neginf=0.0)
    
    # PCA để giảm chiều
    pca = PCA(n_components=5)
    X_pca = pca.fit_transform(X_scaled)
    
    # KMeans clustering
    kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
    clusters = kmeans.fit_predict(X_pca)
    
    # Isolation Forest để detect anomalies
    iso_forest = IsolationForest(contamination=0.1, random_state=42)
    anomalies = iso_forest.fit_predict(X_scaled)
    
    # t-SNE cho visualization (sample để tránh quá chậm)
    if len(X_pca) > 1000:
        sample_idx = np.random.choice(len(X_pca), 1000, replace=False)
        X_tsne_input = X_pca[sample_idx]
        clusters_sample = clusters[sample_idx]
    else:
        X_tsne_input = X_pca
        clusters_sample = clusters
        sample_idx = np.arange(len(X_pca))
    
    tsne = TSNE(n_components=2, random_state=42, perplexity=30)
    X_tsne = tsne.fit_transform(X_tsne_input)
    
    # Tạo result dataframe
    df_result = df.copy()
    df_result['cluster'] = clusters
    df_result['is_anomaly'] = ['Bất thường' if x == -1 else 'Bình thường' for x in anomalies]
    df_result['price_zscore'] = np.abs((df_result['price'] - df_result['price'].mean()) / df_result['price'].std())
    
    # Cluster characteristics
    cluster_centers = pd.DataFrame(
        scaler.inverse_transform(pca.inverse_transform(kmeans.cluster_centers_)),
        columns=features_for_ml
    )
    cluster_centers['cluster'] = range(4)
    
    # Add t-SNE coordinates cho sample
    df_tsne = df.iloc[sample_idx].copy()
    df_tsne['cluster'] = clusters_sample
    df_tsne['tsne_x'] = X_tsne[:, 0]
    df_tsne['tsne_y'] = X_tsne[:, 1]
    
    return df_result, cluster_centers, df_tsne

def plot_tsne_clusters(df_tsne):
    """Vẽ t-SNE cluster visualization"""
    fig = px.scatter(
        df_tsne,
        x='tsne_x', y='tsne_y',
        color='cluster',
        title="Market Segmentation Map (t-SNE)",
        labels={'tsne_x': 'Dimension 1', 'tsne_y': 'Dimension 2'},
        hover_data=['name', 'price', 'rating_average']
    )
    
    fig.update_layout(
        height=600,
        template='plotly_dark'
    )
    
    return fig

def plot_cluster_characteristics(center_df):
    """Vẽ heatmap đặc điểm các cluster"""
    # Normalize để so sánh
    center_normalized = center_df.set_index('cluster')
    center_normalized = (center_normalized - center_normalized.mean()) / center_normalized.std()
    
    fig = px.imshow(
        center_normalized.T,
        labels=dict(x="Cluster", y="Features", color="Normalized Value"),
        title="Cluster Characteristics Heatmap",
        aspect='auto'
    )
    
    fig.update_layout(
        height=400,
        template='plotly_dark'
    )
    
    return fig

def analyze_brand_competitiveness(df_sellers):
    """
    Phân tích competitive positioning của các nhà bán
    """
    if 'shop_name' not in df_sellers.columns:
        df_sellers['shop_name'] = "Seller " + df_sellers.get('seller_id', df_sellers.get('shop_id', range(len(df_sellers)))).astype(str)
    
    # Check if required columns exist
    if 'rating_average' not in df_sellers.columns:
        df_sellers['rating_average'] = 4.0  # Default rating if not available
    
    # Tính toán metrics cho từng seller
    agg_dict = {
        'price': ['mean', 'count'],
        'quantity_sold_value': 'sum',
    }
    if 'rating_average' in df_sellers.columns:
        agg_dict['rating_average'] = 'mean'
    
    seller_stats = df_sellers.groupby('shop_name').agg(agg_dict).round(2)
    
    # Flatten columns
    if 'rating_average' in agg_dict:
        seller_stats.columns = ['avg_price', 'product_count', 'total_sales', 'avg_rating']
    else:
        seller_stats.columns = ['avg_price', 'product_count', 'total_sales']
        seller_stats['avg_rating'] = 4.0  # Default rating
    seller_stats = seller_stats.reset_index()
    
    # Tính estimated revenue
    # Merge price info back
    price_sales = df_sellers.groupby('shop_name').apply(
        lambda x: (x['price'] * x['quantity_sold_value']).sum()
    ).reset_index(name='total_revenue')
    
    seller_stats = seller_stats.merge(price_sales, on='shop_name')
    
    # Market averages
    market_avg_price = df_sellers['price'].mean()
    market_avg_revenue = seller_stats['total_revenue'].mean()
    
    # Phân loại strategy segments
    seller_stats['price_spread'] = (seller_stats['avg_price'] - market_avg_price) / market_avg_price
    seller_stats['revenue_spread'] = (seller_stats['total_revenue'] - market_avg_revenue) / market_avg_revenue
    
    # Define segments
    def classify_segment(row):
        if row['price_spread'] > 0.1:
            return 'Premium (Cao cấp)'
        elif row['price_spread'] < -0.1:
            return 'Low-cost (Giá rẻ)'
        else:
            return 'Mass Market (Phổ thông)'
    
    seller_stats['segment'] = seller_stats.apply(classify_segment, axis=1)
    
    return seller_stats, {'avg_price': market_avg_price, 'avg_revenue': market_avg_revenue}

def plot_brand_positioning(seller_stats, market_avg):
    """Vẽ positioning map của các sellers"""
    
    fig = px.scatter(
        seller_stats,
        x='avg_price', y='total_revenue',
        color='segment',
        size='product_count',
        hover_data=['shop_name', 'avg_rating'],
        title="Competitive Positioning Map",
        labels={'avg_price': 'Average Price (VND)', 'total_revenue': 'Estimated Revenue (VND)'}
    )
    
    # Add market average lines
    fig.add_hline(y=market_avg['avg_revenue'], line_dash="dash", line_color="white", opacity=0.7)
    fig.add_vline(x=market_avg['avg_price'], line_dash="dash", line_color="white", opacity=0.7)
    
    fig.update_layout(
        height=600,
        template='plotly_dark'
    )
    
    return fig
