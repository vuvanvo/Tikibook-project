import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from modules import eda
import streamlit.components.v1 as components

# Page configuration
st.set_page_config(
    page_title="EDA - Data Explorer",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded"
)

# Enhanced Professional CSS Styling - PASTEL BLUE THEME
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
    
    /* Force all text to be dark blue-grey */
    .stApp *, .main * {
        color: #2c3e50;
    }
    
    .stApp p, .stApp span, .stApp div, .stApp label {
        color: #2c3e50 !important;
    }
    
    /* Headings dark color */
    h1, h2, h3, h4, h5, h6 {
        color: #1a1a2e !important;
    }
    
    /* Markdown text */
    .stMarkdown, .stMarkdown p, .stMarkdown span, .stMarkdown div {
        color: #2c3e50 !important;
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
    
    /* Professional header styling - BLUE THEME */
    .eda-header {
        background: linear-gradient(135deg, #ffffff 0%, #E3F2FD 100%);
        padding: 2rem 1.5rem;
        border-radius: 20px;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 4px 20px rgba(33, 150, 243, 0.1);
        border: 1px solid #BBDEFB;
        width: 100%;
        max-width: 100%;
    }
    
    .eda-header h1 {
        font-size: clamp(2rem, 4vw, 2.5rem) !important;
        margin: 0 !important;
        color: #1565C0 !important; /* Dark Blue */
    }
    
    .eda-header h2 {
        font-size: clamp(1rem, 2.5vw, 1.3rem) !important;
        margin: 0.5rem 0 !important;
        color: #42A5F5 !important; /* Lighter Blue */
    }
    
    .eda-header p {
        font-size: clamp(0.9rem, 2vw, 1rem) !important;
        color: #546E7A !important;
    }
    
    /* Analysis section cards - Light theme */
    .analysis-card {
        background: #ffffff;
        border-radius: 20px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.05);
        border: 1px solid #E3F2FD;
        transition: all 0.3s ease;
        width: 100%;
        max-width: 100%;
        color: #2c3e50;
    }
    
    .analysis-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 8px 30px rgba(33, 150, 243, 0.1);
        border-color: #90CAF9;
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
    
    /* Stats cards - White theme with BLUE accents */
    .stat-card {
        background: #ffffff;
        color: #2c3e50;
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
        box-shadow: 0 4px 15px rgba(33, 150, 243, 0.1);
        border: 1px solid #E3F2FD;
        border-left: 4px solid #42A5F5;
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
    }
    
    .stat-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 25px rgba(33, 150, 243, 0.2);
        border-left-color: #1976D2;
    }
    
    .stat-card h3 {
        font-size: clamp(0.8rem, 2vw, 1rem) !important;
        margin: 0.5rem 0 !important;
        font-weight: 600 !important;
        color: #78909C !important;
        text-transform: uppercase;
    }
    
    .stat-card h1 {
        font-size: clamp(1.5rem, 4vw, 2.2rem) !important;
        margin: 0 !important;
        font-weight: 700 !important;
        line-height: 1.2 !important;
        color: #1976D2 !important; /* Strong Blue */
    }
    
    /* Selection box styling - BLUE theme */
    .stSelectbox > div > div {
        background: #ffffff !important;
        border-radius: 15px;
        border: 2px solid #42A5F5;
        color: #2c3e50 !important;
    }
    
    .stSelectbox label {
        color: #2c3e50 !important;
    }
    
    /* Sidebar styling - White */
    section[data-testid="stSidebar"] {
        background: #ffffff !important;
        color: #2c3e50 !important;
        border-right: 1px solid #E3F2FD;
    }
    
    section[data-testid="stSidebar"] * {
        color: #2c3e50 !important;
    }
    
    section[data-testid="stSidebar"] .stMarkdown,
    section[data-testid="stSidebar"] .stMarkdown p,
    section[data-testid="stSidebar"] .stMarkdown span {
        color: #2c3e50 !important;
    }
    
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] h4,
    section[data-testid="stSidebar"] label {
        color: #1565C0 !important;
    }
    
    section[data-testid="stSidebar"] a {
        color: #42A5F5 !important;
    }
    
    /* Sidebar selectbox */
    section[data-testid="stSidebar"] .stSelectbox > div > div {
        color: #2c3e50 !important;
        background: #F0F8FF !important;
        border-color: #90CAF9 !important;
    }
    
    section[data-testid="stSidebar"] .stSelectbox > div > div > div {
        color: #2c3e50 !important;
    }
    
    .sidebar-content {
        background: #ffffff;
        border-radius: 15px;
        padding: 1.5rem;
        margin: 1rem 0;
        border: 1px solid #E3F2FD;
        color: #2c3e50 !important;
    }
    
    /* Text colors - FORCE DARK BLUE */
    h1, h2, h3, h4, h5, h6 {
        color: #1565C0 !important;
    }
    
    /* Table and dataframe text */
    .stDataFrame, .stTable {
        color: #2c3e50 !important;
    }
    
    /* Success message */
    .stSuccess {
        color: #2c3e50 !important;
        background-color: #E3F2FD !important;
        border-color: #90CAF9 !important;
    }
    
    p, span, div {
        color: #2c3e50;
    }
    
    /* Markdown text */
    .stMarkdown {
        color: #2c3e50 !important;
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

    /* Sidebar Styling */
    .css-1d391kg {
        background: #ffffff !important;
    }
    
    /* Enhanced Selectbox Styling */
    .stSelectbox > label {
        color: #2c3e50 !important;
        display: block !important;
    }
    
    .stSelectbox > div > div {
        background: #ffffff !important;
        border: 2px solid #42A5F5 !important;
        border-radius: 12px !important;
        color: #2c3e50 !important;
        font-weight: 500 !important;
        box-shadow: 0 4px 15px rgba(66, 165, 245, 0.1) !important;
        transition: all 0.3s ease !important;
    }
    
    .stSelectbox > div > div:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px rgba(66, 165, 245, 0.2) !important;
        border-color: #1976D2 !important;
    }
    
    .stSelectbox > div > div > div {
        color: #2c3e50 !important;
        background: transparent !important;
        font-weight: 500 !important;
    }
    
    /* Dropdown options styling */
    .stSelectbox [data-baseweb="select"] > div {
        background: #ffffff !important;
        border: 2px solid #42A5F5 !important;
        color: #2c3e50 !important;
    }
    
    /* Dropdown menu styling */
    [data-baseweb="popover"] {
        background: #ffffff !important;
        border-radius: 12px !important;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1) !important;
        border: 1px solid #E3F2FD !important;
    }
    
    [role="option"] {
        color: #2c3e50 !important;
        background: transparent !important;
        padding: 0.8rem 1rem !important;
        transition: all 0.3s ease !important;
    }
    
    [role="option"]:hover {
        background: #E3F2FD !important;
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
    # Custom container cho Analysis Type Selector - BLUE GRADIENT
    st.markdown("""
    <div style="
        background: linear-gradient(135deg, #42A5F5, #1976D2);
        padding: 1.5rem;
        border-radius: 15px;
        margin-bottom: 1rem;
        box-shadow: 0 8px 25px rgba(66, 165, 245, 0.3);
        border: none;
    ">
        <h3 style="
            color: white !important;
            text-align: center;
            margin: 0;
            font-size: 1.1rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 1px;
        ">CHOOSE ANALYSIS TYPE</h3>
    </div>
    """, unsafe_allow_html=True)
    
    # Analysis Type Selector
    section = st.selectbox(
        "Chọn loại phân tích:",
        [
            " Tổng quan thị trường và sản phẩm",
            " Tương quan giảm giá - rating - doanh thu",
            " Phân tích danh mục và seller"
        ],
        key="analysis_selector"
    )
    
    # Professional Filters Section - BLUE BORDER
    st.sidebar.markdown("""
    <div style="
        background: #ffffff;
        padding: 1.5rem;
        border-radius: 15px;
        margin: 1.5rem 0;
        border: 2px solid #42A5F5;
        box-shadow: 0 4px 15px rgba(66, 165, 245, 0.15);
    ">
        <h3 style="
            color: #1565C0 !important;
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
    
    # Professional export section - BLUE TINT
    st.sidebar.markdown("---")
    st.sidebar.markdown("""
    <div style="
        background: linear-gradient(135deg, #E3F2FD, #BBDEFB);
        padding: 1rem;
        border-radius: 12px;
        margin: 1rem 0;
        text-align: center;
        border: 2px solid #90CAF9;
    ">
        <h4 style="color: #1565C0 !important; margin: 0 0 0.5rem 0;">Xuất Dữ Liệu</h4>
        <small style="color: #546E7A;">Tải dữ liệu đã lọc</small>
    </div>
    """, unsafe_allow_html=True)


# Enhanced Professional Header
st.markdown("""
<div class="eda-header">
    <h1 style="color: #1565C0; font-size: 3rem; margin: 0;"> EXPLORATORY DATA ANALYSIS</h1>
    <h2 style="color: #42A5F5; font-size: 1.5rem; margin: 0.5rem 0;"> Khám phá phân tích giúp thấu hiểu toàn diện bức tranh dữ liệu, phát hiện sớm các bất thường và định hướng chính xác cho việc xây dựng mô hình hoặc chiến lược kinh doanh. </h2>
    <p style="color: #546E7A; font-size: 1.1rem; opacity: 0.8;"> Dữ liệu phản ánh từ ngành hàng sách trên nền tảng Tiki</p>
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
    st.markdown("---")
    
    # ===========================================================================================
    # TRANG 1: TỔNG QUAN THỊ TRƯỜNG & SẢN PHẨM
    # ===========================================================================================  
    if "Tổng quan thị trường và sản phẩm" in section:
        st.markdown("""
        <h2 style="text-align: center; margin-bottom: 2rem; color: #42A5F5; font-size: 50px;">
            TỔNG QUAN THỊ TRƯỜNG VÀ SẢN PHẨM
        </h2>
        <p style="text-align: center; color: #546E7A; margin-bottom: 2rem; font-size: 30px;">
            Hiểu tổng quan thị trường, phân bố sản phẩm và chiến lược giá
        </p>
        """, unsafe_allow_html=True)

        # --- PHẦN 1: THỐNG KÊ MÔ TẢ VÀ TƯƠNG QUAN ---
        st.markdown("""
        <div style="margin-top: 3rem;">
            <h2 style="text-align: center; margin-bottom: 2rem; color: #42A5F5;">
                THỐNG KÊ TỔNG QUAN
            </h2>
        </div>
        """, unsafe_allow_html=True)
        col1, col2 = st.columns([1, 1])
        with col1:
            st.markdown("""
            <div>
                <h4 style="text-align: center; color: #64B5F6; font-size: 20px;">
                    Bảng thống kê mô tả
                </h4>
            </div>
            """, unsafe_allow_html=True)
            if df is not None:
                stats_df = eda.get_descriptive_stats(df)
                st.dataframe(stats_df, use_container_width=True)
                st.caption("""
                           <i>Cung cấp cái nhìn tổng quan về các đặc tính chính của dữ liệu sản phẩm như giá, đánh giá, doanh số.</i>
                           """, unsafe_allow_html=True)
            
        with col2:
            st.markdown("""
            <div>
                <h4 style="text-align: center; color: #64B5F6; font-size: 20px;">
                    Ma trận tương quan
                </h4>
            </div>
            """, unsafe_allow_html=True)
            if df is not None:
                corr_fig = eda.plot_correlation_heatmap(df)
                st.plotly_chart(corr_fig, use_container_width=True)
                st.markdown(
                        """
                        <div style='text-align: center; font-style: italic; color: gray; font-size: medium;'>
                            Cho biết mối quan hệ giữa các biến
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
        st.markdown("---")

        # --- PHẦN 2: TOP SẢN PHẨM ---
        st.markdown("""
        <div style="margin-top: 3rem;">
            <h2 style="text-align: center; margin-bottom: 2rem; color: #42A5F5;">
                TOP SẢN PHẨM NỔI BẬT
            </h2>
        </div>
        """, unsafe_allow_html=True)
        col3, col4 = st.columns([1, 1])
        with col3:
            st.markdown("""
            <div>
                <h4 style="text-align: center; color: #64B5F6; font-size: 20px;">
                    Top 10 sản phẩm bán chạy nhất
                </h4>
            </div>
            """, unsafe_allow_html=True)
            st.markdown(eda.get_top_selling_products_html(df), unsafe_allow_html=True)
            st.markdown(
                        """
                        <div style='text-align: center; font-style: italic; color: gray; font-size: medium;'>
                            Benchmark sản phẩm flagship để học hỏi chiến lược
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
        with col4:
            st.markdown("""
            <div>
                <h4 style="text-align: center; color: #64B5F6; font-size: 20px;">
                    Top 10 sản phẩm có rating cao nhất
                </h4>
            </div>
            """, unsafe_allow_html=True)
            st.markdown(eda.get_top_rated_products_html(df), unsafe_allow_html=True)
            st.markdown(
                        """
                        <div style='text-align: center; font-style: italic; color: gray; font-size: medium;'>
                            Đây là những sản phẩm được khách hàng đánh giá cao nhất, có thể tham khảo giá và chiến lược của họ
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

        st.markdown("---")

        # --- PHẦN 3: PHÂN TÍCH GIÁ ---
        st.markdown("""
        <div style="margin-top: 3rem;">
            <h2 style="text-align: center; margin-bottom: 2rem; color: #42A5F5;">
                PHÂN TÍCH GIÁ SẢN PHẨM
            </h2>
        </div>
        """, unsafe_allow_html=True)
        
        fig_price = eda.plot_price_distributions_side_by_side(df)
        st.markdown("""
            <div>
                <h4 style="text-align: center; color: #64B5F6; font-size: 20px;">
                    Phân phối giá
                </h4>
            </div>
            """, unsafe_allow_html=True)
        st.plotly_chart(fig_price, use_container_width=True)
        st.markdown(
                        """
                        <div style='text-align: center; font-style: italic; color: gray; font-size: medium;'>
                            So sánh giá bán vs giá gốc - hiểu mức độ và phân bố giảm giá trong thị trường 
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

        col5, col6 = st.columns(2)
        with col5:
            st.markdown("""
            <div>
                <h4 style="text-align: center; color: #64B5F6; font-size: 20px;">
                    Phân bố tỷ lệ chiết khấu
                </h4>
            </div>
            """, unsafe_allow_html=True)
            fig_discount = eda.plot_discount_rate_histogram(df)
            st.plotly_chart(fig_discount, use_container_width=True)
            st.markdown(
                        """
                        <div style='text-align: center; font-style: italic; color: gray; font-size: medium;'>
                            Xem mức giảm giá phổ biến nhất - thường 20-30%
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
            
        with col6:
            st.markdown("""
            <div>
                <h4 style="text-align: center; color: #64B5F6; font-size: 20px;">
                    Doanh số theo phân khúc giá
                </h4>
            </div>
            """, unsafe_allow_html=True)
            fig_seg_sales = eda.plot_segment_sales_waterfall(df)
            st.plotly_chart(fig_seg_sales, use_container_width=True)
            st.markdown(
                        """
                        <div style='text-align: center; font-style: italic; color: gray; font-size: medium;'>
                            Phân khúc nào đóng góp nhiều doanh số nhất?
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

        col7, col8 = st.columns(2)
        with col7:
            st.markdown("""
            <div>
                <h4 style="text-align: center; color: #64B5F6; font-size: 20px;">
                    Rating theo phân khúc giá
                </h4>
            </div>
            """, unsafe_allow_html=True)
            fig_rating_seg = eda.plot_segment_rating_bar(df)
            st.plotly_chart(fig_rating_seg, use_container_width=True)
            st.markdown(
                        """
                        <div style='text-align: center; font-style: italic; color: gray; font-size: medium;'>
                            Kiểm tra xem phân khúc giá nào có rating tốt nhất, liệu giá cao có đồng nghĩa với chất lượng tốt hơn?
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
            
        with col8:
            st.markdown("""
            <div>
                <h4 style="text-align: center; color: #64B5F6; font-size: 20px;">
                    Word Cloud từ tên sản phẩm
                </h4>
            </div>
            """, unsafe_allow_html=True)
            try:
                wc_img = eda.generate_product_wordcloud(df)
                st.image(wc_img, use_column_width=True)
                st.markdown(
                        """
                        <div style='text-align: center; font-style: italic; color: gray; font-size: medium;'>
                            Từ khóa phổ biến trong tên sản phẩm - hiểu xu hướng và điểm nhấn marketing
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
            except Exception as e:
                st.warning(f"Không thể tạo Word Cloud: {e}")

        st.markdown("---")

        # --- PHẦN 4: GIÁ THEO DANH MỤC ---
        st.markdown("""
        <div style="margin-top: 3rem;">
            <h2 style="text-align: center; margin-bottom: 2rem; color: #42A5F5;">
                CHIẾN LƯỢC GIÁ THEO DANH MỤC
            </h2>
        </div>
        """, unsafe_allow_html=True)
        col9, col10 = st.columns(2)
        with col9:
            st.markdown("""
            <div>
                <h4 style="text-align: center; color: #64B5F6; font-size: 20px;">
                    Phân phối chênh lệch giá so với trung bình danh mục
                </h4>
            </div>
            """, unsafe_allow_html=True)
            fig_price_cat = eda.plot_price_vs_category_histogram(df)
            st.plotly_chart(fig_price_cat, use_container_width=True)
            st.markdown(
                        """
                        <div style='text-align: center; font-style: italic; color: gray; font-size: medium;'>
                           Xem số lượng sản phẩm đang định giá cao hơn hoặc thấp hơn so với trung bình danh mục của chúng
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
        with col10:
            st.markdown("""
            <div>
                <h4 style="text-align: center; color: #64B5F6; font-size: 20px;">
                    Chiến lược định giá
                </h4>
            </div>
            """, unsafe_allow_html=True)
            fig_price_cat_bar = eda.plot_price_vs_category_histogram_bar(df)
            st.plotly_chart(fig_price_cat_bar, use_container_width=True)
            st.markdown(
                        """
                        <div style='text-align: center; font-style: italic; color: gray; font-size: medium;'>
                            Dựa vào một lượng lớn các sản phẩm giá rẻ để thu hút traffic và duy trì vận hành, trong khi doanh thu/lợi nhuận có thể được bổ trợ bởi một nhóm sản phẩm cao cấp.
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
        # INSIGHTS BOX - BLUE THEME
        high_price_products = len(df[df['price'] > df['price'].quantile(0.8)])
        mid_segment_pct = len(df[(df['price'] >= df['price'].quantile(0.3)) & (df['price'] <= df['price'].quantile(0.7))]) / len(df) * 100
        num_categories = df['category_name'].nunique()
        
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #BBDEFB, #42A5F5); color: white; 
                    padding: 2rem; border-radius: 15px; margin-top: 2rem; box-shadow: 0 4px 15px rgba(33, 150, 243, 0.2);">
            <h3 style="color: white;"> Tóm Tắt Thị Trường</h3>
            <ul>
                <li><strong>Phân khúc trung cấp:</strong> Chiếm {mid_segment_pct:.0f}% lượng bán</li>
                <li><strong>Số danh mục:</strong> {num_categories} danh mục khác nhau</li>
                <li><strong>Sản phẩm cao cấp:</strong> {high_price_products:,} sản phẩm có tiềm năng tối ưu giá</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

    # ===========================================================================================
    # TRANG 2: HIỆU QUẢ GIẢM GIÁ & DOANH THU
    # ===========================================================================================
    elif "Tương quan giảm giá - rating - doanh thu" in section:
        st.markdown("""
        <h2 style="color: #1565C0; text-align: center; margin-bottom: 2rem;">
            PHÂN TÍCH TƯƠNG QUAN GIẢM GIÁ - RATING - DOANH THU
        </h2>
        <p style="text-align: center; color: #546E7A; margin-bottom: 2rem;">
             <strong>TRANG QUAN TRỌNG NHẤT</strong> - Đánh giá tác động của chiến lược giảm giá lên doanh thu và rating
        </p>
        """, unsafe_allow_html=True)

        # --- PHẦN 1: TÁC ĐỘNG GIẢM GIÁ LÊN DOANH THU ---
        st.markdown("""
        <div style="margin-top: 3rem;">
            <h2 style="text-align: center; margin-bottom: 2rem; color: #42A5F5;">
                TÁC ĐỘNG GIẢM GIÁ LÊN DOANH THU
            </h2>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
            <div>
                <h4 style="text-align: center; color: #64B5F6; font-size: 20px;">
                    Biểu đồ phân tán thể hiện sự tương quan giữa giảm giá và doanh thu
                </h4>
            </div>
            """, unsafe_allow_html=True)
        fig_disc_rev = eda.plot_discount_vs_revenue_scatter(df)
        st.plotly_chart(fig_disc_rev, use_container_width=True)
        st.markdown(
                        """
                        <div style='text-align: center; font-style: italic; color: gray; font-size: medium;'>
                            Liệu việc giảm giá có thực sự thúc đẩy doanh thu?
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

        st.markdown("""
            <div>
                <h4 style="text-align: center; color: #64B5F6; font-size: 20px;">
                    Tác động của giảm giá lên số lượng bán phân theo danh mục
                </h4>
            </div>
            """, unsafe_allow_html=True)
        fig_disc_cat = eda.plot_discount_vs_sales_by_category(df)
        st.plotly_chart(fig_disc_cat, use_container_width=True)
        st.markdown(
                        """
                        <div style='text-align: center; font-style: italic; color: gray; font-size: medium;'>
                            Hiệu quả giảm giá có khác biệt ở từng thể loại sách? Danh mục nào hưởng lợi nhiều nhất từ giảm giá? 
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

        st.markdown("---")

        # --- PHẦN 2: ĐỘ CO GIÃN GIÁ ---
        st.markdown("""
        <div style="margin-top: 3rem;">
            <h2 style="text-align: center; margin-bottom: 2rem; color: #42A5F5;">
                HỆ SỐ ĐỘ CO GIÃN GIÁ THEO DANH MỤC
            </h2>
        </div>
        """, unsafe_allow_html=True)
        col1, col2 = st.columns(2)
        with col1:
            fig_elasticity = eda.plot_price_elasticity_by_category(df)
            st.plotly_chart(fig_elasticity, use_container_width=True)
        with col2:
            st.markdown("""
            <div style="background: #E3F2FD; padding: 1.5rem; border-radius: 10px; border-left: 4px solid #42A5F5; box-shadow: 0 4px 15px rgba(66, 165, 245, 0.1); width: 80%;">
                <h4 style="color: #1565C0 !important;"> Cách Đọc Độ Co Giãn Giá</h4>
                <ul>
                    <li><strong>Hệ số < -1 (Nhạy cảm):</strong> Giá tăng 1% → Bán giảm >1%. <span style="color: #00838F;">NÊN giảm giá!</span></li>
                    <li><strong>Hệ số > -1 (Ít nhạy cảm):</strong> Khách ít quan tâm giá. <span style="color: #1565C0;">Có thể tăng giá nhẹ</span></li>
                    <li><strong>Hệ số > 0:</strong> Bất thường (nhiễu dữ liệu)</li>
                </ul>
                <p><em>Danh mục nào nên giảm giá? → Xem những danh mục có hệ số < -1</em></p>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("---")

        # --- PHẦN 3: TOP DOANH THU VÀ TREEMAP ---
        st.markdown("""
        <div style="margin-top: 3rem;">
            <h2 style="text-align: center; margin-bottom: 2rem; color: #42A5F5;">
                PHÂN BỐ DOANH THU VÀ TOP SẢN PHẨM
            </h2>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
            <div>
                <h4 style="text-align: center; color: #64B5F6; font-size: 20px;">
                    Top 20 sản phẩm doanh thu cao nhất
                </h4>
            </div>
            """, unsafe_allow_html=True)
        fig_top20_rev = eda.plot_top20_revenue_books(df)
        st.plotly_chart(fig_top20_rev, use_container_width=True)
        st.markdown(
                        """
                        <div style='text-align: center; font-style: italic; color: gray; font-size: medium;'>
                           Xác định sản phẩm chiến lược, tối ưu giá – khuyến mãi và cách phân bổ nguồn lực đã giúp lọt top doanh thu
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

        st.markdown("""
        <div style="margin-top: 3rem;">
            <h2 style="text-align: center; margin-bottom: 2rem; color: #42A5F5;">
                PHÂN BỐ DOANH THU THEO DANH MỤC
            </h2>
        </div>
        """, unsafe_allow_html=True)
        fig_treemap = eda.plot_revenue_treemap(df)
        st.plotly_chart(fig_treemap, use_container_width=True)
        st.markdown(
                        """
                        <div style='text-align: center; font-style: italic; color: gray; font-size: medium;'>
                            Tỷ trọng doanh thu theo thể loại: diện tích = doanh thu. Danh mục nào chiếm ưu thế?
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
        
        st.markdown("---")

        # --- PHẦN 4: RATING VS DOANH SỐ ---
        st.markdown("""
        <div style="margin-top: 3rem;">
            <h2 style="text-align: center; margin-bottom: 2rem; color: #42A5F5;">
                MỐI QUAN HỆ RATING VỚI DOANH SỐ
            </h2>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
            <div>
                <h4 style="text-align: center; color: #64B5F6; font-size: 20px;">
                    So sánh tương quan rating và điểm uy tín với doanh số (trục y log)
                </h4>
            </div>
            """, unsafe_allow_html=True) 
        fig_score = eda.plot_score_vs_sales_comparison(df)
        st.plotly_chart(fig_score, use_container_width=True)
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #BBDEFB, #42A5F5); color: white; padding: 2rem; border-radius: 15px; margin-top: 2rem; box-shadow: 0 4px 15px rgba(33, 150, 243, 0.2);">
            <h3 style="color: white !important;">Điểm Uy Tín (Product Score)</h3>
            <ul>
                <li><strong>Vấn đề:</strong> Rating cao nhưng ít đánh giá có thể gây nhiễu và kém tin cậy</li>
                <li><strong>Giải pháp:</strong> Kết hợp rating và số lượng review để chuẩn hóa độ tin cậy</li>
                <li><strong>Công thức:</strong> 
                    Score = (v / (v + m)) × R + (m / (v + m)) × C
                </li>
                <li><strong>Ý nghĩa:</strong> Ít review → điểm gần trung bình thị trường; nhiều review → phản ánh đúng chất lượng</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

        col5, col6 = st.columns(2)
        with col5:
            st.markdown("""
            <div>
                <h4 style="text-align: center; color: #64B5F6; font-size: 20px;">
                    Phân bố Rating và quy mô Review theo danh mục sản phẩm
                </h4>
            </div>
            """, unsafe_allow_html=True) 
            fig_rating_heatmap = eda.plot_rating_vs_review_heatmap(df)
            st.plotly_chart(fig_rating_heatmap, use_container_width=True)
            st.markdown(
                        """
                        <div style='text-align: center; font-style: italic; color: gray; font-size: medium;'>
                        Danh mục nào vừa được đánh giá cao vừa được review nhiều?
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
        with col6:
            st.markdown("""
            <div>
                <h4 style="text-align: center; color: #64B5F6; font-size: 20px;">
                    Phân phối tỷ lệ khách hàng để lại đánh giá
                </h4>
            </div>
            """, unsafe_allow_html=True) 
            fig_rv_his = eda.plot_review_rate_histogram(df)
            st.plotly_chart(fig_rv_his, use_container_width=True)
            st.markdown(
                        """
                        <div style='text-align: center; font-style: italic; color: gray; font-size: medium;'>
                            Đánh giá mức độ tương tác của khách hàng
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
        
        st.markdown("""
            <div>
                <h4 style="text-align: center; color: #64B5F6; font-size: 20px;">
                    Phân phối rating sản phẩm
                </h4>
            </div>
            """, unsafe_allow_html=True) 
        fig_rating = eda.plot_rating_distribution(df)
        st.plotly_chart(fig_rating, use_container_width=True)
        st.markdown(
                        """
                        <div style='text-align: center; font-style: italic; color: gray; font-size: medium;'>
                            Phân bố rating lệch phải cho thấy đánh giá tích cực; lệch trái phản ánh trải nghiệm kém.
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

        st.markdown("---")

        # --- PHẦN 5: PHÂN TÍCH REVIEWS (IMPACT) ---
        st.markdown("""
        <div style="margin-top: 3rem;">
            <h2 style="text-align: center; margin-bottom: 2rem; color: #42A5F5;">
                PHÂN TÍCH REVIEWS VÀ CÁC YẾU TỐ ẢNH HƯỞNG
            </h2>
        </div>
        """, unsafe_allow_html=True)
        
        # Load reviews data
        try:
            df_reviews = pd.read_csv('data/processed/clean_reviews_data.csv')
            st.success(f"Đã tải {len(df_reviews):,} reviews từ {df_reviews['product_id'].nunique():,} sản phẩm")
            avg_rating = df_reviews['rating'].mean()
            rating_5_pct = (df_reviews['rating'] == 5).mean() * 100
            rating_1_pct = (df_reviews['rating'] == 1).mean() * 100
            positive_pct = (df_reviews['rating'] >= 4).mean() * 100

            # KPI Cards
            st.markdown("""
            <style>
            .kpi-card {
                background: linear-gradient(135deg, #BBDEFB, #E3F2FD);
                padding: 1.5rem;
                border-radius: 16px;
                text-align: center;
                box-shadow: 0 6px 18px rgba(33,150,243,0.15);
            }
            .kpi-title {
                font-size: 1.2rem;
                color: #1565C0;
                font-weight: 600;
                margin-bottom: 0.3rem;
            }
            .kpi-value {
                font-size: 2.2rem;
                font-weight: 800;
                color: ;
            }
            </style>
            """, unsafe_allow_html=True)

            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.markdown(f"""
                <div class="kpi-card">
                    <div class="kpi-title">Rating TB</div>
                    <div class="kpi-value">{avg_rating:.2f}</div>
                </div>
                """, unsafe_allow_html=True)

            with col2:
                st.markdown(f"""
                <div class="kpi-card">
                    <div class="kpi-title">5 Sao</div>
                    <div class="kpi-value">{rating_5_pct:.1f}%</div>
                </div>
                """, unsafe_allow_html=True)

            with col3:
                st.markdown(f"""
                <div class="kpi-card">
                    <div class="kpi-title">1 Sao</div>
                    <div class="kpi-value">{rating_1_pct:.1f}%</div>
                </div>
                """, unsafe_allow_html=True)

            with col4:
                st.markdown(f"""
                <div class="kpi-card">
                    <div class="kpi-title">Tích cực (4–5 Sao)</div>
                    <div class="kpi-value">{positive_pct:.1f}%</div>
                </div>
                """, unsafe_allow_html=True)

            col7, col8 = st.columns(2)
            with col7:
                st.markdown("""
                <div>
                    <h4 style="text-align: center; color: #64B5F6; font-size: 20px;">
                            Phân bố sentiment trong reviews
                    </h4>
                </div>
                """, unsafe_allow_html=True) 
                fig_sentiment = eda.plot_reviews_sentiment_donut(df_reviews)
                st.plotly_chart(fig_sentiment, use_container_width=True)
                st.markdown(
                        """
                        <div style='text-align: center; font-style: italic; color: gray; font-size: medium;'>
                            Trong tổng số reviews, tỷ lệ đánh giá tích cực, trung lập và tiêu cực của khách hàng phân bổ như thế nào?
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
            with col8:
                st.markdown("""
                <div>
                    <h4 style="text-align: center; color: #64B5F6; font-size: 20px;">
                            Tác động của giảm giá lên rating
                    </h4>
                </div>
                """, unsafe_allow_html=True) 
                fig_discount_impact = eda.plot_discount_impact_on_rating(df_reviews, df)
                st.plotly_chart(fig_discount_impact, use_container_width=True)
                st.markdown(
                        """
                        <div style='text-align: center; font-style: italic; color: gray; font-size: medium;'>
                            Giảm giá có làm thay đổi đáng kể điểm đánh giá trung bình của sản phẩm không?
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

            col9, col10 = st.columns(2)
            with col9:
                st.markdown("""
                <div>
                    <h4 style="text-align: center; color: #64B5F6; font-size: 20px;">
                            Tuơng quan giữa số lượng review và doanh số
                    </h4>
                </div>
                """, unsafe_allow_html=True)
                fig_vs_sales = eda.plot_reviews_vs_sales(df_reviews, df)
                st.plotly_chart(fig_vs_sales, use_container_width=True)
                st.markdown(
                        """
                        <div style='text-align: center; font-style: italic; color: gray; font-size: medium;'>
                                Nhiều review = nhiều doanh số?
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
            with col10:
                st.markdown("""
                <div>
                    <h4 style="text-align: center; color: #64B5F6; font-size: 20px;">
                            Phân bố rating trong reviews
                    </h4>
                </div>
                """, unsafe_allow_html=True)
                fig_pie = eda.plot_reviews_rating_pie(df_reviews)
                st.plotly_chart(fig_pie, use_container_width=True)
                st.markdown(
                        """
                        <div style='text-align: center; font-style: italic; color: gray; font-size: medium;'>
                            Phân bố tỷ lệ các mức đánh giá trong reviews
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

        except FileNotFoundError:
            st.warning("Không tìm thấy file reviews. Bỏ qua phần phân tích reviews.")

        # INSIGHTS BOX - CYAN/BLUE THEME
        st.markdown(f"""
       <div style="background: linear-gradient(135deg, #BBDEFB, #42A5F5); color: white; padding: 2rem; border-radius: 15px; margin-top: 2rem; box-shadow: 0 4px 15px rgba(33, 150, 243, 0.2);">
                <h3 style="color: white !important;"> Kết luận về hiệu quả giảm giá</h3>
            <ul>
                <li><strong>Scatter Plot:</strong> Kiểm tra độ dốc - nếu dốc lên = giảm giá hiệu quả</li>
                <li><strong>Độ co giãn:</strong> Danh mục có hệ số < -1 nên được ưu tiên giảm giá</li>
                <li><strong>Rating:</strong> Theo dõi xem giảm giá có ảnh hưởng tiêu cực đến rating không</li>
                <li><strong>Reviews:</strong> Số reviews tương quan với doanh số - khuyến khích khách review</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

    # ===========================================================================================
    # TRANG 3: PHÂN TÍCH DANH MỤC & SELLER
    # ===========================================================================================
    elif "Phân tích danh mục và seller" in section:
        st.markdown("""
        <h2 style="text-align: center; margin-bottom: 2rem; color: #42A5F5; font-size: 50px;">
            PHÂN TÍCH DANH MỤC VÀ SELLER
        </h2>
        <p style="text-align: center; color: #546E7A; margin-bottom: 2rem; font-size: 30px;">
            Benchmark đối thủ cạnh tranh, phân tích seller và đánh giá chất lượng dịch vụ
        </p>
        """, unsafe_allow_html=True)

        # --- PHẦN 1: PHÂN TÍCH DANH MỤC ---
        st.markdown("""
        <div style="margin-top: 3rem;">
            <h2 style="text-align: center; margin-bottom: 2rem; color: #42A5F5;">
                PERFORMANCE THEO DANH MỤC
            </h2>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        with col1:
            fig_top_cat = eda.plot_category_sales_revenue_dual_axis(df)
            st.plotly_chart(fig_top_cat, use_container_width=True)
            st.markdown(
                        """
                        <div style='text-align: center; font-style: italic; color: gray; font-size: medium;'>
                            Danh mục nào đóng góp nhiều doanh số và doanh thu nhất?
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
        with col2:
            fig_rate_cat = eda.plot_rating_review_bubble_by_category(df)
            st.plotly_chart(fig_rate_cat, use_container_width=True)
            st.markdown(
                        """
                        <div style='text-align: center; font-style: italic; color: gray; font-size: medium;'>
                            Danh mục nào có chất lượng sản phẩm tốt nhất (rating + review)?
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

        col3, col4 = st.columns(2)
        with col3:
            fig_disc_cat = eda.plot_discount_by_category(df)
            st.plotly_chart(fig_disc_cat, use_container_width=True)
            st.markdown(
                        """
                        <div style='text-align: center; font-style: italic; color: gray; font-size: medium;'>
                            Chiến lược giảm giá theo danh mục như thế nào?
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
        with col4:
            fig_cat_heatmap = eda.plot_category_heatmap(df)
            st.plotly_chart(fig_cat_heatmap, use_container_width=True)
            st.markdown(
                        """
                        <div style='text-align: center; font-style: italic; color: gray; font-size: medium;'>
                            Danh mục nào hoạt động tốt nhất trên các chỉ số chính?
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

        st.markdown("---")

        # --- PHẦN 2: PHÂN TÍCH SELLER ---
        st.markdown("""
        <div style="margin-top: 3rem;">
            <h2 style="text-align: center; margin-bottom: 2rem; color: #42A5F5;">
                PHÂN TÍCH SELLER
            </h2>
        </div>
        """, unsafe_allow_html=True)
        try:
            df_s = pd.read_csv('data/processed/clean_sellers_data.csv')
            st.success(f"Đã tải {len(df_s):,} sellers")
            
            col5, col6 = st.columns(2)
            with col5:
                fig_top_sellers = eda.plot_top_sellers(df_s)
                st.plotly_chart(fig_top_sellers, use_container_width=True)
                st.markdown(
                        """
                        <div style='text-align: center; font-style: italic; color: gray; font-size: medium;'>
                            Xác định các seller hàng đầu về số lượng đầu sách
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                st.caption(" Ý nghĩa: Đối thủ cạnh tranh mạnh nhất")
            with col6:
                fig_seller_level = eda.plot_seller_price_level(df_s)
                st.plotly_chart(fig_seller_level, use_container_width=True)
                st.markdown(
                        """
                        <div style='text-align: center; font-style: italic; color: gray; font-size: medium;'>
                            Định vị các seller theo chiến lược giá và quy mô sản phẩm
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

            st.markdown("---")

            # Topic Modeling
            st.markdown("""
                <div>
                    <h4 style="text-align: center; color: #64B5F6; font-size: 20px;">
                            Phân tích chuyên môn hóa seller qua topic modeling
                    </h4>
                </div>
                """, unsafe_allow_html=True)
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
                        st.image(img, caption=topic_label, use_column_width=True)

            col7, col8 = st.columns(2)
            with col7:
                fig_heatmap = eda.plot_topic_distribution_by_shop(df_topics, top_n_shops=10)
                st.plotly_chart(fig_heatmap, use_container_width=True)
                st.markdown(
                        """
                        <div style='text-align: center; font-style: italic; color: gray; font-size: medium;'>
                            Số lượng sản phẩm theo topic của từng seller
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
            with col8:
                fig_stacked = eda.plot_topic_stacked_by_shop(df_topics, top_n_shops=10)
                st.plotly_chart(fig_stacked, use_container_width=True)
                st.markdown(
                        """
                        <div style='text-align: center; font-style: italic; color: gray; font-size: medium;'>
                            Phân bố chuyên môn hóa của từng seller qua các topic
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

        except FileNotFoundError:
            st.warning("Không tìm thấy file sellers. Bỏ qua phần phân tích seller.")

        st.markdown("---")

        # --- PHẦN 3: REVIEWS CHI TIẾT ---
        st.markdown("""
        <div style="margin-top: 3rem;">
            <h2 style="text-align: center; margin-bottom: 2rem; color: #42A5F5;">
                PHÂN TÍCH REVIEWS CHI TIẾT THEO DANH MỤC VÀ SELLER
            </h2>
        </div>
        """, unsafe_allow_html=True)

        try:
            df_reviews = pd.read_csv('data/processed/clean_reviews_data.csv')
            
            fig_cat = eda.plot_reviews_by_category(df_reviews, df)
            st.plotly_chart(fig_cat, use_container_width=True)
            st.markdown(
                        """
                        <div style='text-align: center; font-style: italic; color: gray; font-size: medium;'>
                            Phân bố rating theo danh mục sản phẩm. Danh mục nào được đánh giá tốt nhất?
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
            
            fig_length = eda.plot_review_length_analysis(df_reviews)
            st.plotly_chart(fig_length, use_container_width=True)
            st.markdown(
                        """
                        <div style='text-align: center; font-style: italic; color: gray; font-size: medium;'>
                            Mối quan hệ giữa độ dài review và rating. Reviews dài thường phản ánh trải nghiệm tiêu cực hơn.
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

            st.markdown("""
            <div>
                <h4 style="text-align: center; color:"#1E88E5"; font-size: 20px;">
                        Word Cloud từ reviews
                </h4>
            </div>
            """, unsafe_allow_html=True)
            try:
                wc_img = eda.generate_reviews_wordcloud(df_reviews)
                if wc_img:
                    st.image(wc_img, use_column_width=True)
            except Exception:
                st.info("Không thể tạo Word Cloud")
            st.markdown("""
            <div>
                <h4 style="text-align: center; color:"#1E88E5"; font-size: 20px;">
                    Top reviews hữu ích nhất
                </h4>
            </div>
            """, unsafe_allow_html=True)
            fig_helpful = eda.get_top_helpful_reviews_html(df_reviews)
            components.html(fig_helpful, height=400, scrolling=True)

            fig_compare = eda.plot_rating_comparison(df_reviews, df)
            st.plotly_chart(fig_compare, use_container_width=True)
            st.markdown(
                        """
                        <div style='text-align: center; font-style: italic; color: gray; font-size: medium;'>
                            So sánh rating hiển thị trên trang sản phẩm với rating trung bình từ reviews chi tiết để kiểm tra tính nhất quán.
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

            fig_timeline = eda.plot_reviews_timeline(df_reviews)
            if fig_timeline:
                st.plotly_chart(fig_timeline, use_container_width=True)
                st.caption(" Ý nghĩa: Xu hướng review theo thời gian")

        except FileNotFoundError:
            st.warning("Không tìm thấy file reviews.")

        # INSIGHTS BOX - BLUE THEME
        st.markdown("""
        <div style="background: linear-gradient(135deg, #BBDEFB, #42A5F5); color: white; padding: 2rem; border-radius: 15px; margin-top: 2rem; box-shadow: 0 4px 15px rgba(33, 150, 243, 0.2);">
             <h3 style="color: white !important;"> Insights Cạnh Tranh</h3>
            <ul>
                <li><strong>Benchmark seller:</strong> Học hỏi từ top sellers về chiến lược giá và sản phẩm</li>
                <li><strong>Chuyên môn hóa:</strong> Mỗi seller có topic riêng - tìm khoảng trống thị trường</li>
                <li><strong>Quality insights:</strong> Reviews chi tiết cho biết điểm mạnh/yếu cần cải thiện</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

# Close the analysis card
st.markdown('</div>', unsafe_allow_html=True)
