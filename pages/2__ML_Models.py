"""
Machine Learning Analytics Dashboard
=======================================
Advanced AI models for price optimization and market intelligence
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import sys
import os
from plotly.subplots import make_subplots
# Page configuration
st.set_page_config(
    page_title="ML Models - AI Intelligence",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded"
)

# Import ML models
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

try:
    from modules.ml_models.price_optimizer import PriceOptimizer
    from modules.ml_models.segmentation import ProductSegmentation
    from modules.ml_models.modeling import SalesModelComparison
    import modules.ml_models.chien_luoc_gia as strategy_logic
except ImportError as e:
    st.error(f"Lỗi import modules: {str(e)}")

# Professional CSS - Pastel Blue Theme
st.markdown("""
<style>
    /* Reset và Base Styling */
    * {
        box-sizing: border-box;
    }
    
    /* Professional PASTEL BLUE background */
    .main, .stApp {
        background: linear-gradient(135deg, #F0F8FF 0%, #E3F2FD 50%, #BBDEFB 100%) !important;
        min-height: 100vh;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        color: #2c3e50 !important;
    }
    
    /* Text Coloring */
    .stApp *, .main * {
        color: #2c3e50;
    }
    
    h1, h2, h3, h4, h5, h6 {
        color: #1565C0 !important;
    }
    
    /* Analysis Cards */
    .analysis-card {
        background: #ffffff;
        border-radius: 20px;
        padding: 2rem;
        margin: 1rem 0;
        box-shadow: 0 4px 20px rgba(33, 150, 243, 0.05);
        border: 1px solid #E3F2FD;
    }
    
    /* Button styling */
    .stButton > button {
        background: linear-gradient(135deg, #42A5F5 0%, #1976D2 100%) !important;
        color: #ffffff !important;
        border: none;
        border-radius: 10px;
        padding: 0.75rem 1.5rem;
        font-weight: 600;
        transition: all 0.3s ease;
        width: 100%;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(33, 150, 243, 0.3);
    }
    
    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: #ffffff !important;
        border-right: 1px solid #E3F2FD;
    }
    
    /* Custom Metric */
    div[data-testid="metric-container"] {
        background-color: white;
        border: 1px solid #E3F2FD;
        padding: 10px;
        border-radius: 10px;
        text-align: center;
        box-shadow: 0 2px 5px rgba(0,0,0,0.05);
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    """Load processed data"""
    try:
        return pd.read_csv("data/processed/clean_products_data.csv")
    except FileNotFoundError:
        st.error("Không tìm thấy dữ liệu. Vui lòng kiểm tra lại đường dẫn.")
        return None

@st.cache_resource
def initialize_models():
    """Initialize ML models"""
    return {
        'price_optimizer': PriceOptimizer() if 'PriceOptimizer' in globals() else None,
        'product_segmentation': ProductSegmentation() if 'ProductSegmentation' in globals() else None,
        'sales_comparison': SalesModelComparison() if 'SalesModelComparison' in globals() else None
    }

def create_bright_chart(fig, title=""):
    """Apply blue theme colors to charts"""
    colors = ['#42A5F5', '#64B5F6', '#90CAF9', '#2196F3', '#1E88E5', 
              '#1565C0', '#0D47A1', '#82B1FF', '#448AFF', '#2979FF']
    
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        title={
            'text': title,
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 16, 'color': '#1565C0', 'family': 'Arial, sans-serif'}
        },
        xaxis={'gridcolor': 'rgba(128, 128, 128, 0.2)', 'tickfont': {'color': '#2c3e50'}},
        yaxis={'gridcolor': 'rgba(128, 128, 128, 0.2)', 'tickfont': {'color': '#2c3e50'}},
        legend={'font': {'color': '#2c3e50'}},
        font={'color': '#2c3e50'}
    )
    for i, trace in enumerate(fig.data):
        if hasattr(trace, 'marker'):
            trace.marker.color = colors[i % len(colors)]
    return fig

# ==============================================================================
# MAIN SCRIPT EXECUTION
# ==============================================================================

# 1. Header & Setup
df = load_data()
models = initialize_models()

# 2. Sidebar Navigation
st.sidebar.markdown("""
<div style="background: linear-gradient(135deg, #42A5F5, #1976D2); padding: 1rem; border-radius: 10px; margin-bottom: 1rem; box-shadow: 0 4px 10px rgba(66, 165, 245, 0.3);">
    <h3 style="color: white !important; text-align: center; margin: 0;">APPLY MODELS</h3>
</div>
""", unsafe_allow_html=True)

model_option = st.sidebar.selectbox(
    "Chọn module AI:",
    [
        "Models và chiến lược giá",
        "Phân khúc thị trường và chiến lược"
    ]
)

# 3. Logic điều hướng (If/Else Structure)

if model_option == "Models và chiến lược giá":
    # --------------------------------------------------------------------------
    # MODULE A: MODEL COMPARISON (Tất cả trong 1 trang)
    # --------------------------------------------------------------------------
    st.markdown("""
    <div style="background: linear-gradient(135deg, #ffffff 0%, #E3F2FD 100%); padding: 2rem; border-radius: 20px; margin-bottom: 2rem; text-align: center; border: 1px solid #BBDEFB;">
        <h1 style="color: #1565C0; margin: 0;">MACHINE LEARNING MODELS</h1>
        <p style="color: #546E7A; font-size: 1.1rem; margin-top: 0.5rem;">
            Chạy và so sánh hiệu suất của các thuật toán: random forest, xgboost, linear regression, ridge regression
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Lấy model so sánh từ session state hoặc khởi tạo mới
    comp_model = models.get('sales_comparison')
    
    if comp_model:
        col_btn, col_info = st.columns([1, 3])

        if st.button("**RUN MODEL**", type="primary"):
            st.session_state['run_comparison'] = True
        
        if st.session_state.get('run_comparison'):
            with st.spinner("Đang huấn luyện và so sánh các mô hình..."):
                # Huấn luyện và lấy kết quả
                metrics_df = comp_model.train_and_compare(df)
            
            # 1. Bảng chỉ số
            st.markdown("""
            <div style="margin-top: 3rem;">
                <h2 style="text-align: center; margin-bottom: 2rem; color: #42A5F5;">
                    Bảng chỉ số hiệu suất
                </h2>
            </div>
            """, unsafe_allow_html=True)
            st.markdown("Bảng dưới đây hiển thị các chỉ số hiệu suất của mô hình. **Màu xanh** biểu thị giá trị tốt nhất trong cột.")
            
            # --- XỬ LÝ AN TOÀN CHO CỘT DỮ LIỆU ---
            cols_max = [c for c in ['R2 Score', 'Accuracy (%)'] if c in metrics_df.columns]
            cols_min = [c for c in ['RMSE', 'MAE', 'Training Time (s)'] if c in metrics_df.columns]
            
            format_dict = {
                'RMSE': '{:,.0f}',
                'MAE': '{:,.0f}',
                'R2 Score': '{:.2%}',
                'Accuracy (%)': '{:.1f}%',
                'Training Time (s)': '{:.3f}'
            }
            active_format = {k: v for k, v in format_dict.items() if k in metrics_df.columns}

            st.dataframe(
                metrics_df.style
                .highlight_max(subset=cols_max, color='#C8E6C9', axis=0) 
                .highlight_min(subset=cols_min, color='#C8E6C9', axis=0) 
                .format(active_format),
                use_container_width=True
            )
            
            # 2. Biểu đồ Heatmap & Accuracy
            col_heatmap, col_acc = st.columns(2)
            
            with col_heatmap:
                st.markdown("""
                <div>
                    <h4 style="text-align: center; color: #64B5F6; font-size: 20px;">
                        Bảng nhiệt hiệu suất tổng thể
                    </h4>
                </div>
                """, unsafe_allow_html=True)
                try:
                    fig_heat = comp_model.plot_performance_heatmap()
                    st.plotly_chart(fig_heat, use_container_width=True)
                except Exception as e:
                    st.warning("Đang cập nhật biểu đồ heatmap...")

            with col_acc:
                st.markdown("""
                <div>
                    <h4 style="text-align: center; color: #64B5F6; font-size: 20px;">
                        So sánh độ chính xác (Accuracy %)
                    </h4>
                </div>
                """, unsafe_allow_html=True)
                try:
                    fig_metrics = comp_model.plot_metrics_comparison()
                    st.plotly_chart(fig_metrics, use_container_width=True)
                except Exception as e:
                    st.info("Biểu đồ Accuracy chưa sẵn sàng.")
            
            # 3. Biểu đồ Thực tế vs Dự báo
            st.markdown("""
            <div style="margin-top: 3rem;">
                <h2 style="text-align: center; margin-bottom: 2rem; color: #42A5F5;">
                    Biểu đồ so sánh giá trị thực tế và dự báo
                </h2>
            </div>
            """, unsafe_allow_html=True)
            st.markdown(
                        """
                        <div style='text-align: center; font-style: italic; color: gray; font-size: medium;'>
                            Đánh giá độ chính xác của dự đoán so với giá trị thực tế trên tập kiểm tra.
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
            fig_avp = comp_model.plot_actual_vs_predicted()
            st.plotly_chart(fig_avp, use_container_width=True)
            
            # 4. Biểu đồ Sai số
            st.markdown("""
            <div style="margin-top: 3rem;">
                <h2 style="text-align: center; margin-bottom: 2rem; color: #42A5F5;">
                     Phân phối sai số dự báo
                </h2>
            </div>
            """, unsafe_allow_html=True)
            st.markdown(
                        """
                        <div style='text-align: center; font-style: italic; color: gray; font-size: medium;'>
                            Kiểm tra xem sai số có phân phối chuẩn quanh mức 0 hay không.
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
            fig_resid = comp_model.plot_residual_histogram()
            st.plotly_chart(fig_resid, use_container_width=True)
            
            # 5. Đặc trưng quan trọng & Hệ số
            st.markdown("""
            <div style="margin-top: 3rem;">
                <h2 style="text-align: center; margin-bottom: 2rem; color: #42A5F5;">
                    Phân tích chi tiết mô hình
                </h2>
            </div>
            """, unsafe_allow_html=True)
            
            tab_tree, tab_linear = st.tabs(["Mô hình tuyến tính (Linear)", "Mô hình cây (Tree-based)"])
            
            with tab_tree:
                st.markdown("""
                <div>
                    <h4 style="text-align: center; color: #64B5F6; font-size: 28px;">
                        Tầm quan trọng của biến (Feature Importance)
                    </h4>
                </div>
                <div style='text-align: center; font-style: italic; color: gray; font-size: medium;'>
                    Yếu tố nào ảnh hưởng lớn nhất đến dự báo doanh số?
                </div>
                """, unsafe_allow_html=True)
                col_rf, col_xgb = st.columns(2)
                with col_rf:
                    fig_imp_rf = comp_model.plot_feature_importance('Random Forest')
                    st.plotly_chart(fig_imp_rf, use_container_width=True)
                with col_xgb:
                    fig_imp_xgb = comp_model.plot_feature_importance('XGBoost')
                    st.plotly_chart(fig_imp_xgb, use_container_width=True)

            with tab_linear:
                st.markdown("""
                <div>
                    <h4 style="text-align: center; color: #64B5F6; font-size: 28px;">
                        Hệ số hồi quy (Coefficients)
                    </h4>
                </div>
                <div style='text-align: center; font-style: italic; color: gray; font-size: medium;'>
                    Mức độ tác động tích cực/tiêu cực của từng biến.
                </div>
                """, unsafe_allow_html=True)
                col_lr, col_ridge = st.columns(2)
                with col_lr:
                    fig_coef_lr = comp_model.plot_coefficients('Linear Regression')
                    st.plotly_chart(fig_coef_lr, use_container_width=True)
                with col_ridge:
                    fig_coef_ridge = comp_model.plot_coefficients('Ridge Regression')
                    st.plotly_chart(fig_coef_ridge, use_container_width=True)
                
            # ======================================================
            # PHẦN GIẢ LẬP DỰ BÁO (UPDATED)
            # ======================================================
            st.markdown("""
            <div>
                <h3 style="color: #1565C0; margin-top: 0; text-align: center;">Công cụ giả lập và tối ưu giá - Simulator</h3>
                <p style="text-align: center; color: #546E7A;">Dự báo doanh số và tìm mức giá tốt nhất cho sản phẩm của bạn</p>
            </div>
            """, unsafe_allow_html=True)
            
            if not comp_model.trained_models:
                st.warning("⚠️ Vui lòng chạy 'RUN MODEL' ở trên trước khi sử dụng công cụ giả lập.")
            else:
                # --- Lấy danh mục chung ---
                cat_list = comp_model.get_category_list()
                if not cat_list: cat_list = ["Chưa có danh mục"]

                # Chọn Option
                sim_option = st.radio(
                    "Chọn mục tiêu giả lập:",
                    ["Dự báo doanh thu", "Gợi ý giá bán tối ưu"],
                    horizontal=True
                )

                # ===============================================
                # OPTION 1: DỰ BÁO DOANH THU
                # ===============================================
                if sim_option == "Dự báo doanh thu":
                    col_m1, col_m2 = st.columns(2)
                    with col_m1:
                        sim_model = st.selectbox("Chọn mô hình dự báo", list(comp_model.trained_models.keys()), key="sim_model_1")
                    with col_m2:
                        sim_category = st.selectbox("Chọn thể loại sách", cat_list, key="sim_cat_1")

                    st.markdown("#### Nhập thông số sản phẩm:")
                    col_in1, col_in2, col_in3 = st.columns(3)
                    
                    with col_in1:
                        sim_price = st.number_input("Giá bán (VNĐ)", min_value=1000, value=100000, step=5000, help="Giá người mua phải trả")
                    with col_in2:
                        sim_discount = st.slider("Mức giảm giá (%)", 0, 99, 10, key="sim_disc_1")
                    with col_in3:
                        sim_review_count = st.number_input("Số lượng review mong muốn", min_value=0, value=50, step=10)

                    if st.button("Chạy dự báo", type="primary", use_container_width=True):
                        # Gọi hàm simulate_sales_prediction
                        pred_val, error = comp_model.simulate_sales_prediction(
                            model_name=sim_model,
                            price=sim_price,
                            discount_percent=sim_discount,
                            review_count=sim_review_count,
                            category=sim_category
                        )
                        
                        if error:
                            st.error(error)
                        else:
                            qty = pred_val['quantity']
                            rev = pred_val['revenue']
                            
                            col_res1, col_res2 = st.columns(2)
                            with col_res1:
                                st.markdown(f"""
                                <div style="text-align: center; border: 1px solid #E0E0E0; border-radius: 10px; padding: 15px; background-color: #F8F9FA;">
                                    <h4 style="color: #546E7A; margin: 0;">Số lượng bán dự kiến</h4>
                                    <h1 style="color: #42A5F5; font-size: 2.5em; margin: 10px 0;">{qty:,.0f}</h1>
                                    <p>sản phẩm</p>
                                </div>
                                """, unsafe_allow_html=True)
                            with col_res2:
                                st.markdown(f"""
                                <div style="text-align: center; border: 1px solid #E0E0E0; border-radius: 10px; padding: 15px; background-color: #F8F9FA;">
                                    <h4 style="color: #546E7A; margin: 0;">Doanh thu dự kiến</h4>
                                    <h1 style="color: #1565C0; font-size: 2.5em; margin: 10px 0;">{rev:,.0f}</h1>
                                    <p>VNĐ</p>
                                </div>
                                """, unsafe_allow_html=True)

                # ===============================================
                # OPTION 2: GỢI Ý GIÁ TỐI ƯU
                # ===============================================
                elif sim_option == "Gợi ý giá bán tối ưu":
                    col_m1, col_m2 = st.columns(2)
                    with col_m1:
                        sim_model_opt = st.selectbox("Chọn mô hình dự báo", list(comp_model.trained_models.keys()), key="sim_model_2")
                    with col_m2:
                        sim_category_opt = st.selectbox("Chọn thể loại sách", cat_list, key="sim_cat_2")

                    col_opt1, col_opt2 = st.columns(2)
                    
                    with col_opt1:
                        rec_original_price = st.number_input("Giá bìa/Giá gốc (VNĐ)", min_value=10000, value=200000, step=5000, help="Giá niêm yết trên bìa sách")
                        rec_rating = st.slider("Rating giả định (Sao)", 1.0, 5.0, 4.5, 0.1, key="sim_rating_2")
                    
                    with col_opt2:
                        st.markdown("**Phạm vi giá bán thử nghiệm (VNĐ):**")
                        c_min, c_max = st.columns(2)
                        with c_min:
                            min_test = st.number_input("Thấp nhất", value=int(rec_original_price*0.5), step=5000)
                        with c_max:
                            max_test = st.number_input("Cao nhất", value=int(rec_original_price*1.1), step=5000)

                    if st.button("Tìm giá tối ưu", type="primary", use_container_width=True):
                        # Gọi hàm recommend_optimal_price
                        rec, error = comp_model.recommend_optimal_price(
                            model_name=sim_model_opt,
                            original_price=rec_original_price,
                            rating=rec_rating,
                            category=sim_category_opt,
                            min_test_price=min_test,
                            max_test_price=max_test
                        )
                        
                        if error:
                            st.error(error)
                        else:
                            # Hiển thị kết quả tối ưu
                            st.markdown("#### Kết quả tối ưu hóa")
                            col_best1, col_best2 = st.columns(2)
                            
                            # Tối đa doanh thu
                            with col_best1:
                                opt_rev = rec['optimal_revenue']
                                st.markdown(f"""
                                <div style="background-color: #E3F2FD; padding: 15px; border-radius: 10px; border: 1px solid #BBDEFB;">
                                    <h4 style="color: #1565C0; margin: 0;">Mục tiêu: Tối đa doanh thu</h4>
                                    <hr style="margin: 10px 0; border-color: #BBDEFB;">
                                    <p><strong>Giá bán đề xuất:</strong> <span style="color: #D32F2F; font-size: 1.2em; font-weight: bold;">{opt_rev['price']:,.0f} VNĐ</span></p>
                                    <p><strong>Giảm giá:</strong> {opt_rev['discount']:.1f}%</p>
                                    <p><strong>Doanh thu dự kiến:</strong> {opt_rev['revenue']:,.0f} VNĐ</p>
                                    <p><strong>Sản lượng:</strong> {opt_rev['sales']:.0f} sp</p>
                                </div>
                                """, unsafe_allow_html=True)
                                
                            # Tối đa thị phần
                            with col_best2:
                                opt_qty = rec['optimal_quantity']
                                st.markdown(f"""
                                <div style="background-color: #F1F8E9; padding: 15px; border-radius: 10px; border: 1px solid #C8E6C9;">
                                    <h4 style="color: #2E7D32; margin: 0;">Mục tiêu: Tối đa thị phần</h4>
                                    <hr style="margin: 10px 0; border-color: #C8E6C9;">
                                    <p><strong>Giá bán đề xuất:</strong> <span style="color: #D32F2F; font-size: 1.2em; font-weight: bold;">{opt_qty['price']:,.0f} VNĐ</span></p>
                                    <p><strong>Giảm giá:</strong> {opt_qty['discount']:.1f}%</p>
                                    <p><strong>Sản lượng dự kiến:</strong> {opt_qty['sales']:.0f} sp</p>
                                    <p><strong>Doanh thu:</strong> {opt_qty['revenue']:,.0f} VNĐ</p>
                                </div>
                                """, unsafe_allow_html=True)
                            
                            # Biểu đồ đường cong
                            st.markdown("#### Đường cong tối ưu hóa giá bán")
                            df_sim_plot = rec['simulation_df']
                            # Vẽ biểu đồ sử dụng hàm đã có trong modeling.py
                            fig_opt = comp_model.plot_optimization_curve(df_sim_plot, opt_rev)
                            st.plotly_chart(fig_opt, use_container_width=True)

        else:
            st.info("Nhấn nút 'RUN MODEL' để bắt đầu phân tích.")
    else:
        st.error("Không thể khởi tạo module so sánh mô hình.")


elif model_option == "Phân khúc thị trường và chiến lược":
    # --------------------------------------------------------------------------
    # MODULE B: MARKET SEGMENTATION
    # --------------------------------------------------------------------------
    st.markdown("""
    <div style="background: linear-gradient(135deg, #ffffff 0%, #E3F2FD 100%); padding: 2rem; border-radius: 20px; margin-bottom: 2rem; text-align: center; border: 1px solid #BBDEFB; box-shadow: 0 4px 15px rgba(33, 150, 243, 0.1);">
        <h1 style="color: #1565C0; margin: 0;">Trung tâm phân khúc thị trường</h1>
        <p style="color: #546E7A; font-size: 1.1rem; margin-top: 0.5rem;">
            Phân tích sản phẩm sử dụng: K-Means clustering, RFM analysis, Decision tree
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Initialize segmentation model
    seg_model = models.get('product_segmentation')
    
    if seg_model and df is not None:
        # Preprocess data once
        with st.spinner("Đang xử lý dữ liệu..."):
            seg_model.preprocess_data(df)

        # Cấu trúc Tab mới theo yêu cầu
        tab_kmeans, tab_rfm, tab_dt, tab_compare = st.tabs([
            "K-Means clustering", 
            "RFM analysis", 
            "Decision tree",
            "So sánh models"
        ])

        # --- TAB 1: K-MEANS CLUSTERING ---
        with tab_kmeans:
            st.markdown("### Phương pháp phân cụm K-Means")
            st.markdown("""
            **Cách hoạt động:** Thuật toán K-Means sẽ tự động gom nhóm các sản phẩm có đặc điểm tương đồng nhau (về giá, lượng bán, rating) vào cùng một cụm (cluster).
            """)
            
            # --- Bước 1: Elbow Method ---
            st.markdown("#### 1. Tìm số nhóm (k) tối ưu - elbow method")
            
            fig_elbow = seg_model.calculate_elbow_method(max_k=10)
            st.plotly_chart(fig_elbow, use_container_width=True)
            
            st.info("""
            **Giải thích biểu đồ khuỷu tay:**
            - Trục Y (Inertia) đo độ sai lệch của các nhóm.
            - Khi số nhóm (K) tăng, sai lệch giảm.
            - **Điểm 'khuỷu tay'** là nơi đường cong gập lại rõ rệt nhất (thường là K=3 hoặc K=4). Tại đây, việc tăng thêm nhóm không mang lại hiệu quả đáng kể. Hãy chọn K tại điểm này.
            """)
            st.markdown("---")

            # --- Bước 2: Configuration & Scatter Plot ---
            st.markdown("#### 2. Cấu hình & phân cụm")
            
            col_control, col_chart = st.columns([1, 3])
            
            with col_control:
                st.markdown("**Cấu hình tham số:**")
                k_input = st.slider("Chọn số nhóm (k):", min_value=2, max_value=8, value=4, 
                                  help="Dựa vào biểu đồ khuỷu tay ở trên để chọn K phù hợp.")
                
                run_btn = st.button("Chạy phân cụm", type="primary")
            
            with col_chart:
                if run_btn or st.session_state.get('run_kmeans'):
                    st.session_state['run_kmeans'] = True
                    
                    # Chạy model
                    seg_model.run_kmeans(k_clusters=k_input)
                    
                    # Vẽ Scatter Plot
                    st.markdown("**Biểu đồ phân tán (scatter plot): Giá vs lượng bán**")
                    fig_scatter = seg_model.plot_scatter_clusters()
                    st.plotly_chart(fig_scatter, use_container_width=True)
                    
                    # Hiển thị bảng tóm tắt
                    with st.expander("Xem thống kê chi tiết từng nhóm", expanded=True):
                        summary_df = seg_model.get_cluster_summary()
                        st.dataframe(summary_df, use_container_width=True)
                else:
                    st.info("Vui lòng chọn số K và nhấn 'Chạy phân cụm' để bắt đầu.")

            # --- Bước 3: Snake Plot ---
            if st.session_state.get('run_kmeans'):
                st.markdown("---")
                st.markdown("#### 3. Định danh nhóm (snake plot)")
                st.markdown("Biểu đồ này giúp bạn trả lời: *'Nhóm này có đặc điểm gì nổi bật?'*")
                
                fig_snake = seg_model.plot_snake_plot()
                st.plotly_chart(fig_snake, use_container_width=True)
                
                st.success("""
                **Cách đọc biểu đồ Snake plot:**
                - Trục Y (0): Mức trung bình của toàn thị trường.
                - **Đường đi lên trên 0:** Nhóm có chỉ số đó **cao hơn** mức trung bình.
                - **Đường đi xuống dưới 0:** Nhóm có chỉ số đó **thấp hơn** mức trung bình.
                - **Ví dụ:** Nếu đường của 'Nhóm 1' vọt lên ở cột 'Giá' nhưng tụt xuống ở 'Lượng bán', đó là nhóm **Hàng cao cấp kén khách**.
                """)

        # --- TAB 2: RFM ANALYSIS ---
        with tab_rfm:
            st.markdown("### Phân tích RFM (recency - frequency - monetary)")
            st.markdown("""
            **Nguyên lý:** Phân loại sản phẩm dựa trên 3 chỉ số quan trọng:
            - **R (Engagement):** Độ quan tâm gần đây (review/rating).
            - **F (Frequency):** Tần suất bán (số lượng đã bán).
            - **M (Monetary):** Giá trị tiền tệ (doanh thu).
            """)
            
            if st.button("Chạy phân tích RFM"):
                st.session_state['run_rfm'] = True
            
            if st.session_state.get('run_rfm'):
                # 1. Calculate RFM
                with st.spinner("Đang tính toán phân khúc RFM..."):
                    rfm_df = seg_model.calculate_rfm(df)
                
                # --- PHẦN A: Segment Distribution ---
                st.markdown("---")
                st.subheader("1. Phân bố nhóm sản phẩm")
                st.markdown("Biểu đồ này cho biết cơ cấu danh mục phân tích đang khỏe hay yếu.")
                
                try:
                    fig_tree = seg_model.plot_rfm_distribution()
                    st.plotly_chart(fig_tree, use_container_width=True)
                except Exception as e:
                    st.error(f"Lỗi hiển thị biểu đồ phân bố: {e}")
                
                # Insight Box A
                st.info("""
                **Insight:**
                - Nhóm **Champions (chủ lực)**: Nên là nhóm mang lại doanh thu chính.
                - Nhóm **Concern (cần cải thiện)**: Nếu chiếm tỷ trọng quá lớn, cần xem xét lại danh mục sản phẩm (xả hàng hoặc ngừng kinh doanh).
                """)
                
                # --- PHẦN B: F-M Matrix ---
                st.markdown("---")
                st.subheader("2. Ma trận sức mua với doanh thu (F-M Matrix)")
                st.markdown("Biểu đồ quan trọng để định vị sản phẩm.")
                
                try:
                    fig_fm = seg_model.plot_fm_matrix()
                    st.plotly_chart(fig_fm, use_container_width=True)
                except Exception as e:
                    st.error(f"Lỗi hiển thị ma trận F-M: {e}")
                
                # Insight Box B
                col_i1, col_i2 = st.columns(2)
                with col_i1:
                    st.success("""
                    **Góc phải-trên (cao-cao): Champions**
                    - Sản phẩm "Gà đẻ trứng vàng": Bán chạy & Doanh thu cao.
                    - **Hành động:** Ưu tiên hiển thị, duy trì tồn kho, không giảm giá sâu.
                    
                    **Góc phải-dưới (bán nhiều - tiền ít): Low margin**
                    - Sản phẩm "Mồi câu": Giá rẻ, hút traffic tốt.
                    - **Hành động:** Bán kèm (cross-sell) với hàng lời cao.
                    """)
                with col_i2:
                    st.warning("""
                    **Góc trái-trên (bán ít - tiền nhiều): High margin**
                    - Sản phẩm kén khách/cao cấp.
                    - **Hành động:** Chăm sóc kỹ, marketing nhắm đúng đối tượng.
                    
                    **Góc trái-dưới (thấp-thấp): Concern**
                    - Bán chậm, doanh thu thấp.
                    - **Hành động:** Cắt lỗ, xả hàng, ngừng nhập.
                    """)
                
                # --- PHẦN C: Pareto Analysis ---
                st.markdown("---")
                st.subheader("3. Phân tích Pareto (quy luật 80/20)")
                st.markdown("Trả lời câu hỏi: **Bao nhiêu % sản phẩm đang gánh doanh thu cho cả cửa hàng?**")
                
                try:
                    fig_pareto = seg_model.plot_pareto_analysis()
                    st.plotly_chart(fig_pareto, use_container_width=True)
                except Exception as e:
                    st.error(f"Lỗi hiển thị Pareto: {e}")
                
                st.info("**Quy luật 80/20:** Thông thường, chỉ khoảng **20-30% sản phẩm đầu bảng** đã mang lại **80% doanh thu**. Hãy tập trung tối đa nguồn lực vào nhóm tinh hoa này.")
                
                # --- PHẦN D: Bảng Thống Kê Chi Tiết ---
                st.markdown("---")
                st.subheader("D. Bảng thống kê chi tiết các nhóm")
                
                summary_table = rfm_df.groupby('Segment').agg({
                    'id': 'count',
                    'price': 'mean',
                    'quantity_sold_value': 'mean', 
                    'revenue': 'mean',
                    'rating_average': 'mean',
                    'review_count': 'mean'
                }).reset_index()
                
                summary_table.columns = [
                    'Phân khúc', 'Số lượng SP', 'Giá TB (VNĐ)', 
                    'Lượng bán TB', 'Doanh thu TB (VNĐ)', 'Rating TB', 'Review TB'
                ]
                
                summary_table = summary_table.sort_values('Doanh thu TB (VNĐ)', ascending=False)
                
                st.dataframe(
                    summary_table.style.format({
                        'Giá TB (VNĐ)': '{:,.0f}',
                        'Lượng bán TB': '{:,.1f}',
                        'Doanh thu TB (VNĐ)': '{:,.0f}',
                        'Rating TB': '{:.2f}',
                        'Review TB': '{:,.1f}'
                    }),
                    use_container_width=True
                )
                
            else:
                st.info("Nhấn nút **'Chạy phân tích RFM'** để xem báo cáo.")

        # --- TAB 3: DECISION TREE ---
        with tab_dt:
            st.markdown("### Phân tích cây quyết định (decision tree)")
            st.markdown("""
            **Mục đích:** Giải thích các yếu tố (giá, review, rating...) quyết định việc một sản phẩm thuộc nhóm doanh thu cao, trung bình hay thấp.
            Mô hình giúp trả lời câu hỏi: *"Điều kiện gì tạo nên một sản phẩm bán chạy?"*
            """)

            if st.button("Huấn luyện mô hình"):
                st.session_state['run_dt'] = True

            if st.session_state.get('run_dt'):
                with st.spinner("Đang huấn luyện mô hình decision tree..."):
                    # 1. Train model
                    dt_metrics = seg_model.perform_decision_tree(df)
                
                # --- Metrics & Rules ---
                col_m1, col_m2 = st.columns([1, 2])
                
                with col_m1:
                    st.markdown("#### Hiệu suất mô hình")
                    st.metric("Độ chính xác (accuracy)", f"{dt_metrics['accuracy']:.1%}")
                    st.info("Độ chính xác > 70% được coi là tốt cho dữ liệu hành vi tiêu dùng.")

                with col_m2:
                    st.markdown("#### Luật quyết định (decision rules)")
                    with st.expander("Xem chi tiết các luật (dạng văn bản)", expanded=True):
                        rules_text = seg_model.get_decision_rules_text()
                        st.code(rules_text, language='text')

                st.markdown("---")

                # --- Visualizations ---
                
                # 1. Feature Importance
                st.subheader("1. Yếu tố nào quan trọng nhất? (feature importance)")
                st.markdown("Biểu đồ này xếp hạng các yếu tố ảnh hưởng mạnh nhất đến việc phân loại doanh thu.")
                try:
                    fig_fi = seg_model.plot_feature_importance()
                    st.plotly_chart(fig_fi, use_container_width=True)
                except Exception as e:
                    st.error(f"Lỗi hiển thị feature importance: {e}")

                # 2. Key Thresholds
                st.markdown("---")
                st.subheader("2. Ngưỡng quyết định quan trọng (thresholds)")
                st.markdown("Biểu đồ dưới đây so sánh sự phân bố của các yếu tố quan trọng nhất giữa các nhóm hiệu suất. Giúp bạn trả lời câu hỏi: **'Sản phẩm đạt doanh thu cao thường có đặc điểm gì?'**")
                
                try:
                    fig_thresholds = seg_model.plot_key_thresholds()
                    st.plotly_chart(fig_thresholds, use_container_width=True)
                    
                    # --- PHẦN ĐỀ XUẤT TỰ ĐỘNG ---
                    if seg_model.dt_data is not None and seg_model.dt_model is not None:
                        # Lấy lại top 2 features quan trọng nhất
                        importances = seg_model.dt_model.feature_importances_
                        top_indices = np.argsort(importances)[-2:]
                        top_features = [seg_model.dt_features[i] for i in top_indices]
                        
                        # Lấy dữ liệu của nhóm High Performance
                        high_perf_data = seg_model.dt_data[seg_model.dt_data['revenue_class'] == 'High']
                        
                        if not high_perf_data.empty:
                            st.markdown("#### Đề xuất chiến lược (KPIs mục tiêu)")
                            st.markdown("Dựa trên đặc điểm của nhóm sản phẩm **doanh thu cao**, đây là các ngưỡng nên hướng tới:")
                            
                            col_p1, col_p2 = st.columns(2)
                            
                            # Feature quan trọng nhất (Top 1)
                            feat1 = top_features[1] # Cái cuối cùng là quan trọng nhất
                            val1 = high_perf_data[feat1].median()
                            
                            with col_p1:
                                st.markdown(f"""
                                <div style="background-color: #E3F2FD; padding: 15px; border-radius: 10px; border-left: 5px solid #2196F3;">
                                    <h5 style="color: #1565C0; margin: 0;">Mục tiêu {feat1}</h5>
                                    <h2 style="color: #0D47A1; margin: 10px 0;">~{val1:,.0f}</h2>
                                    <p style="font-size: 0.9em; color: #546E7A;">Mức trung vị của nhóm top doanh thu</p>
                                </div>
                                """, unsafe_allow_html=True)
                                
                            # Feature quan trọng nhì (Top 2)
                            feat2 = top_features[0]
                            val2 = high_perf_data[feat2].median()
                            
                            with col_p2:
                                st.markdown(f"""
                                <div style="background-color: #E8F5E9; padding: 15px; border-radius: 10px; border-left: 5px solid #4CAF50;">
                                    <h5 style="color: #2E7D32; margin: 0;">Mục tiêu {feat2}</h5>
                                    <h2 style="color: #1B5E20; margin: 10px 0;">~{val2:,.0f}</h2>
                                    <p style="font-size: 0.9em; color: #546E7A;">Mức trung vị của nhóm top doanh thu</p>
                                </div>
                                """, unsafe_allow_html=True)
                            
                            st.info("""
                            **Gợi ý hành động:** Để đẩy một sản phẩm từ nhóm trung bình lên nhóm cao, hãy thử điều chỉnh các chỉ số trên về gần mức mục tiêu này (ví dụ: tăng lượng review lên mức mục tiêu thông qua các chiến dịch marketing).
                            """)

                except Exception as e:
                    st.error(f"Lỗi hiển thị thresholds: {e}")

                # 3. Decision Scatter
                st.markdown("---")
                st.subheader("3. Phân nhóm trên không gian 2 chiều")
                st.markdown("Trực quan hóa ranh giới quyết định dựa trên 2 yếu tố quan trọng nhất.")
                try:
                    fig_scatter_dt = seg_model.plot_decision_scatter()
                    st.plotly_chart(fig_scatter_dt, use_container_width=True)
                except Exception as e:
                    st.error(f"Lỗi hiển thị scatter: {e}")

                # Insight Box
                st.success("""
                **Cách đọc kết quả:**
                - **Feature importance:** Cột cao nhất là yếu tố then chốt (thường là lượng bán hoặc giá).
                - **Rules:** Ví dụ "IF price <= 50.000 AND review_count > 100 THEN High Revenue" => Chiến lược giá rẻ + social proof hiệu quả.
                - **Thresholds:** Giúp tìm ra "điểm gãy". Ví dụ: Sản phẩm có trên 50 reviews thường nhảy vọt về doanh thu.
                """)

            else:
                st.info("Nhấn nút **'Huấn luyện mô hình'** để bắt đầu phân tích.")

        # --- TAB 4: SO SÁNH MODELS (NEW) ---
        with tab_compare:
            st.markdown("### So sánh hiệu quả các phương pháp")
            st.markdown("""
            Đánh giá toàn diện các phương pháp phân khúc dựa trên các tiêu chí định lượng (chất lượng cụm) và định tính (khả năng ứng dụng).
            """)
                
            if st.button("Chạy So Sánh"):
                # Đảm bảo các model đã có dữ liệu để so sánh, nếu chưa thì chạy ngầm
                with st.spinner("Đang tổng hợp dữ liệu từ các mô hình..."):
                    if not st.session_state.get('run_kmeans'):
                        seg_model.run_kmeans(k_clusters=4)
                    if not st.session_state.get('run_rfm'):
                        seg_model.calculate_rfm(df)
                    if not st.session_state.get('run_dt'):
                        seg_model.perform_decision_tree(df)
                   
                    df_comp, fig_comp = seg_model.compare_segmentation_methods()
           
                col_c1, col_c2 = st.columns([1, 1])
               
                with col_c1:
                    st.markdown("#### Bảng Chỉ Số So Sánh")
                    st.dataframe(df_comp, use_container_width=True)
                    st.info("""
                    **Giải thích chỉ số:**
                    - **Silhouette Score:** Càng gần 1 càng tốt (tách biệt rõ).
                    - **Davies-Bouldin:** Càng thấp càng tốt (cụm gọn).
                    """)
                
                with col_c2:
                    st.markdown("#### Biểu Đồ Radar Đa Chiều")
                    st.plotly_chart(fig_comp, use_container_width=True)
        
                st.success("""
                **Khuyến nghị sử dụng:**
                - **RFM:** Điểm cao nhất về 'Khả năng hành động' -> Dùng để lên chiến dịch marketing ngay lập tức.
                - **K-Means:** Cân bằng tốt, dùng để khám phá các nhóm khách hàng tiềm ẩn mà quy tắc thường không thấy.
                - **Decision Tree:** Điểm cao về 'Dễ giải thích', dùng để báo cáo cho các bên liên quan hiểu lý do phân nhóm.
                """) 
    else:
        st.error("Không thể khởi tạo mô hình phân khúc hoặc không có dữ liệu.")
