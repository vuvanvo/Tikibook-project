import pandas as pd
import numpy as np
import time
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.ensemble import RandomForestRegressor
import xgboost as xgb
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

class SalesModelComparison:
    """
    Class quản lý việc huấn luyện, đánh giá và so sánh nhiều mô hình hồi quy.
    """

    def __init__(self):
        self.models = {
            'Linear Regression': LinearRegression(),
            'Ridge Regression': Ridge(alpha=1.0),
            'Random Forest': RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1),
            'XGBoost': xgb.XGBRegressor(objective='reg:squarederror', n_estimators=100, random_state=42, n_jobs=-1)
        }
        self.results = {}
        self.trained_models = {}
        self.feature_names = []
        self.X_test = None
        self.y_test = None
        self.scaler = StandardScaler()
        self.le = LabelEncoder()
        self.defaults = {
            'review_count': 0,
            'rating_average': 0,
            'original_price': 0
        }
        self.categories = []

    def preprocess_data(self, df: pd.DataFrame):
        data = df.copy()
        
        # 1. Xử lý Missing & Data Cleaning
        data['review_count'] = data['review_count'].fillna(0)
        data['rating_average'] = data['rating_average'].fillna(data['rating_average'].mean())
        data = data[data['quantity_sold_value'] >= 0]
        
        # 2. Feature Engineering
        data['discount_rate'] = np.where(
            data['original_price'] > 0,
            (data['original_price'] - data['price']) / data['original_price'],
            0
        )
        data['discount_rate'] = data['discount_rate'].clip(0, 1)

        # 3. Encoding Category
        if 'category_name' in data.columns:
            data['category_name'] = data['category_name'].astype(str)
            data['category_encoded'] = self.le.fit_transform(data['category_name'])
            self.categories = list(self.le.classes_)
        else:
            data['category_encoded'] = 0

        # 4. Define Features & Target
        self.feature_names = [
            'price', 'original_price', 'rating_average', 
            'review_count', 'discount_rate', 'category_encoded'
        ]
        
        X = data[self.feature_names].fillna(0)
        y = data['quantity_sold_value']
        
        self.defaults['review_count'] = data['review_count'].median()
        self.defaults['rating_average'] = data['rating_average'].median()
        
        return X, y

    def train_and_compare(self, df: pd.DataFrame, test_size=0.2):
        X, y = self.preprocess_data(df)
        X_scaled = pd.DataFrame(self.scaler.fit_transform(X), columns=self.feature_names)
        X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=test_size, random_state=42)
        
        self.X_test = X_test
        self.y_test = y_test
        self.results = {}
        self.trained_models = {}

        comparison_metrics = []

        for name, model in self.models.items():
            start_time = time.time()
            model.fit(X_train, y_train)
            training_time = time.time() - start_time
            
            self.trained_models[name] = model
            y_pred = np.maximum(model.predict(X_test), 0)
            
            rmse = np.sqrt(mean_squared_error(y_test, y_pred))
            mae = mean_absolute_error(y_test, y_pred)
            r2 = r2_score(y_test, y_pred)
            
            total_actual = np.sum(y_test)
            total_error = np.sum(np.abs(y_test - y_pred))
            accuracy = max(0, 100 * (1 - total_error / total_actual)) if total_actual > 0 else 0
            
            self.results[name] = {
                'y_pred': y_pred, 'RMSE': rmse, 'MAE': mae, 
                'R2': r2, 'Time': training_time, 'Accuracy': accuracy
            }
            
            comparison_metrics.append({
                'Mô hình': name, 'RMSE': rmse, 'MAE': mae, 
                'R2 Score': r2, 'Accuracy (%)': accuracy, 'Training Time (s)': training_time
            })
            
        return pd.DataFrame(comparison_metrics)

    # ==========================================================================
    # CÁC HÀM GIẢ LẬP & TỐI ƯU (ĐÃ SỬA LOGIC)
    # ==========================================================================

    def simulate_sales_prediction(self, model_name, price, discount_percent, review_count, category):
        """
        Dự báo doanh số tại MỘT điểm giá cụ thể.
        Logic: Tính ngược Original Price từ Price và Discount người dùng nhập.
        """
        if model_name not in self.trained_models:
            return None, "Model chưa được huấn luyện."
            
        model = self.trained_models[model_name]
        
        # 1. Tính toán Input Features
        discount_rate = discount_percent / 100.0
        # Tránh chia cho 0
        if discount_rate >= 0.99: discount_rate = 0.99
        
        # Giá gốc = Giá bán / (1 - % Giảm)
        original_price = price / (1 - discount_rate)
        
        try:
            cat_encoded = self.le.transform([category])[0]
        except:
            cat_encoded = 0
            
        input_data = pd.DataFrame([{
            'price': price,
            'original_price': original_price,
            'rating_average': self.defaults.get('rating_average', 4.5),
            'review_count': review_count,
            'discount_rate': discount_rate,
            'category_encoded': cat_encoded
        }])
        
        # 2. Scale và Dự báo
        input_scaled = self.scaler.transform(input_data)
        predicted_quantity = max(0, model.predict(input_scaled)[0])
        predicted_revenue = predicted_quantity * price
        
        return {
            'quantity': predicted_quantity,
            'revenue': predicted_revenue
        }, None
    
    def recommend_optimal_price(self, model_name, original_price, rating, category, min_test_price, max_test_price):
        """
        Gợi ý giá tối ưu bằng cách quét dải giá (Grid Search).
        Logic: Giữ nguyên Original Price, thay đổi Price bán -> Discount Rate thay đổi theo.
        """
        if model_name not in self.trained_models:
            return None, "Model chưa được huấn luyện."

        model = self.trained_models[model_name]
        
        try:
            cat_encoded = self.le.transform([category])[0]
        except:
            cat_encoded = 0

        # Validate range
        if min_test_price >= max_test_price:
            return None, "Giá tối đa phải lớn hơn giá tối thiểu."
            
        # Tạo 100 điểm giá để thử nghiệm
        prices = np.linspace(min_test_price, max_test_price, num=100)
        
        simulation_data = []
        
        for p in prices:
            # QUAN TRỌNG: Discount thay đổi khi giá bán thay đổi, nhưng giá gốc (bìa) cố định
            d_rate = (original_price - p) / original_price
            
            simulation_data.append({
                'price': p,
                'original_price': original_price,
                'rating_average': rating,
                'review_count': self.defaults.get('review_count', 0),
                'discount_rate': d_rate,
                'category_encoded': cat_encoded
            })
            
        df_sim = pd.DataFrame(simulation_data)
        
        # Scale
        X_sim = self.scaler.transform(df_sim[self.feature_names])
        
        # Predict Sales
        pred_sales = model.predict(X_sim)
        pred_sales = np.maximum(pred_sales, 0) # Không âm
        
        df_sim['predicted_sales'] = pred_sales
        df_sim['predicted_revenue'] = df_sim['price'] * df_sim['predicted_sales']
        
        # Tìm điểm tối ưu
        idx_rev = df_sim['predicted_revenue'].idxmax()
        best_rev = df_sim.iloc[idx_rev]
        
        idx_qty = df_sim['predicted_sales'].idxmax()
        best_qty = df_sim.iloc[idx_qty]
        
        return {
            'optimal_revenue': {
                'price': best_rev['price'],
                'sales': best_rev['predicted_sales'],
                'revenue': best_rev['predicted_revenue'],
                'discount': best_rev['discount_rate'] * 100
            },
            'optimal_quantity': {
                'price': best_qty['price'],
                'sales': best_qty['predicted_sales'],
                'revenue': best_qty['predicted_revenue'],
                'discount': best_qty['discount_rate'] * 100
            },
            'simulation_df': df_sim
        }, None

    def plot_optimization_curve(self, df_sim, optimal_revenue_point):
        """
        Vẽ biểu đồ đường cong tối ưu hóa với 2 trục Y (Doanh thu & Số lượng).
        Có chú thích (annotation) tại điểm tối ưu.
        """
        fig = make_subplots(specs=[[{"secondary_y": True}]])

        # 1. Đường Doanh thu (Trục trái)
        fig.add_trace(
            go.Scatter(
                x=df_sim['price'], 
                y=df_sim['predicted_revenue'],
                name="Doanh thu dự kiến",
                line=dict(color='#1565C0', width=3),
                hovertemplate="Giá: %{x:,.0f}đ<br>Doanh thu: %{y:,.0f}đ"
            ),
            secondary_y=False
        )

        # 2. Đường Số lượng (Trục phải)
        fig.add_trace(
            go.Scatter(
                x=df_sim['price'], 
                y=df_sim['predicted_sales'],
                name="Số lượng bán",
                line=dict(color='#66BB6A', width=2, dash='dot'),
                hovertemplate="Giá: %{x:,.0f}đ<br>Bán: %{y:,.0f} sp"
            ),
            secondary_y=True
        )

        # 3. Điểm tối ưu Doanh thu
        opt_price = optimal_revenue_point['price']
        opt_rev = optimal_revenue_point['revenue']
        
        fig.add_trace(
            go.Scatter(
                x=[opt_price], y=[opt_rev],
                mode='markers',
                name='Điểm tối ưu Doanh thu',
                marker=dict(color='#EF5350', size=12, symbol='star'),
                showlegend=False
            ),
            secondary_y=False
        )

        # 4. Annotation (Chú thích)
        fig.add_annotation(
            x=opt_price,
            y=opt_rev,
            text=f"Max Doanh thu<br>{opt_rev/1e6:.1f}M VNĐ<br>@ {opt_price/1e3:.0f}k",
            showarrow=True,
            arrowhead=2,
            arrowcolor="#EF5350",
            bgcolor="rgba(255, 255, 255, 0.8)",
            bordercolor="#EF5350",
            yshift=10
        )

        # Layout
        fig.update_layout(
            title={
                'text': 'Đường cong tối ưu hóa giá bán (Price Elasticity Curve)',
                'y': 0.95, 'x': 0.5, 'xanchor': 'center',
                'font': {'size': 16, 'color': '#1565C0'}
            },
            xaxis_title="Giá bán (VNĐ)",
            template='plotly_white',
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            hovermode="x unified",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            margin=dict(t=80)
        )
        
        fig.update_yaxes(title_text="Doanh thu (VNĐ)", secondary_y=False, showgrid=True, gridcolor='rgba(128,128,128,0.2)')
        fig.update_yaxes(title_text="Số lượng bán (SP)", secondary_y=True, showgrid=False)

        return fig

    def get_category_list(self):
        return self.categories if self.categories else []

    # ==========================================
    # CÁC HÀM TRỰC QUAN HÓA KHÁC (Giữ nguyên style)
    # ==========================================

    def _update_layout_style(self, fig, title):
        fig.update_layout(
            template='plotly_white',
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            title={'text': title, 'y': 0.95, 'x': 0.5, 'xanchor': 'center', 'font': {'size': 16, 'color': '#1565C0'}},
            font={'color': '#2c3e50'},
            margin=dict(l=20, r=20, t=80, b=20)
        )
        return fig

    def plot_metrics_comparison(self):
        metrics_df = pd.DataFrame([{'Model': m, **stats} for m, stats in self.results.items()])
        fig = px.bar(metrics_df, x='Model', y='Accuracy',
                     text_auto='.1f', color='Accuracy', color_continuous_scale='Blues')
        return self._update_layout_style(fig, 'So sánh độ chính xác dự báo (Accuracy %)')

    def plot_performance_heatmap(self):
        if not self.results: return go.Figure()
        metrics_df = pd.DataFrame([{'Model': m, **stats} for m, stats in self.results.items()])
        metrics_cols = ['R2', 'Accuracy', 'RMSE', 'MAE', 'Time']
        df_norm = metrics_df.copy()
        
        for col in ['R2', 'Accuracy']:
            min_val, max_val = df_norm[col].min(), df_norm[col].max()
            df_norm[col] = (df_norm[col] - min_val) / (max_val - min_val) if max_val != min_val else 1.0
        for col in ['RMSE', 'MAE', 'Time']:
            min_val, max_val = df_norm[col].min(), df_norm[col].max()
            df_norm[col] = 1 - (df_norm[col] - min_val) / (max_val - min_val) if max_val != min_val else 1.0
        
        text_matrix = []
        for idx, row in metrics_df.iterrows():
            text_matrix.append([f"{row['R2']:.1%}", f"{row['Accuracy']:.1f}%", f"{row['RMSE']:,.0f}", f"{row['MAE']:,.0f}", f"{row['Time']:.2f}s"])
            
        fig = go.Figure(data=go.Heatmap(
            z=df_norm[metrics_cols].values, x=metrics_cols, y=metrics_df['Model'],
            text=text_matrix, texttemplate="%{text}", textfont={"size": 12}, colorscale='Blues', showscale=False
        ))
        return fig
    def plot_coefficients(self, model_name='Linear Regression'):
        if model_name not in self.trained_models: return go.Figure()
        model = self.trained_models[model_name]
        if not hasattr(model, 'coef_'): return go.Figure()
        
        coef_df = pd.DataFrame({'Feature': self.feature_names, 'Coefficient': model.coef_}).sort_values('Coefficient', ascending=True)
        colors = ['#EF5350' if c < 0 else '#42A5F5' for c in coef_df['Coefficient']]
        fig = go.Figure(go.Bar(x=coef_df['Coefficient'], y=coef_df['Feature'], orientation='h', marker_color=colors, text=coef_df['Coefficient'].apply(lambda x: f"{x:,.2f}"), textposition='auto'))
        fig.add_vline(x=0, line_width=1, line_color='black')
        return self._update_layout_style(fig, f'Hệ số hồi quy: {model_name}')

    def plot_feature_importance(self, model_name='Random Forest'):
        if model_name not in self.trained_models: return go.Figure()
        model = self.trained_models[model_name]
        if not hasattr(model, 'feature_importances_'): return go.Figure()
        
        fi_df = pd.DataFrame({'Feature': self.feature_names, 'Importance': model.feature_importances_}).sort_values('Importance', ascending=True)
        scale = 'Greens' if model_name == 'XGBoost' else 'Blues'
        fig = px.bar(fi_df, x='Importance', y='Feature', orientation='h', title=f'Feature Importance ({model_name})', color='Importance', color_continuous_scale=scale)
        return self._update_layout_style(fig, f'Tầm quan trọng của biến ({model_name})')

    def plot_actual_vs_predicted(self):
        fig = go.Figure()
        n_samples = 500
        indices = np.random.choice(len(self.y_test), min(n_samples, len(self.y_test)), replace=False)
        y_test_sample = self.y_test.iloc[indices]
        min_val, max_val = y_test_sample.min(), y_test_sample.max()
        
        fig.add_trace(go.Scatter(x=[min_val, max_val], y=[min_val, max_val], mode='lines', name='Lý tưởng', line=dict(color='black', dash='dash', width=1)))
        colors = ['#EF5350', '#FFA726', '#42A5F5', '#66BB6A']
        
        for i, (name, res) in enumerate(self.results.items()):
            y_pred_sample = res['y_pred'][indices]
            fig.add_trace(go.Scatter(x=y_test_sample, y=y_pred_sample, mode='markers', name=name, marker=dict(color=colors[i % len(colors)], size=6, opacity=0.6)))
            
        fig.update_layout(xaxis_title='Thực tế (Actual)', yaxis_title='Dự báo (Predicted)', height=500)
        return self._update_layout_style(fig, 'So sánh: thực tế vs dự báo (đa mô hình)')

    def plot_residual_histogram(self):
        fig = go.Figure()
        colors = ['#EF5350', '#FFA726', '#42A5F5', '#66BB6A']
        for i, (name, res) in enumerate(self.results.items()):
            residuals = self.y_test - res['y_pred']
            fig.add_trace(go.Histogram(x=residuals, name=name, opacity=0.5, marker_color=colors[i % len(colors)], xbins=dict(size=None)))
        fig.update_layout(barmode='overlay', xaxis_title='Sai số (Residuals)', yaxis_title='Tần suất', height=450)
        return self._update_layout_style(fig, 'Phân phối sai số dự báo')
