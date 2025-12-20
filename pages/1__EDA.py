import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from modules import eda

# Page configuration
st.set_page_config(
    page_title="EDA - Data Explorer",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Enhanced Professional CSS Styling
st.markdown("""
<style>
    /* Reset và Base Styling */
    * {
        box-sizing: border-box;
    }
    
    /* Professional WHITE background */
    .main, .stApp {
        background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 50%, #f0f2f5 100%) !important;
        min-height: 100vh;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        color: #1a1a2e !important;
    }
    
    /* Force all text to be dark/black */
    .stApp *, .main * {
        color: #1a1a2e;
    }
    
    .stApp p, .stApp span, .stApp div, .stApp label {
        color: #1a1a2e !important;
    }
    
    /* Headings dark color */
    h1, h2, h3, h4, h5, h6 {
        color: #1a1a2e !important;
    }
    
    /* Markdown text */
    .stMarkdown, .stMarkdown p, .stMarkdown span, .stMarkdown div {
        color: #1a1a2e !important;
    }
    
    /* Main container */
    .main .block-container {
        padding: clamp(0.5rem, 2vw, 1rem);
        max-width: 100%;
        width: 100%;
    }
    
    /* Ensure all content containers are responsive */
    .stHorizontalBlock {
        gap: clamp(0.25rem, 1vw, 0.5rem) !important;
    }
    
    .element-container {
        width: 100% !important;
    }
    
    /* Professional header styling - WHITE THEME */
    .eda-header {
        background: #ffffff;
        padding: 2rem 1.5rem;
        border-radius: 20px;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
        border: 1px solid #e0e0e0;
        width: 100%;
        max-width: 100%;
    }
    
    .eda-header h1 {
        font-size: clamp(2rem, 4vw, 2.5rem) !important;
        margin: 0 !important;
        color: #1a1a2e !important;
    }
    
    .eda-header h2 {
        font-size: clamp(1rem, 2.5vw, 1.3rem) !important;
        margin: 0.5rem 0 !important;
        color: #6366F1 !important;
    }
    
    .eda-header p {
        font-size: clamp(0.9rem, 2vw, 1rem) !important;
        color: #666666 !important;
    }
    
    /* Analysis section cards - Light theme */
    .analysis-card {
        background: #ffffff;
        border-radius: 20px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
        border: 1px solid rgba(0, 0, 0, 0.05);
        transition: all 0.3s ease;
        width: 100%;
        max-width: 100%;
        color: #1a1a2e;
    }
    
    .analysis-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 8px 30px rgba(0, 0, 0, 0.12);
    }
    
    /* Enhanced Responsive Columns */
    .row-widget.stColumns {
        gap: clamp(0.5rem, 2vw, 1rem);
        display: flex !important;
        flex-wrap: wrap !important;
        width: 100% !important;
    }
    
    .column {
        min-width: 0;
        flex: 1 1 auto !important;
        padding: 0 0.25rem !important;
    }
    
    /* Column responsive breakpoints */
    @media (max-width: 1200px) {
        .row-widget.stColumns .column {
            flex: 1 1 calc(33.333% - 1rem) !important;
            min-width: 200px !important;
        }
    }
    
    @media (max-width: 768px) {
        .row-widget.stColumns .column {
            flex: 1 1 calc(50% - 1rem) !important;
            min-width: 150px !important;
        }
    }
    
    @media (max-width: 480px) {
        .row-widget.stColumns .column {
            flex: 1 1 100% !important;
            min-width: auto !important;
            margin-bottom: 0.5rem !important;
        }
    }
    
    /* Stats cards - White theme with colored accents */
    .stat-card {
        background: #ffffff;
        color: #1a1a2e;
        padding: clamp(1rem, 2vw, 1.5rem);
        border-radius: 15px;
        text-align: center;
        width: 100%;
        min-height: clamp(100px, 15vw, 140px);
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        margin: 0.2rem 0;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.08);
        border: 1px solid #e0e0e0;
        border-left: 4px solid #6366F1;
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
    }
    
    .stat-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 25px rgba(99, 102, 241, 0.15);
        border-left-color: #8B5CF6;
    }
    
    .stat-card h3 {
        font-size: clamp(0.8rem, 2vw, 1rem) !important;
        margin: 0.5rem 0 !important;
        font-weight: 600 !important;
        color: #666666 !important;
    }
    
    .stat-card h1 {
        font-size: clamp(1.5rem, 4vw, 2.2rem) !important;
        margin: 0 !important;
        font-weight: 700 !important;
        line-height: 1.2 !important;
        color: #6366F1 !important;
    }
    
    /* Selection box styling - Light theme with BLACK text */
    .stSelectbox > div > div {
        background: #ffffff !important;
        border-radius: 15px;
        border: 2px solid #6366F1;
        color: #1a1a2e !important;
    }
    
    .stSelectbox label {
        color: #1a1a2e !important;
    }
    
    /* Sidebar styling - Light theme with BLACK text */
    section[data-testid="stSidebar"] {
        background: #f8f9fa !important;
        color: #1a1a2e !important;
    }
    
    section[data-testid="stSidebar"] * {
        color: #1a1a2e !important;
    }
    
    section[data-testid="stSidebar"] .stMarkdown,
    section[data-testid="stSidebar"] .stMarkdown p,
    section[data-testid="stSidebar"] .stMarkdown span {
        color: #1a1a2e !important;
    }
    
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] h4,
    section[data-testid="stSidebar"] label {
        color: #1a1a2e !important;
    }
    
    section[data-testid="stSidebar"] a {
        color: #6366F1 !important;
    }
    
    /* Sidebar selectbox - BLACK text */
    section[data-testid="stSidebar"] .stSelectbox > div > div {
        color: #1a1a2e !important;
        background: #ffffff !important;
    }
    
    section[data-testid="stSidebar"] .stSelectbox > div > div > div {
        color: #1a1a2e !important;
    }
    
    .sidebar-content {
        background: #ffffff;
        border-radius: 15px;
        padding: 1.5rem;
        margin: 1rem 0;
        border: 1px solid rgba(0, 0, 0, 0.1);
        color: #1a1a2e !important;
    }
    
    /* Text colors for light theme - FORCE BLACK */
    h1, h2, h3, h4, h5, h6 {
        color: #1a1a2e !important;
    }
    
    /* Table and dataframe text */
    .stDataFrame, .stTable {
        color: #1a1a2e !important;
    }
    
    /* Success message */
    .stSuccess {
        color: #1a1a2e !important;
    }
    }
    
    p, span, div {
        color: #1a1a2e;
    }
    
    /* Markdown text in light theme */
    .stMarkdown {
        color: #1a1a2e !important;
    }
    
    /* Responsive Design */
    @media (max-width: 768px) {
        .eda-header {
            padding: 1.5rem 1rem;
        }
        
        .analysis-card {
            padding: 1rem;
        }
        
        .stat-card {
            padding: 1rem;
            min-height: 100px;
        }
    }
    
    @media (max-width: 480px) {
        .eda-header h1 {
            font-size: 1.8rem !important;
        }
        
        .eda-header h2 {
            font-size: 1rem !important;
        }
        
        .stat-card {
            padding: 0.8rem;
            min-height: 80px;
        }
        
        .analysis-card {
            padding: 0.8rem;
        }
    }

    /* Sidebar Styling - Light Theme */
    .css-1d391kg {
        background: #f8f9fa !important;
    }
    
    /* Enhanced Selectbox Styling - Dark text for light theme */
    .stSelectbox > label {
        color: #1a1a2e !important;
        display: block !important;
    }
    
    .stSelectbox > div > div {
        background: #ffffff !important;
        border: 2px solid #6366F1 !important;
        border-radius: 12px !important;
        color: #1a1a2e !important;
        font-weight: 500 !important;
        box-shadow: 0 4px 15px rgba(99, 102, 241, 0.2) !important;
        transition: all 0.3s ease !important;
    }
    
    .stSelectbox > div > div:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px rgba(99, 102, 241, 0.3) !important;
        border-color: #8B5CF6 !important;
    }
    
    .stSelectbox > div > div > div {
        color: #1a1a2e !important;
        background: transparent !important;
        font-weight: 500 !important;
    }
    
    /* Dropdown options styling - Dark text */
    .stSelectbox [data-baseweb="select"] > div {
        background: #ffffff !important;
        border: 2px solid #6366F1 !important;
        color: #1a1a2e !important;
    }
    
    /* Dropdown menu styling - Light theme */
    [data-baseweb="popover"] {
        background: #ffffff !important;
        border-radius: 12px !important;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.15) !important;
        border: 1px solid #e0e0e0 !important;
    }
    
    [role="option"] {
        color: #1a1a2e !important;
        background: transparent !important;
        padding: 0.8rem 1rem !important;
        transition: all 0.3s ease !important;
    }
    
    [role="option"]:hover {
        background: rgba(99, 102, 241, 0.1) !important;
    }

    /* Hide Streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# ================================
# SIDEBAR TASKBAR
# ================================
with st.sidebar:
    # Custom container cho Analysis Type Selector
    st.markdown("""
    <div style="
        background: linear-gradient(135deg, #6366F1, #8B5CF6);
        padding: 1.5rem;
        border-radius: 15px;
        margin-bottom: 1rem;
        box-shadow: 0 8px 25px rgba(99, 102, 241, 0.3);
        border: none;
    ">
        <h3 style="
            color: white;
            text-align: center;
            margin: 0;
            font-size: 1.1rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 1px;
        ">CHOOSE ANALYSIS TYPE</h3>
    </div>
    """, unsafe_allow_html=True)
    
    # Analysis Type Selector - Gom thành 3 trang chính
    section = st.selectbox(
        "Chọn loại phân tích:",
        [
            " Tổng Quan Thị Trường & Sản Phẩm",
            " Hiệu Quả Giảm Giá & Doanh Thu",
            " Phân Tích Đối Thủ & Seller"
        ],
        key="analysis_selector"
    )
    
    # Professional Filters Section
    st.sidebar.markdown("""
    <div style="
        background: #ffffff;
        padding: 1.5rem;
        border-radius: 15px;
        margin: 1.5rem 0;
        border: 2px solid #6366F1;
        box-shadow: 0 4px 15px rgba(99, 102, 241, 0.15);
    ">
        <h3 style="
            color: #1a1a2e;
            text-align: center;
            margin: 0 0 1rem 0;
            font-size: 1.1rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 1px;
        ">Bộ Lọc Dữ Liệu</h3>
    </div>
    """, unsafe_allow_html=True)
    
    # Price Range Filter
    st.sidebar.markdown("**Khoảng Giá**")
    price_range = st.sidebar.slider(
        "Chọn khoảng giá (VND)",
        0, 500000, (0, 500000),
        step=10000,
        help="Lọc sản phẩm theo giá bán hiện tại",
        label_visibility="collapsed"
    )
    
    # Category Filter
    st.sidebar.markdown("**Danh Mục**")
    category_filter = st.sidebar.multiselect(
        "Chọn danh mục",
        ["Tất cả", "Sách thiếu nhi", "Văn học", "Kinh tế", "Khoa học", "Giáo khoa"],
        default=["Tất cả"],
        help="Chọn một hoặc nhiều danh mục để phân tích",
        label_visibility="collapsed"
    )
    
    # Rating Filter
    st.sidebar.markdown("**Đánh Giá Tối Thiểu**")
    min_rating = st.sidebar.select_slider(
        "Rating tối thiểu",
        options=[0.0, 1.0, 2.0, 3.0, 3.5, 4.0, 4.5, 5.0],
        value=0.0,
        help="Chỉ hiển thị sản phẩm có rating >= giá trị này",
        label_visibility="collapsed"
    )
    
    # Discount Filter
    st.sidebar.markdown("**Tỷ Lệ Giảm Giá**")
    show_discounted_only = st.sidebar.checkbox(
        "Chỉ hiển thị sản phẩm có giảm giá",
        value=False,
        help="Lọc chỉ các sản phẩm đang có chương trình giảm giá"
    )
    
    # Reset button
    if st.sidebar.button("Đặt Lại Tất Cả", help="Reset về giá trị mặc định"):
        st.rerun()
    
    # Professional export section
    st.sidebar.markdown("---")
    st.sidebar.markdown("""
    <div style="
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.15), rgba(5, 150, 105, 0.15));
        padding: 1rem;
        border-radius: 12px;
        margin: 1rem 0;
        text-align: center;
        border: 2px solid rgba(16, 185, 129, 0.3);
    ">
        <h4 style="color: white; margin: 0 0 0.5rem 0;">Xuất Dữ Liệu</h4>
        <small style="color: rgba(255,255,255,0.8);">Tải dữ liệu đã lọc</small>
    </div>
    """, unsafe_allow_html=True)


# Enhanced Professional Header
st.markdown("""
<div class="eda-header">
    <h1 style="color: #2c3e50; font-size: 3rem; margin: 0;"> Phân tích EDA</h1>
    <h2 style="color: #667eea; font-size: 1.5rem; margin: 0.5rem 0;"> Phân tích đánh giá hiệu quả việc giảm giá sản phẩm tới doanh thu </h2>
    <p style="color: #666; font-size: 1.1rem; opacity: 0.8;"> Dữ liệu phản ánh từ nhà sách tiki</p>
</div>
""", unsafe_allow_html=True)

# Clean section name for logic
section_clean = section.split(" (")[0]

# ================================
# LOAD DATA
# ================================
def load_data():
    """Load data với enhanced error handling"""
    try:
        data = pd.read_csv("data/processed/clean_products_data.csv")
        st.success(f"Successfully loaded {len(data):,} products data")
        return data
    except FileNotFoundError:
        st.error("Data not found. Please run data processing first.")
        return None

# Load data
df = load_data()

if df is not None:
    # Apply filters
    df_filtered = df.copy()
    
    # Price range filter
    if 'price' in df_filtered.columns:
        df_filtered = df_filtered[
            (df_filtered['price'] >= price_range[0]) & 
            (df_filtered['price'] <= price_range[1])
        ]
    
    # Category filter
    if "Tất cả" not in category_filter and len(category_filter) > 0:
        if 'category_name' in df_filtered.columns:
            df_filtered = df_filtered[df_filtered['category_name'].isin(category_filter)]
    
    # Rating filter
    if 'rating_average' in df_filtered.columns:
        df_filtered = df_filtered[df_filtered['rating_average'] >= min_rating]
    
    # Discount filter
    if show_discounted_only:
        if 'original_price' in df_filtered.columns and 'price' in df_filtered.columns:
            df_filtered['has_discount'] = df_filtered['original_price'] > df_filtered['price']
            df_filtered = df_filtered[df_filtered['has_discount']]
            df_filtered = df_filtered.drop('has_discount', axis=1)
    
    # Show filter results
    if len(df_filtered) < len(df):
        col_info, col_download = st.columns([3, 1])
        with col_info:
            st.info(f"Đã lọc: **{len(df_filtered):,}** sản phẩm (từ {len(df):,} tổng)")
        with col_download:
            csv = df_filtered.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="Tải CSV",
                data=csv,
                file_name=f'tiki_filtered_data_{len(df_filtered)}_products.csv',
                mime='text/csv',
                help="Tải dữ liệu đã lọc dưới dạng CSV"
            )
    
    # Use filtered data for analysis
    df = df_filtered
    
    # Quick Stats Summary
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.markdown(f"""
        <div class="stat-card">
            <h3>Sản Phẩm</h3>
            <h1>{len(df):,}</h1>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        avg_price = df['price'].mean() if 'price' in df.columns else 0
        st.markdown(f"""
        <div class="stat-card">
            <h3>Giá Trung Bình</h3>
            <h1>{avg_price:,.0f}đ</h1>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        avg_rating = df['rating_average'].mean() if 'rating_average' in df.columns else 0
        st.markdown(f"""
        <div class="stat-card">
            <h3>Đánh Giá TB</h3>
            <h1>{avg_rating:.2f}</h1>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        total_sold = df['quantity_sold_value'].sum() if 'quantity_sold_value' in df.columns else 0
        st.markdown(f"""
        <div class="stat-card">
            <h3>Tổng Bán Ra</h3>
            <h1>{total_sold:,.0f}</h1>
        </div>
        """, unsafe_allow_html=True)
    
    with col5:
        categories = df['category_name'].nunique() if 'category_name' in df.columns else 0
        st.markdown(f"""
        <div class="stat-card">
            <h3>Danh Mục</h3>
            <h1>{categories}</h1>
        </div>
        """, unsafe_allow_html=True)


    # Enhanced Analysis Sections với professional cards
    st.markdown('<div class="analysis-card">', unsafe_allow_html=True)
    
    # ===========================================================================================
    # TRANG 1: TỔNG QUAN THỊ TRƯỜNG & SẢN PHẨM (Gom: Tổng quan + Giá + NLP)
    # ===========================================================================================  
    if "Tổng Quan Thị Trường" in section:
        st.markdown("""
        <h2 style="color: #2c3e50; text-align: center; margin-bottom: 2rem;">
             Tổng Quan Thị Trường & Sản Phẩm
        </h2>
        <p style="text-align: center; color: #666; margin-bottom: 2rem;">
            Hiểu tổng quan thị trường, phân bố sản phẩm và chiến lược giá
        </p>
        """, unsafe_allow_html=True)

        # --- PHẦN 1: THỐNG KÊ MÔ TẢ VÀ TƯƠNG QUAN ---
        st.markdown("###  Thống Kê Tổng Quan")
        col1, col2 = st.columns([1, 1])
        with col1:
            st.markdown("**Bảng Thống Kê Mô Tả**")
            if df is not None:
                stats_df = eda.get_descriptive_stats(df)
                st.dataframe(stats_df, use_container_width=True)
                st.caption(" Ý nghĩa: Cho biết phân bố giá, rating, số bán - giúp phát hiện outliers và xu hướng chính")
            
        with col2:
            st.markdown("**Ma Trận Tương Quan**")
            if df is not None:
                corr_fig = eda.plot_correlation_heatmap(df)
                st.plotly_chart(corr_fig, use_container_width=True)
                st.caption(" Ý nghĩa: Hệ số tương quan cho biết mối quan hệ giữa các biến (giá-doanh số, rating-doanh số)")

        st.markdown("---")

        # --- PHẦN 2: TOP SẢN PHẨM ---
        st.markdown("###  Top Sản Phẩm")
        col3, col4 = st.columns([1, 1])
        with col3:
            st.markdown("**Top 10 Bán Chạy Nhất**")
            st.markdown(eda.get_top_selling_products_html(df), unsafe_allow_html=True)
            st.caption(" Ý nghĩa: Benchmark sản phẩm flagship để học hỏi chiến lược")
        with col4:
            st.markdown("**Top 10 Rating Cao Nhất**")
            st.markdown(eda.get_top_rated_products_html(df), unsafe_allow_html=True)
            st.caption(" Ý nghĩa: Sản phẩm chất lượng cao - xem xét giá và chiến lược của họ")

        st.markdown("---")

        # --- PHẦN 3: PHÂN TÍCH GIÁ ---
        st.markdown("###  Phân Tích Phân Bố Giá")
        
        fig_price = eda.plot_price_distributions_side_by_side(df)
        st.plotly_chart(fig_price, use_container_width=True)
        st.caption("💡 Ý nghĩa: So sánh giá bán vs giá gốc - hiểu mức độ và phân bố giảm giá trong thị trường")

        col5, col6 = st.columns(2)
        with col5:
            st.markdown("**Phân Bố Tỷ Lệ Chiết Khấu**")
            fig_discount = eda.plot_discount_rate_histogram(df)
            st.plotly_chart(fig_discount, use_container_width=True)
            st.caption("💡 Ý nghĩa: Xem mức giảm giá phổ biến nhất - thường 20-30%")
            
        with col6:
            st.markdown("**Doanh Số Theo Phân Khúc Giá**")
            fig_seg_sales = eda.plot_segment_sales_waterfall(df)
            st.plotly_chart(fig_seg_sales, use_container_width=True)
            st.caption("💡 Ý nghĩa: Phân khúc giá nào đóng góp doanh số nhiều nhất")

        col7, col8 = st.columns(2)
        with col7:
            st.markdown("**Rating Theo Phân Khúc Giá**")
            fig_rating_seg = eda.plot_segment_rating_bar(df)
            st.plotly_chart(fig_rating_seg, use_container_width=True)
            st.caption("💡 Ý nghĩa: Kiểm tra 'đắt hơn = chất lượng hơn?' (value for money)")
            
        with col8:
            st.markdown("**Word Cloud Tên Sản Phẩm**")
            try:
                wc_img = eda.generate_product_wordcloud(df)
                st.image(wc_img, use_container_width=True)
                st.caption("💡 Ý nghĩa: Phát hiện xu hướng từ khóa hot trong tên sách")
            except Exception as e:
                st.warning(f"Không thể tạo Word Cloud: {e}")

        st.markdown("---")

        # --- PHẦN 4: GIÁ THEO DANH MỤC ---
        st.markdown("###  Chiến Lược Giá Theo Danh Mục")
        col9, col10 = st.columns(2)
        with col9:
            fig_price_cat = eda.plot_price_vs_category_histogram(df)
            st.plotly_chart(fig_price_cat, use_container_width=True)
            st.caption(" Ý nghĩa: Sản phẩm định giá trên/dưới mức trung bình danh mục")
        with col10:
            fig_price_cat_bar = eda.plot_price_vs_category_histogram_bar(df)
            st.plotly_chart(fig_price_cat_bar, use_container_width=True)
            st.caption("💡 Ý nghĩa: Hiệu suất chiến lược giá theo từng danh mục")

        # INSIGHTS BOX
        high_price_products = len(df[df['price'] > df['price'].quantile(0.8)])
        mid_segment_pct = len(df[(df['price'] >= df['price'].quantile(0.3)) & (df['price'] <= df['price'].quantile(0.7))]) / len(df) * 100
        num_categories = df['category_name'].nunique()
        
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #667eea, #764ba2); color: white; 
                    padding: 2rem; border-radius: 15px; margin-top: 2rem;">
            <h3>📌 Tóm Tắt Thị Trường</h3>
            <ul>
                <li><strong>Phân khúc trung cấp:</strong> Chiếm {mid_segment_pct:.0f}% lượng bán</li>
                <li><strong>Số danh mục:</strong> {num_categories} danh mục khác nhau</li>
                <li><strong>Sản phẩm cao cấp:</strong> {high_price_products:,} sản phẩm có tiềm năng tối ưu giá</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

    # ===========================================================================================
    # TRANG 2: HIỆU QUẢ GIẢM GIÁ & DOANH THU (Gom: Doanh số + Rating + Reviews impact)
    # ===========================================================================================
    elif "Hiệu Quả Giảm Giá" in section:
        st.markdown("""
        <h2 style="color: #2c3e50; text-align: center; margin-bottom: 2rem;">
             Phân Tích Hiệu Quả Giảm Giá & Doanh Thu
        </h2>
        <p style="text-align: center; color: #666; margin-bottom: 2rem;">
             <strong>TRANG QUAN TRỌNG NHẤT</strong> - Đánh giá tác động của chiến lược giảm giá lên doanh thu và rating
        </p>
        """, unsafe_allow_html=True)

        # --- PHẦN 1: TÁC ĐỘNG GIẢM GIÁ LÊN DOANH THU ---
        st.markdown("###  Tác Động Giảm Giá Lên Doanh Thu")
        
        st.markdown("**Scatter: Tỷ Lệ Giảm Giá vs Doanh Thu**")
        fig_disc_rev = eda.plot_discount_vs_revenue_scatter(df)
        st.plotly_chart(fig_disc_rev, use_container_width=True)
        st.caption(" **QUAN TRỌNG**: Biểu đồ core để đánh giá liệu giảm giá có tăng doanh thu không")

        st.markdown("**Giảm Giá vs Doanh Số Theo Từng Danh Mục**")
        fig_disc_cat = eda.plot_discount_vs_sales_by_category(df)
        st.plotly_chart(fig_disc_cat, use_container_width=True)
        st.caption(" Ý nghĩa: Hiệu quả giảm giá khác nhau ở từng thể loại sách")

        st.markdown("---")

        # --- PHẦN 2: ĐỘ CO GIÃN GIÁ ---
        st.markdown("###  Độ Co Giãn Giá Theo Danh Mục")
        col1, col2 = st.columns(2)
        with col1:
            fig_elasticity = eda.plot_price_elasticity_by_category(df)
            st.plotly_chart(fig_elasticity, use_container_width=True)
        with col2:
            st.markdown("""
            <div style="background: #f8f9fa; padding: 1.5rem; border-radius: 10px; border-left: 4px solid #667eea;">
                <h4> Cách Đọc Độ Co Giãn Giá</h4>
                <ul>
                    <li><strong>Hệ số < -1 (Nhạy cảm):</strong> Giá tăng 1% → Bán giảm >1%. <span style="color: green;">NÊN giảm giá!</span></li>
                    <li><strong>Hệ số > -1 (Ít nhạy cảm):</strong> Khách ít quan tâm giá. <span style="color: blue;">Có thể tăng giá nhẹ</span></li>
                    <li><strong>Hệ số > 0:</strong> Bất thường (nhiễu dữ liệu)</li>
                </ul>
                <p><em>Danh mục nào nên giảm giá? → Xem những danh mục có hệ số < -1</em></p>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("---")

        # --- PHẦN 3: TOP DOANH THU VÀ TREEMAP ---
        st.markdown("###  Phân Bố Doanh Thu")
        
        fig_top20_rev = eda.plot_top20_revenue_books(df)
        st.plotly_chart(fig_top20_rev, use_container_width=True)
        st.caption(" Ý nghĩa: Top 20 sản phẩm doanh thu cao - học hỏi chiến lược định giá của họ")

        col3, col4 = st.columns(2)
        with col3:
            fig_treemap = eda.plot_revenue_treemap(df)
            st.plotly_chart(fig_treemap, use_container_width=True)
            st.caption(" Ý nghĩa: Tỷ trọng doanh thu theo thể loại - diện tích = doanh thu")
        with col4:
            st.markdown("**Phân Phối Rating**")
            fig_rating = eda.plot_rating_distribution(df)
            st.plotly_chart(fig_rating, use_container_width=True)
            st.caption(" Ý nghĩa: Phân bố rating - lệch phải tốt, lệch trái xấu")

        st.markdown("---")

        # --- PHẦN 4: RATING VS DOANH SỐ ---
        st.markdown("###  Mối Quan Hệ Rating & Doanh Số")
        
        fig_score = eda.plot_score_vs_sales_comparison(df)
        st.plotly_chart(fig_score, use_container_width=True)
        st.caption(" Ý nghĩa: Rating cao có bán được nhiều hơn không?")

        col5, col6 = st.columns(2)
        with col5:
            fig_rating_heatmap = eda.plot_rating_vs_review_heatmap(df)
            st.plotly_chart(fig_rating_heatmap, use_container_width=True)
            st.caption(" Ý nghĩa: Mật độ sản phẩm theo rating và số review")
        with col6:
            fig_rv_his = eda.plot_review_rate_histogram(df)
            st.plotly_chart(fig_rv_his, use_container_width=True)
            st.caption(" Ý nghĩa: % khách hàng để lại đánh giá")

        st.markdown("---")

        # --- PHẦN 5: PHÂN TÍCH REVIEWS (IMPACT) ---
        st.markdown("###  Tác Động Giảm Giá Lên Rating Từ Reviews")
        
        # Load reviews data
        try:
            df_reviews = pd.read_csv('data/processed/clean_reviews_data.csv')
            st.success(f"Đã tải {len(df_reviews):,} reviews từ {df_reviews['product_id'].nunique():,} sản phẩm")
            
            # KPI Cards
            col_kpi1, col_kpi2, col_kpi3, col_kpi4 = st.columns(4)
            with col_kpi1:
                avg_rating = df_reviews['rating'].mean()
                st.metric("Rating TB", f"{avg_rating:.2f} ⭐")
            with col_kpi2:
                rating_5_pct = (df_reviews['rating'] == 5).mean() * 100
                st.metric("5 Sao", f"{rating_5_pct:.1f}%")
            with col_kpi3:
                rating_1_pct = (df_reviews['rating'] == 1).mean() * 100
                st.metric("1 Sao", f"{rating_1_pct:.1f}%")
            with col_kpi4:
                positive_pct = ((df_reviews['rating'] >= 4).sum() / len(df_reviews)) * 100
                st.metric("Tích Cực (4-5⭐)", f"{positive_pct:.1f}%")

            col7, col8 = st.columns(2)
            with col7:
                fig_sentiment = eda.plot_reviews_sentiment_donut(df_reviews)
                st.plotly_chart(fig_sentiment, use_container_width=True)
                st.caption(" Ý nghĩa: Tỷ lệ Positive/Neutral/Negative")
            with col8:
                fig_discount_impact = eda.plot_discount_impact_on_rating(df_reviews, df)
                st.plotly_chart(fig_discount_impact, use_container_width=True)
                st.caption(" **QUAN TRỌNG**: Sản phẩm giảm giá có rating khác biệt?")

            col9, col10 = st.columns(2)
            with col9:
                fig_vs_sales = eda.plot_reviews_vs_sales(df_reviews, df)
                st.plotly_chart(fig_vs_sales, use_container_width=True)
                st.caption(" Ý nghĩa: Nhiều review = nhiều doanh số?")
            with col10:
                fig_pie = eda.plot_reviews_rating_pie(df_reviews)
                st.plotly_chart(fig_pie, use_container_width=True)
                st.caption(" Ý nghĩa: Tỷ lệ chi tiết từng mức sao")

        except FileNotFoundError:
            st.warning("Không tìm thấy file reviews. Bỏ qua phần phân tích reviews.")

        # INSIGHTS BOX
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #10B981, #059669); color: white; 
                    padding: 2rem; border-radius: 15px; margin-top: 2rem;">
            <h3>📌 Kết Luận Về Hiệu Quả Giảm Giá</h3>
            <ul>
                <li><strong>Scatter Plot:</strong> Kiểm tra độ dốc - nếu dốc lên = giảm giá hiệu quả</li>
                <li><strong>Độ co giãn:</strong> Danh mục có hệ số < -1 nên được ưu tiên giảm giá</li>
                <li><strong>Rating:</strong> Theo dõi xem giảm giá có ảnh hưởng tiêu cực đến rating không</li>
                <li><strong>Reviews:</strong> Số reviews tương quan với doanh số - khuyến khích khách review</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

    # ===========================================================================================
    # TRANG 3: PHÂN TÍCH ĐỐI THỦ & SELLER (Gom: Category/Seller + Reviews còn lại)
    # ===========================================================================================
    elif "Phân Tích Đối Thủ" in section:
        st.markdown("""
        <h2 style="color: #2c3e50; text-align: center; margin-bottom: 2rem;">
             Phân Tích Đối Thủ & Seller Performance
        </h2>
        <p style="text-align: center; color: #666; margin-bottom: 2rem;">
            Benchmark đối thủ cạnh tranh, phân tích seller và đánh giá chất lượng dịch vụ
        </p>
        """, unsafe_allow_html=True)

        # --- PHẦN 1: PHÂN TÍCH DANH MỤC ---
        st.markdown("###  Performance Theo Danh Mục")
        
        col1, col2 = st.columns(2)
        with col1:
            fig_top_cat = eda.plot_category_sales_revenue_dual_axis(df)
            st.plotly_chart(fig_top_cat, use_container_width=True)
            st.caption(" Ý nghĩa: So sánh số bán (volume) và doanh thu (value)")
        with col2:
            fig_rate_cat = eda.plot_rating_review_bubble_by_category(df)
            st.plotly_chart(fig_rate_cat, use_container_width=True)
            st.caption(" Ý nghĩa: Danh mục có rating cao + nhiều review = chất lượng + engagement")

        col3, col4 = st.columns(2)
        with col3:
            fig_disc_cat = eda.plot_discount_by_category(df)
            st.plotly_chart(fig_disc_cat, use_container_width=True)
            st.caption(" Ý nghĩa: Chiến lược discount của từng danh mục")
        with col4:
            fig_cat_heatmap = eda.plot_category_heatmap(df)
            st.plotly_chart(fig_cat_heatmap, use_container_width=True)
            st.caption(" Ý nghĩa: So sánh đa chiều: rating, doanh số, discount, doanh thu")

        st.markdown("---")

        # --- PHẦN 2: PHÂN TÍCH SELLER ---
        st.markdown("###  Phân Tích Seller")
        
        try:
            df_s = pd.read_csv('data/processed/clean_sellers_data.csv')
            st.success(f"Đã tải {len(df_s):,} sellers")
            
            col5, col6 = st.columns(2)
            with col5:
                fig_top_sellers = eda.plot_top_sellers(df_s)
                st.plotly_chart(fig_top_sellers, use_container_width=True)
                st.caption(" Ý nghĩa: Đối thủ cạnh tranh mạnh nhất")
            with col6:
                fig_seller_level = eda.plot_seller_price_level(df_s)
                st.plotly_chart(fig_seller_level, use_container_width=True)
                st.caption(" Ý nghĩa: Định vị seller theo giá & số lượng sản phẩm")

            st.markdown("---")

            # Topic Modeling
            st.markdown("###  Phân Tích Chuyên Môn Hóa Seller")
            n_clusters = st.slider("Số lượng Topic:", min_value=3, max_value=12, value=6)
            
            with st.spinner("Đang phân tích topics..."):
                df_topics, topic_labels = eda.create_topics(df_s, n_clusters=n_clusters)
            
            st.markdown("**Các Topic Phát Hiện:**")
            topic_cols = st.columns(3)
            for idx, (tid, label) in enumerate(topic_labels.items()):
                with topic_cols[idx % 3]:
                    st.info(f"**{tid}:** {label}")

            # Word clouds
            images = eda.plot_topic_wordclouds(df_topics)
            topic_items = list(images.items())
            
            for i in range(0, len(topic_items), 3):
                cols = st.columns(3)
                for idx, (topic_label, img) in enumerate(topic_items[i:i+3]):
                    with cols[idx]:
                        st.image(img, caption=topic_label, use_container_width=True)

            col7, col8 = st.columns(2)
            with col7:
                fig_heatmap = eda.plot_topic_distribution_by_shop(df_topics, top_n_shops=10)
                st.plotly_chart(fig_heatmap, use_container_width=True)
                st.caption(" Ý nghĩa: Shop nào bán loại sách nào")
            with col8:
                fig_stacked = eda.plot_topic_stacked_by_shop(df_topics, top_n_shops=10)
                st.plotly_chart(fig_stacked, use_container_width=True)
                st.caption(" Ý nghĩa: Phân bố chuyên môn hóa của từng seller")

        except FileNotFoundError:
            st.warning("Không tìm thấy file sellers. Bỏ qua phần phân tích seller.")

        st.markdown("---")

        # --- PHẦN 3: REVIEWS CHI TIẾT ---
        st.markdown("###  Phân Tích Reviews Chi Tiết")
        
        try:
            df_reviews = pd.read_csv('data/processed/clean_reviews_data.csv')
            
            col9, col10 = st.columns(2)
            with col9:
                fig_cat = eda.plot_reviews_by_category(df_reviews, df)
                st.plotly_chart(fig_cat, use_container_width=True)
                st.caption("Ý nghĩa: Danh mục nào được đánh giá tốt nhất?")
            with col10:
                fig_length = eda.plot_review_length_analysis(df_reviews)
                st.plotly_chart(fig_length, use_container_width=True)
                st.caption("Ý nghĩa: Reviews dài thường ở rating thấp (complain)")

            col11, col12 = st.columns(2)
            with col11:
                st.markdown("**Word Cloud Reviews**")
                try:
                    wc_img = eda.generate_reviews_wordcloud(df_reviews)
                    if wc_img:
                        st.image(wc_img, use_container_width=True)
                except Exception:
                    st.info("Không thể tạo Word Cloud")
            with col12:
                st.markdown("**Top Reviews Hữu Ích Nhất**")
                st.markdown(eda.get_top_helpful_reviews_html(df_reviews), unsafe_allow_html=True)

            fig_compare = eda.plot_rating_comparison(df_reviews, df)
            st.plotly_chart(fig_compare, use_container_width=True)
            st.caption(" Ý nghĩa: Kiểm tra tính nhất quán - rating hiển thị vs rating thực")

            fig_timeline = eda.plot_reviews_timeline(df_reviews)
            if fig_timeline:
                st.plotly_chart(fig_timeline, use_container_width=True)
                st.caption(" Ý nghĩa: Xu hướng review theo thời gian")

        except FileNotFoundError:
            st.warning("Không tìm thấy file reviews.")

        # INSIGHTS BOX
        st.markdown("""
        <div style="background: linear-gradient(135deg, #6366F1, #8B5CF6); color: white; 
                    padding: 2rem; border-radius: 15px; margin-top: 2rem;">
            <h3>📌 Insights Cạnh Tranh</h3>
            <ul>
                <li><strong>Benchmark seller:</strong> Học hỏi từ top sellers về chiến lược giá và sản phẩm</li>
                <li><strong>Chuyên môn hóa:</strong> Mỗi seller có topic riêng - tìm khoảng trống thị trường</li>
                <li><strong>Quality insights:</strong> Reviews chi tiết cho biết điểm mạnh/yếu cần cải thiện</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

# Close the analysis card
st.markdown('</div>', unsafe_allow_html=True)

