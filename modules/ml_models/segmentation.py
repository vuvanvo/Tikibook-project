import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.cluster import KMeans
from sklearn.tree import DecisionTreeClassifier, export_text
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, silhouette_score, davies_bouldin_score
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np

class ProductSegmentation:
    """
    Class chuyên biệt cho phân khúc sản phẩm.
    Hỗ trợ 3 phương pháp chính:
    1. K-Means Clustering (Unsupervised ML)
    2. RFM Analysis (Rule-based)
    3. Decision Tree Classification (Supervised ML - Explainable)
    """

    def __init__(self):
        self.scaler = StandardScaler()
        self.kmeans_model = None
        self.dt_model = None
        self.data_scaled = None
        self.original_data = None
        self.rfm_data = None
        self.dt_data = None
        self.dt_features = None
        self.features = ['price', 'quantity_sold_value', 'rating_average', 'review_count']

    # ==========================================================================
    # PHẦN 1: K-MEANS CLUSTERING
    # ==========================================================================
    
    def preprocess_data(self, df: pd.DataFrame):
        """Chuẩn bị dữ liệu cho K-Means."""
        data = df.copy()
        
        for col in self.features:
            if col in data.columns:
                data[col] = data[col].fillna(0)

        # Log Transformation
        data['log_price'] = np.log1p(data['price'])
        data['log_quantity'] = np.log1p(data['quantity_sold_value'])
        data['log_review'] = np.log1p(data['review_count'])
        
        X = data[['log_price', 'log_quantity', 'rating_average', 'log_review']].copy()
        
        self.data_scaled = pd.DataFrame(self.scaler.fit_transform(X), columns=X.columns)
        self.original_data = data 
        
        return self.data_scaled

    def calculate_elbow_method(self, max_k=10):
        """Vẽ biểu đồ khuỷu tay để tìm K tối ưu."""
        if self.data_scaled is None: raise ValueError("Chưa chạy preprocess_data()!")

        inertia = []
        K_range = range(1, max_k + 1)

        for k in K_range:
            kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
            kmeans.fit(self.data_scaled)
            inertia.append(kmeans.inertia_)

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=list(K_range), y=inertia,
            mode='lines+markers',
            marker=dict(size=8, color='#6366F1'),
            line=dict(width=3, color='#6366F1'),
            name='Inertia'
        ))

        fig.update_layout(
            title=dict(text='Phương pháp khuỷu tay (elbow method)', font=dict(color='#1565C0'),xanchor="center"),
            xaxis_title='Số lượng cụm (k)',
            yaxis_title='Độ biến thiên (inertia)',
            template='plotly_white',
            height=400,
            hovermode="x unified",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)'
        )
        return fig

    def run_kmeans(self, k_clusters=4):
        """Chạy thuật toán K-Means."""
        if self.data_scaled is None: raise ValueError("Chưa chạy preprocess_data()!")

        self.kmeans_model = KMeans(n_clusters=k_clusters, random_state=42, n_init=10)
        clusters = self.kmeans_model.fit_predict(self.data_scaled)
        
        self.original_data['Cluster'] = clusters
        self.data_scaled['Cluster'] = clusters
        self.original_data['Cluster_Label'] = self.original_data['Cluster'].apply(lambda x: f'Nhóm {x}')
        
        return self.original_data

    def plot_scatter_clusters(self):
        """Vẽ biểu đồ phân tán phân bố cụm."""
        if 'Cluster' not in self.original_data.columns: raise ValueError("Chưa chạy run_kmeans()!")

        fig = px.scatter(
            self.original_data,
            x='price', y='quantity_sold_value',
            color='Cluster_Label',
            title='Phân bố các nhóm sản phẩm (giá vs lượng bán)',
            labels={'price': 'Giá bán (VND)', 'quantity_sold_value': 'Số lượng bán', 'Cluster_Label': 'Phân cụm'},
            hover_data=['name', 'rating_average'],
            color_discrete_sequence=px.colors.qualitative.Bold,
            opacity=0.7,
            log_x=True, log_y=True
        )
        fig.update_layout(
            template='plotly_white', 
            height=500,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            title=dict(x=0.5,xanchor="center", font=dict(color='#1565C0'))
        )
        return fig

    def plot_snake_plot(self):
        """Vẽ biểu đồ snake plot để định danh nhóm."""
        if 'Cluster' not in self.data_scaled.columns: raise ValueError("Chưa chạy run_kmeans()!")

        df_melt = pd.melt(
            self.data_scaled.reset_index(),
            id_vars=['Cluster'],
            value_vars=['log_price', 'log_quantity', 'rating_average', 'log_review'],
            var_name='Metric', value_name='Value'
        )
        
        metric_map = {'log_price': 'Giá', 'log_quantity': 'Sức bán', 'rating_average': 'Đánh giá', 'log_review': 'Tương tác'}
        df_melt['Metric'] = df_melt['Metric'].map(metric_map)

        snake_data = df_melt.groupby(['Cluster', 'Metric'])['Value'].mean().reset_index()
        snake_data['Cluster_Label'] = snake_data['Cluster'].apply(lambda x: f'Nhóm {x}')

        fig = px.line(
            snake_data, x='Metric', y='Value', color='Cluster_Label',
            title='Đặc tính từng nhóm (đã chuẩn hóa)',
            markers=True,
            color_discrete_sequence=px.colors.qualitative.Bold
        )
        fig.update_layout(
            template='plotly_white', 
            height=450, 
            yaxis_title="Thấp <--- TB (0) ---> Cao",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            title=dict(x=0.5,xanchor="center", font=dict(color='#1565C0'))
        )
        fig.add_hline(y=0, line_dash="dash", line_color="gray", annotation_text="Trung bình thị trường")
        return fig

    def get_cluster_summary(self):
        """Bảng thống kê K-Means."""
        if 'Cluster' not in self.original_data.columns: return None
        return self.original_data.groupby('Cluster_Label').agg({
            'price': 'mean', 'quantity_sold_value': 'mean', 'rating_average': 'mean', 'id': 'count'
        }).rename(columns={'price': 'Giá TB', 'quantity_sold_value': 'Lượng bán TB', 'id': 'Số SP'}).round(1)

    # ==========================================================================
    # PHẦN 2: RFM ANALYSIS
    # ==========================================================================

    def calculate_rfm(self, df: pd.DataFrame):
        """Tính toán chỉ số RFM."""
        data = df.copy()
        
        if 'revenue' not in data.columns:
            data['revenue'] = data['price'] * data['quantity_sold_value']
        
        data['quantity_sold_value'] = data['quantity_sold_value'].fillna(0)
        data['review_count'] = data['review_count'].fillna(0)

        try:
            data['M_Score'] = pd.qcut(data['revenue'].rank(method='first'), 5, labels=[1, 2, 3, 4, 5]).astype(int)
            data['F_Score'] = pd.qcut(data['quantity_sold_value'].rank(method='first'), 5, labels=[1, 2, 3, 4, 5]).astype(int)
            data['R_Score'] = pd.qcut(data['review_count'].rank(method='first'), 5, labels=[1, 2, 3, 4, 5]).astype(int)
        except ValueError:
            data['M_Score'] = 3
            data['F_Score'] = 3
            data['R_Score'] = 3

        def segment_logic(row):
            m, f = row['M_Score'], row['F_Score']
            if m == 5 and f == 5: return 'Champions (Chủ lực)'
            elif m >= 4 and f >= 4: return 'Potential (Tiềm năng)'
            elif m >= 4 and f <= 3: return 'High Margin (Lãi cao)'
            elif m <= 2 and f >= 4: return 'Low Margin (Mồi câu)'
            elif m <= 2 and f <= 2: return 'Concern (Cần cải thiện)'
            else: return 'Standard (Tiêu chuẩn)'

        data['Segment'] = data.apply(segment_logic, axis=1)
        self.rfm_data = data
        return self.rfm_data

    def plot_rfm_distribution(self):
        """Biểu đồ treemap phân bố nhóm sản phẩm."""
        if self.rfm_data is None: raise ValueError("Chưa chạy calculate_rfm()!")

        summary = self.rfm_data.groupby('Segment').agg({'id': 'count', 'revenue': 'sum'}).reset_index()
        summary.columns = ['Segment', 'Product Count', 'Total Revenue']

        color_map = {
            'Champions (Chủ lực)': '#10B981', 'Potential (Tiềm năng)': '#3B82F6',
            'High Margin (Lãi cao)': '#8B5CF6', 'Low Margin (Mồi câu)': '#F59E0B',
            'Concern (Cần cải thiện)': '#EF4444', 'Standard (Tiêu chuẩn)': '#6B7280'
        }

        fig = px.treemap(
            summary, path=['Segment'], values='Product Count', color='Segment',
            color_discrete_map=color_map,
            title='Cơ cấu danh mục sản phẩm (theo số lượng)',
            hover_data=['Total Revenue']
        )
        fig.update_traces(
            textinfo="label+value+percent entry", textfont=dict(size=14),
            hovertemplate='<b>%{label}</b><br>Số lượng: %{value}<br>Doanh thu: %{customdata[0]:,.0f}đ'
        )
        fig.update_layout(
            template='plotly_white', height=450,
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
            title=dict(x=0.5, xanchor="center", font=dict(color='#1565C0'))
        )
        return fig

    def plot_fm_matrix(self):
        x_max = self.rfm_data['quantity_sold_value'].max()
        """Biểu đồ ma trận sức mua vs doanh thu."""
        if self.rfm_data is None: raise ValueError("Chưa chạy calculate_rfm()!")

        color_map = {
            'Champions (Chủ lực)': '#10B981', 'Potential (Tiềm năng)': '#3B82F6',
            'High Margin (Lãi cao)': '#8B5CF6', 'Low Margin (Mồi câu)': '#F59E0B',
            'Concern (Cần cải thiện)': '#EF4444', 'Standard (Tiêu chuẩn)': '#9CA3AF'
        }

        fig = px.scatter(
            self.rfm_data, x='quantity_sold_value', y='revenue', color='Segment',
            title='Ma trận F-M: định vị sức mua & doanh thu',
            labels={'quantity_sold_value': 'Số lượng bán (frequency)', 'revenue': 'Tổng doanh thu (monetary)', 'Segment': 'Phân khúc'},
            color_discrete_map=color_map, hover_data=['name', 'price'],
            opacity=0.6, log_x=True, log_y=True
        )
        fig.add_hline(y=self.rfm_data['revenue'].median(), line_dash="dot", line_color="gray", annotation_text="Median Revenue")
        fig.add_vline(x=self.rfm_data['quantity_sold_value'].median(), line_dash="dot", line_color="gray", annotation_text="Median Quantity")

        fig.update_layout(
            template='plotly_white', height=550, legend=dict(orientation="h", y=1.1),
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
            title=dict(x=0.5, xanchor="center", font=dict(color='#1565C0')),
        )

        return fig

    def plot_pareto_analysis(self):
        """Biểu đồ phân tích Pareto."""
        if self.rfm_data is None: raise ValueError("Chưa chạy calculate_rfm()!")

        df_pareto = self.rfm_data.sort_values('revenue', ascending=False).reset_index(drop=True)
        df_pareto['cumulative_revenue'] = df_pareto['revenue'].cumsum()
        total_revenue = df_pareto['revenue'].sum()
        df_pareto['cumulative_percentage'] = (df_pareto['cumulative_revenue'] / total_revenue) * 100
        df_pareto['product_percentage'] = ((df_pareto.index + 1) / len(df_pareto)) * 100

        indices = np.linspace(0, len(df_pareto)-1, 100).astype(int)
        plot_data = df_pareto.loc[indices]

        fig = make_subplots(specs=[[{"secondary_y": True}]])
        fig.add_trace(go.Scatter(
            x=plot_data['product_percentage'], y=plot_data['cumulative_percentage'],
            name='Doanh thu tích lũy (%)', fill='tozeroy', mode='lines',
            line=dict(color="#9AD0F2", width=3)
        ), secondary_y=False)

        fig.add_hline(y=80, line_dash="dash", line_color="#EF4444", annotation_text="Ngưỡng 80%")
        
        try:
            cutoff_idx = df_pareto[df_pareto['cumulative_percentage'] >= 80].index[0]
            cutoff_pct = (cutoff_idx / len(df_pareto)) * 100
            fig.add_vline(x=cutoff_pct, line_dash="dash", line_color="#EF4444", annotation_text=f"Top {cutoff_pct:.1f}% SP")
        except: pass

        fig.update_layout(
            title='Phân tích pareto (quy luật 80/20)',
            xaxis_title='% số lượng sản phẩm', yaxis_title='% doanh thu tích lũy',
            template='plotly_white', height=450, hovermode="x unified",
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
            title_font=dict(color='#1565C0'), title_x=0.5
        )
        return fig

    # ==========================================================================
    # PHẦN 3: DECISION TREE
    # ==========================================================================

    def perform_decision_tree(self, df: pd.DataFrame, target_col='revenue_class', max_depth=3):
        """Huấn luyện cây quyết định."""
        data = df.copy()
        
        if 'revenue' not in data.columns:
            data['revenue'] = data['price'] * data['quantity_sold_value']
            
        data['revenue'] = data['revenue'].fillna(0)
        
        try:
            data['revenue_class'] = pd.qcut(data['revenue'], q=3, labels=['Low', 'Medium', 'High'])
        except ValueError:
            data['revenue_class'] = 'Medium'

        data['name_len'] = data['name'].astype(str).apply(len)
        data['discount_rate'] = (data['original_price'] - data['price']) / data['original_price']
        data['discount_rate'] = data['discount_rate'].fillna(0).clip(0, 1)
        
        self.dt_features = ['price', 'rating_average', 'review_count', 'discount_rate', 'name_len']
        
        for col in self.dt_features:
            data[col] = data[col].fillna(0)
            
        X = data[self.dt_features]
        y = data['revenue_class']
        
        self.dt_model = DecisionTreeClassifier(max_depth=max_depth, random_state=42)
        self.dt_model.fit(X, y)
        
        data['predicted_class'] = self.dt_model.predict(X)
        self.dt_data = data
        
        return {
            'accuracy': accuracy_score(y, data['predicted_class']),
            'classes': self.dt_model.classes_
        }

    def plot_feature_importance(self):
        """Biểu đồ tầm quan trọng của các yếu tố."""
        if self.dt_model is None: raise ValueError("Chưa chạy perform_decision_tree()!")
        
        importance = pd.DataFrame({
            'Feature': self.dt_features,
            'Importance': self.dt_model.feature_importances_
        }).sort_values('Importance', ascending=True)
        
        fig = px.bar(
            importance, x='Importance', y='Feature', orientation='h',
            title='Tầm quan trọng của các yếu tố (feature importance)',
            color='Importance', color_continuous_scale='Blues'
        )
        
        fig.update_layout(
            template='plotly_white', height=400,
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
            title=dict(x=0.5,xanchor="center", font=dict(color='#1565C0')),
            xaxis_title="Mức độ quan trọng (0-1)",
            yaxis_title="Yếu tố"
        )
        return fig

    def get_decision_rules_text(self):
        """Trích xuất luật quyết định."""
        if self.dt_model is None: return "Chưa có mô hình."
        return export_text(self.dt_model, feature_names=self.dt_features)

    def plot_key_thresholds(self):
        """Biểu đồ hộp hiển thị ngưỡng quyết định."""
        if self.dt_model is None: raise ValueError("Chưa chạy perform_decision_tree()!")
        
        importances = self.dt_model.feature_importances_
        top_indices = np.argsort(importances)[-2:]
        top_features = [self.dt_features[i] for i in top_indices]
        
        fig = make_subplots(rows=1, cols=2, subplot_titles=[f'Phân bố {f}' for f in top_features])
        colors = {'Low': '#EF4444', 'Medium': '#F59E0B', 'High': '#10B981'}
        
        for i, feature in enumerate(top_features):
            for label in ['Low', 'Medium', 'High']:
                subset = self.dt_data[self.dt_data['revenue_class'] == label]
                fig.add_trace(go.Box(
                    y=subset[feature], name=label, 
                    marker_color=colors.get(label, 'grey'),
                    boxpoints='outliers'
                ), row=1, col=i+1)
                
        fig.update_layout(
            title=dict(text='Ngưỡng quyết định quan trọng (thresholds)', x=0.5, xanchor="center",font=dict(color='#1565C0')),
            template='plotly_white', height=450,
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
            showlegend=False
        )
        return fig

    def plot_decision_scatter(self):
        """Biểu đồ phân tán phân nhóm theo Decision Tree."""
        if self.dt_data is None: raise ValueError("Chưa chạy perform_decision_tree()!")
        
        importances = self.dt_model.feature_importances_
        top_indices = np.argsort(importances)[-2:]
        f1, f2 = self.dt_features[top_indices[1]], self.dt_features[top_indices[0]]

        color_map = {'Low': '#EF4444', 'Medium': '#F59E0B', 'High': '#10B981'}

        fig = px.scatter(
            self.dt_data, x=f2, y=f1, color='predicted_class',
            title=f'Phân nhóm sản phẩm theo cây quyết định ({f2} vs {f1})',
            color_discrete_map=color_map,
            opacity=0.6, log_x=True, log_y=True,
            hover_data=['name']
        )
        
        fig.update_layout(
            template='plotly_white', height=500,
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
            title=dict(x=0.5,xanchor="center", font=dict(color='#1565C0'))
        )
        return fig

    # ==========================================================================
    # PHẦN 4: SO SÁNH (MỚI)
    # ==========================================================================

    def compare_segmentation_methods(self):
        """
        So sánh 3 phương pháp phân khúc dựa trên các chỉ số định lượng và định tính.
        Trả về: DataFrame so sánh và Biểu đồ Radar.
        """
        results = []
        
        # Dữ liệu chuẩn để tính toán metric (sử dụng data scaled từ K-Means)
        X = None
        if self.data_scaled is not None:
            X = self.data_scaled
        elif self.original_data is not None:
            X = self.preprocess_data(self.original_data)
            
        if X is None:
            return pd.DataFrame(), go.Figure()

        # 1. Đánh giá K-Means
        if self.original_data is not None and 'Cluster' in self.original_data.columns:
            labels = self.original_data['Cluster']
            if len(set(labels)) > 1:
                sil = silhouette_score(X, labels)
                db = davies_bouldin_score(X, labels)
                results.append({
                    'Mô hình': 'K-Means',
                    'Độ tách biệt (Silhouette)': sil,
                    'Độ gọn (Davies-Bouldin)': db,
                    'Dễ giải thích': 6,
                    'Khả năng hành động': 7
                })

        # 2. Đánh giá RFM
        if self.rfm_data is not None and 'Segment' in self.rfm_data.columns:
            le = LabelEncoder()
            labels = le.fit_transform(self.rfm_data['Segment'])
            if len(labels) == len(X) and len(set(labels)) > 1:
                sil = silhouette_score(X, labels)
                db = davies_bouldin_score(X, labels)
                results.append({
                    'Mô hình': 'RFM Analysis',
                    'Độ tách biệt (Silhouette)': sil,
                    'Độ gọn (Davies-Bouldin)': db,
                    'Dễ giải thích': 9,
                    'Khả năng hành động': 10
                })

        # 3. Đánh giá Decision Tree
        if self.dt_data is not None and 'predicted_class' in self.dt_data.columns:
            le = LabelEncoder()
            labels = le.fit_transform(self.dt_data['predicted_class'])
            if len(labels) == len(X) and len(set(labels)) > 1:
                sil = silhouette_score(X, labels)
                db = davies_bouldin_score(X, labels)
                results.append({
                    'Mô hình': 'Decision Tree',
                    'Độ tách biệt (Silhouette)': sil,
                    'Độ gọn (Davies-Bouldin)': db,
                    'Dễ giải thích': 8,
                    'Khả năng hành động': 8
                })

        if not results:
            return pd.DataFrame(), go.Figure()

        df_results = pd.DataFrame(results).set_index('Mô hình')
        
        # --- Vẽ Radar Chart ---
        plot_data = df_results.copy()
        
        # Normalize metrics for Radar (0-10 scale)
        # Silhouette: (-0.1 -> 0.6) mapped to (0 -> 10) roughly
        plot_data['Độ tách biệt'] = ((plot_data['Độ tách biệt (Silhouette)'] + 0.1) / 0.7 * 10).clip(0, 10)
        
        # DB Index: Lower is better. (0.5 -> 3.0) mapped to (10 -> 0)
        plot_data['Độ gọn'] = (10 - plot_data['Độ gọn (Davies-Bouldin)'] * 2).clip(0, 10)
        
        categories = ['Độ tách biệt', 'Độ gọn', 'Dễ giải thích', 'Khả năng hành động']
        
        fig = go.Figure()
        colors = ['#6366F1', '#10B981', '#F59E0B']
        
        for i, (idx, row) in enumerate(plot_data.iterrows()):
            values = [row.get(c, 0) for c in ['Độ tách biệt', 'Độ gọn', 'Dễ giải thích', 'Khả năng hành động']]
            values += [values[0]] # Close loop
            
            fig.add_trace(go.Scatterpolar(
                r=values,
                theta=categories + [categories[0]],
                fill='toself',
                name=idx,
                line_color=colors[i % len(colors)]
            ))
            
        fig.update_layout(
            polar=dict(
                radialaxis=dict(visible=True, range=[0, 10]),
            ),
            title=dict(text='So sánh đa chiều các phương pháp', x=0.5, xanchor="center", font=dict(color='#1565C0')),
            template='plotly_white',
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            height=450
        )
        
        return df_results, fig
