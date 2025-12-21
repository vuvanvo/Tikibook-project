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
        'product_segmentation': ProductSegmentation() if 'ProductSegmentation' in globals() else None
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
            'x': 0.5, # Center title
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
    <h3 style="color: white !important; text-align: center; margin: 0;">Apply machine learning</h3>
</div>
""", unsafe_allow_html=True)

model_option = st.sidebar.selectbox(
    "Chọn Module AI:",
    [
        "So Sánh và Đánh Giá Models",
        "Phân Khúc Thị Trường và Chiến Lược"
    ]
)

# 3. Logic điều hướng (If/Else Structure)

if model_option == "So Sánh và Đánh Giá Models":
    # --------------------------------------------------------------------------
    # MODULE A: MODEL COMPARISON
    # --------------------------------------------------------------------------
    st.markdown("""
    <div style="background: linear-gradient(135deg, #ffffff 0%, #E3F2FD 100%); padding: 2rem; border-radius: 20px; margin-bottom: 2rem; text-align: center; border: 1px solid #BBDEFB;">
        <h1 style="color: #1565C0; margin: 0;">So Sánh và Đánh Giá Machine Learning Models</h1>
        <p style="color: #546E7A; font-size: 1.1rem; margin-top: 0.5rem;">
            Chạy từng model riêng biệt, sau đó xem kết quả so sánh tổng hợp
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Tabs structure
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "Random Forest",
        "XGBoost", 
        "Linear Regression",
        "Ridge Regression",
        "So Sánh Tổng Hợp"
    ])

    with tab1:
        st.info("Module Random Forest đang được cập nhật...")
    with tab2:
        st.info("Module XGBoost đang được cập nhật...")
    with tab3:
        st.info("Module Linear Regression đang được cập nhật...")
    with tab4:
        st.info("Module Ridge Regression đang được cập nhật...")
    with tab5:
        st.info("Module So Sánh Tổng Hợp đang được cập nhật...")


elif model_option == "Phân Khúc Thị Trường và Chiến Lược":
    # --------------------------------------------------------------------------
    # MODULE B: MARKET SEGMENTATION
    # --------------------------------------------------------------------------
    st.markdown("""
    <div style="background: linear-gradient(135deg, #ffffff 0%, #E3F2FD 100%); padding: 2rem; border-radius: 20px; margin-bottom: 2rem; text-align: center; border: 1px solid #BBDEFB; box-shadow: 0 4px 15px rgba(33, 150, 243, 0.1);">
        <h1 style="color: #1565C0; margin: 0;">PHÂN KHÚC THỊ TRƯỜNG </h1>
        <p style="color: #546E7A; font-size: 1.1rem; margin-top: 0.5rem;">
            Phân tích thị trường sử dụng: K-Means Clustering, RFM Analysis, Decision Tree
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
            "K-Means Clustering", 
            "RFM Analysis", 
            "Decision Tree",
            "So Sánh Models"
        ])

        # --- TAB 1: K-MEANS CLUSTERING ---
        with tab_kmeans:
            st.markdown("### Phương pháp Phân cụm K-Means")
            st.markdown("""
            **Cách hoạt động:** Thuật toán K-Means sẽ tự động gom nhóm các sản phẩm có đặc điểm tương đồng nhau (về giá, lượng bán, rating) vào cùng một cụm (Cluster).
            """)
            
            # --- Bước 1: Elbow Method ---
            st.markdown("#### 1. Tìm số nhóm (K) tối ưu - Elbow Method")
            
            fig_elbow = seg_model.calculate_elbow_method(max_k=10)
            st.plotly_chart(fig_elbow, use_container_width=True)
            
            st.info("""
            **Giải thích biểu đồ Khuỷu tay:**
            - Trục Y (Inertia) đo độ sai lệch của các nhóm.
            - Khi số nhóm (K) tăng, sai lệch giảm.
            - **Điểm 'khuỷu tay'** là nơi đường cong gập lại rõ rệt nhất (thường là K=3 hoặc K=4). Tại đây, việc tăng thêm nhóm không mang lại hiệu quả đáng kể. Hãy chọn K tại điểm này.
            """)
            st.markdown("---")

            # --- Bước 2: Configuration & Scatter Plot ---
            st.markdown("#### 2. Cấu hình & Phân cụm")
            
            col_control, col_chart = st.columns([1, 3])
            
            with col_control:
                st.markdown("**Cấu hình tham số:**")
                k_input = st.slider("Chọn số nhóm (K):", min_value=2, max_value=8, value=4, 
                                  help="Dựa vào biểu đồ Elbow ở trên để chọn K phù hợp.")
                
                run_btn = st.button("Chạy Phân Cụm", type="primary")
            
            with col_chart:
                if run_btn or st.session_state.get('run_kmeans'):
                    st.session_state['run_kmeans'] = True
                    
                    # Chạy model
                    seg_model.run_kmeans(k_clusters=k_input)
                    
                    # Vẽ Scatter Plot
                    st.markdown("**Biểu đồ Phân tán (Scatter Plot): Giá vs Lượng bán**")
                    fig_scatter = seg_model.plot_scatter_clusters()
                    st.plotly_chart(fig_scatter, use_container_width=True)
                    
                    # Hiển thị bảng tóm tắt
                    with st.expander("Xem thống kê chi tiết từng nhóm", expanded=True):
                        summary_df = seg_model.get_cluster_summary()
                        st.dataframe(summary_df, use_container_width=True)
                else:
                    st.info("Vui lòng chọn số K và nhấn 'Chạy Phân Cụm' để bắt đầu.")

            # --- Bước 3: Snake Plot ---
            if st.session_state.get('run_kmeans'):
                st.markdown("---")
                st.markdown("#### 3. Định danh nhóm (Snake Plot)")
                st.markdown("Biểu đồ này giúp bạn trả lời: *'Nhóm này có đặc điểm gì nổi bật?'*")
                
                fig_snake = seg_model.plot_snake_plot()
                st.plotly_chart(fig_snake, use_container_width=True)
                
                st.success("""
                **Cách đọc biểu đồ Snake Plot:**
                - Trục Y (0): Mức trung bình của toàn thị trường.
                - **Đường đi lên trên 0:** Nhóm có chỉ số đó **cao hơn** mức trung bình.
                - **Đường đi xuống dưới 0:** Nhóm có chỉ số đó **thấp hơn** mức trung bình.
                - **Ví dụ:** Nếu đường của 'Nhóm 1' vọt lên ở cột 'Giá' nhưng tụt xuống ở 'Lượng bán', đó là nhóm **Hàng cao cấp kén khách**.
                """)

        # --- TAB 2: RFM ANALYSIS ---
        with tab_rfm:
            st.markdown("### Phân Tích RFM (Recency - Frequency - Monetary)")
            st.markdown("""
            **Nguyên lý:** Phân loại sản phẩm dựa trên 3 chỉ số quan trọng:
            - **R (Engagement):** Độ quan tâm gần đây (Review/Rating).
            - **F (Frequency):** Tần suất bán (Số lượng đã bán).
            - **M (Monetary):** Giá trị tiền tệ (Doanh thu).
            """)
            
            if st.button("Chạy Phân Tích RFM"):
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
                **Cách đọc biểu đồ phân bố nhóm:**
                - Nhóm **Champions (Chủ lực)**: Nên là nhóm mang lại doanh thu chính.
                - Nhóm **Concern (Cần cải thiện)**: Nếu chiếm tỷ trọng quá lớn, cần xem xét lại danh mục sản phẩm (xả hàng hoặc ngừng kinh doanh).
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
                    **Góc Phải-Trên (Cao-Cao): Champions**
                    - Sản phẩm "Gà đẻ trứng vàng": Bán chạy & Doanh thu cao.
                    - **Hành động:** Ưu tiên hiển thị, duy trì tồn kho, không giảm giá sâu.
                    
                    **Góc Phải-Dưới (Bán nhiều - Tiền ít): Low Margin**
                    - Sản phẩm "Mồi câu": Giá rẻ, hút traffic tốt.
                    - **Hành động:** Bán kèm (cross-sell) với hàng lời cao.
                    """)
                with col_i2:
                    st.warning("""
                    **Góc Trái-Trên (Bán ít - Tiền nhiều): High Margin**
                    - Sản phẩm kén khách/cao cấp.
                    - **Hành động:** Chăm sóc kỹ, marketing nhắm đúng đối tượng.
                    
                    **Góc Trái-Dưới (Thấp-Thấp): Concern**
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
                st.subheader("D. Bảng Thống Kê Chi Tiết Các Nhóm")
                
                summary_table = rfm_df.groupby('Segment').agg({
                    'id': 'count',
                    'price': 'mean',
                    'quantity_sold_value': 'mean', 
                    'revenue': 'mean',
                    'rating_average': 'mean',
                    'review_count': 'mean'
                }).reset_index()
                
                summary_table.columns = [
                    'Phân Khúc', 'Số Lượng SP', 'Giá TB (VNĐ)', 
                    'Lượng Bán TB', 'Doanh Thu TB (VNĐ)', 'Rating TB', 'Review TB'
                ]
                
                summary_table = summary_table.sort_values('Doanh Thu TB (VNĐ)', ascending=False)
                
                st.dataframe(
                    summary_table.style.format({
                        'Giá TB (VNĐ)': '{:,.0f}',
                        'Lượng Bán TB': '{:,.1f}',
                        'Doanh Thu TB (VNĐ)': '{:,.0f}',
                        'Rating TB': '{:.2f}',
                        'Review TB': '{:,.1f}'
                    }),
                    use_container_width=True
                )
                
            else:
                st.info("Nhấn nút **'Chạy Phân Tích RFM'** để xem báo cáo.")

        # --- TAB 3: DECISION TREE ---
        with tab_dt:
            st.markdown("### Phân Tích Cây Quyết Định (Decision Tree)")
            st.markdown("""
            **Mục đích:** Giải thích các yếu tố (Giá, Review, Rating...) quyết định việc một sản phẩm thuộc nhóm doanh thu Cao, Trung bình hay Thấp.
            Mô hình giúp trả lời câu hỏi: *"Điều kiện gì tạo nên một sản phẩm bán chạy?"*
            """)

            if st.button("Huấn Luyện Mô Hình"):
                st.session_state['run_dt'] = True

            if st.session_state.get('run_dt'):
                with st.spinner("Đang huấn luyện mô hình Decision Tree..."):
                    # 1. Train model
                    dt_metrics = seg_model.perform_decision_tree(df)
                
                # --- Metrics & Rules ---
                col_m1, col_m2 = st.columns([1, 2])
                
                with col_m1:
                    st.markdown("#### Hiệu Suất Mô Hình")
                    st.metric("Độ Chính Xác (Accuracy)", f"{dt_metrics['accuracy']:.1%}")
                    st.info("Độ chính xác > 70% được coi là tốt cho dữ liệu hành vi tiêu dùng.")

                with col_m2:
                    st.markdown("#### Luật Quyết Định (Decision Rules)")
                    with st.expander("Xem chi tiết các luật (dạng văn bản)", expanded=True):
                        rules_text = seg_model.get_decision_rules_text()
                        st.code(rules_text, language='text')

                st.markdown("---")

                # --- Visualizations ---
                
                # 1. Feature Importance
                st.subheader("1. Yếu Tố Nào Quan Trọng Nhất? (Feature Importance)")
                st.markdown("Biểu đồ này xếp hạng các yếu tố ảnh hưởng mạnh nhất đến việc phân loại doanh thu.")
                try:
                    fig_fi = seg_model.plot_feature_importance()
                    st.plotly_chart(fig_fi, use_container_width=True)
                except Exception as e:
                    st.error(f"Lỗi hiển thị Feature Importance: {e}")

                # 2. Key Thresholds
                st.markdown("---")
                st.subheader("2. Ngưỡng Quyết Định Quan Trọng (Thresholds)")
                st.markdown("Biểu đồ dưới đây so sánh sự phân bố của các yếu tố quan trọng nhất giữa các nhóm hiệu suất. Giúp bạn trả lời câu hỏi: **'Sản phẩm đạt doanh thu cao thường có đặc điểm gì?'**")
                
                try:
                    fig_thresholds = seg_model.plot_key_thresholds()
                    st.plotly_chart(fig_thresholds, use_container_width=True)
                    
                    # --- PHẦN ĐỀ XUẤT TỰ ĐỘNG (NEW) ---
                    if seg_model.dt_data is not None and seg_model.dt_model is not None:
                        # Lấy lại top 2 features quan trọng nhất
                        importances = seg_model.dt_model.feature_importances_
                        top_indices = np.argsort(importances)[-2:]
                        top_features = [seg_model.dt_features[i] for i in top_indices]
                        
                        # Lấy dữ liệu của nhóm High Performance
                        high_perf_data = seg_model.dt_data[seg_model.dt_data['revenue_class'] == 'High']
                        
                        if not high_perf_data.empty:
                            st.markdown("#### Đề Xuất Chiến Lược (KPIs Mục Tiêu)")
                            st.markdown("Dựa trên đặc điểm của nhóm sản phẩm **Doanh thu Cao**, đây là các ngưỡng nên hướng tới:")
                            
                            col_p1, col_p2 = st.columns(2)
                            
                            # Feature quan trọng nhất (Top 1)
                            feat1 = top_features[1] # Cái cuối cùng là quan trọng nhất
                            val1 = high_perf_data[feat1].median()
                            
                            with col_p1:
                                st.markdown(f"""
                                <div style="background-color: #E3F2FD; padding: 15px; border-radius: 10px; border-left: 5px solid #2196F3;">
                                    <h5 style="color: #1565C0; margin: 0;">Mục tiêu {feat1}</h5>
                                    <h2 style="color: #0D47A1; margin: 10px 0;">~{val1:,.0f}</h2>
                                    <p style="font-size: 0.9em; color: #546E7A;">Mức trung vị của nhóm Top Doanh Thu</p>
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
                                    <p style="font-size: 0.9em; color: #546E7A;">Mức trung vị của nhóm Top Doanh Thu</p>
                                </div>
                                """, unsafe_allow_html=True)
                            
                            st.info("""
                            **Gợi ý hành động:** Để đẩy một sản phẩm từ nhóm trung bình lên nhóm cao, hãy thử điều chỉnh các chỉ số trên về gần mức mục tiêu này (ví dụ: tăng lượng review lên mức mục tiêu thông qua các chiến dịch marketing).
                            """)

                except Exception as e:
                    st.error(f"Lỗi hiển thị Thresholds: {e}")

                # 3. Decision Scatter
                st.markdown("---")
                st.subheader("3. Phân Nhóm Trên Không Gian 2 Chiều")
                st.markdown("Trực quan hóa ranh giới quyết định dựa trên 2 yếu tố quan trọng nhất.")
                try:
                    fig_scatter_dt = seg_model.plot_decision_scatter()
                    st.plotly_chart(fig_scatter_dt, use_container_width=True)
                except Exception as e:
                    st.error(f"Lỗi hiển thị Scatter: {e}")

                # Insight Box
                st.success("""
                **Cách đọc kết quả:**
                - **Feature Importance:** Cột cao nhất là yếu tố then chốt (thường là Lượng bán hoặc Giá).
                - **Rules:** Ví dụ "IF price <= 50.000 AND review_count > 100 THEN High Revenue" => Chiến lược giá rẻ + Social proof hiệu quả.
                - **Thresholds:** Giúp tìm ra "điểm gãy". Ví dụ: Sản phẩm có trên 50 reviews thường nhảy vọt về doanh thu.
                """)

            else:
                st.info("Nhấn nút **'Huấn Luyện Mô Hình'** để bắt đầu phân tích.")

        # --- TAB 4: SO SÁNH MODELS (NEW) ---
        with tab_compare:
            st.markdown("### So Sánh Hiệu Quả Các Phương Pháp")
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
