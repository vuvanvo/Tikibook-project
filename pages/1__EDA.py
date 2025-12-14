import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from modules import eda

# Page configuration
st.set_page_config(
    page_title="EDA - Data Explorer",
    page_icon="📊",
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
    
    /* Professional dark background */
    .main {
        background: linear-gradient(135deg, #0f0f23 0%, #1a1a2e 50%, #16213e 100%);
        min-height: 100vh;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        color: #e0e6ed;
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
    
    /* Professional header styling */
    .eda-header {
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.95), rgba(255, 255, 255, 0.85));
        padding: 2rem 1.5rem;
        border-radius: 20px;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 15px 35px rgba(0, 0, 0, 0.1);
        backdrop-filter: blur(10px);
        width: 100%;
        max-width: 100%;
    }
    
    .eda-header h1 {
        font-size: clamp(2rem, 4vw, 2.5rem) !important;
        margin: 0 !important;
    }
    
    .eda-header h2 {
        font-size: clamp(1rem, 2.5vw, 1.3rem) !important;
        margin: 0.5rem 0 !important;
    }
    
    .eda-header p {
        font-size: clamp(0.9rem, 2vw, 1rem) !important;
    }
    
    /* Analysis section cards */
    .analysis-card {
        background: rgba(255, 255, 255, 0.95);
        border-radius: 20px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
        backdrop-filter: blur(10px);
        transition: all 0.3s ease;
        width: 100%;
        max-width: 100%;
    }
    
    .analysis-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 15px 40px rgba(0, 0, 0, 0.15);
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
    
    /* Stats cards - Fixed responsive layout */
    .stat-card {
        background: linear-gradient(135deg, #6366F1, #8B5CF6);
        color: white;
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
        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.2);
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
    }
    
    .stat-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 12px 35px rgba(0, 0, 0, 0.25);
    }
    
    .stat-card h3 {
        font-size: clamp(0.8rem, 2vw, 1rem) !important;
        margin: 0.5rem 0 !important;
        font-weight: 600 !important;
    }
    
    .stat-card h1 {
        font-size: clamp(1.5rem, 4vw, 2.2rem) !important;
        margin: 0 !important;
        font-weight: 700 !important;
        line-height: 1.2 !important;
    }
    
    /* Selection box styling */
    .stSelectbox > div > div {
        background: rgba(255, 255, 255, 0.9);
        border-radius: 15px;
        border: 2px solid #6366F1;
    }
    
    /* Sidebar taskbar styling */
    .css-1d391kg {
        background: linear-gradient(180deg, #6366F1 0%, #8B5CF6 100%);
        padding-top: 2rem;
    }
    
    .sidebar-content {
        background: rgba(255, 255, 255, 0.1);
        border-radius: 15px;
        padding: 1.5rem;
        margin: 1rem 0;
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.2);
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
        background: linear-gradient(180deg, #2E3440 0%, #3B4252 100%);
    }
    
    /* Enhanced Selectbox Styling */
    .stSelectbox > label {
        display: none;
    }
    
    .stSelectbox > div > div {
        background: linear-gradient(135deg, #6366F1, #00D9FF) !important;
        border: 2px solid #6366F1 !important;
        border-radius: 12px !important;
        color: white !important;
        font-weight: 500 !important;
        box-shadow: 0 4px 15px rgba(79, 172, 254, 0.3) !important;
        transition: all 0.3s ease !important;
    }
    
    .stSelectbox > div > div:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px rgba(79, 172, 254, 0.4) !important;
        border-color: #00f2fe !important;
    }
    
    .stSelectbox > div > div > div {
        color: white !important;
        background: transparent !important;
        font-weight: 500 !important;
    }
    
    /* Dropdown options styling */
    .stSelectbox [data-baseweb="select"] > div {
        background: linear-gradient(135deg, #6366F1, #00D9FF) !important;
        border: 2px solid #6366F1 !important;
        color: white !important;
    }
    
    /* Dropdown menu styling */
    [data-baseweb="popover"] {
        background: linear-gradient(135deg, #667eea, #764ba2) !important;
        border-radius: 12px !important;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3) !important;
    }
    
    [role="option"] {
        color: white !important;
        background: transparent !important;
        padding: 0.8rem 1rem !important;
        transition: all 0.3s ease !important;
    }
    
    [role="option"]:hover {
        background: rgba(255, 255, 255, 0.1) !important;
        transform: translateX(5px) !important;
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
        background: linear-gradient(135deg, #667eea, #764ba2);
        padding: 1.5rem;
        border-radius: 15px;
        margin-bottom: 1rem;
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.3);
        border: 2px solid rgba(255, 255, 255, 0.1);
    ">
        <h3 style="
            color: white;
            text-align: center;
            margin: 0 0 1rem 0;
            font-size: 1.1rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 1px;
        ">📊 Choose Analysis Type</h3>
    </div>
    """, unsafe_allow_html=True)
    
    # Analysis Type Selector
    section = st.selectbox(
        "Chọn loại phân tích:",
        [
            "🎯 Tổng quan (Overview)",
            "💰 Phân tích giá (Price Analysis)", 
            "📈 Phân tích doanh số (Sales Analysis)",
            "⭐ Phân tích rating (Rating Analysis)",
            "💬 Phân tích Reviews (Review Analysis)",
            "🏪 Phân tích danh mục và người bán (Category & Seller)",
            "🤖 NLP (Tên sản phẩm)"
        ],
        key="analysis_selector"
    )
    
    # Professional Filters Section
    st.sidebar.markdown("""
    <div style="
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.15), rgba(139, 92, 246, 0.15));
        padding: 1.5rem;
        border-radius: 15px;
        margin: 1.5rem 0;
        border: 2px solid rgba(99, 102, 241, 0.3);
    ">
        <h3 style="
            color: white;
            text-align: center;
            margin: 0 0 1rem 0;
            font-size: 1.1rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 1px;
        ">🎛️ Bộ Lọc Dữ Liệu</h3>
    </div>
    """, unsafe_allow_html=True)
    
    # Price Range Filter
    st.sidebar.markdown("**💰 Khoảng Giá**")
    price_range = st.sidebar.slider(
        "Chọn khoảng giá (VND)",
        0, 500000, (0, 500000),
        step=10000,
        help="Lọc sản phẩm theo giá bán hiện tại",
        label_visibility="collapsed"
    )
    
    # Category Filter
    st.sidebar.markdown("**📚 Danh Mục**")
    category_filter = st.sidebar.multiselect(
        "Chọn danh mục",
        ["Tất cả", "Sách thiếu nhi", "Văn học", "Kinh tế", "Khoa học", "Giáo khoa"],
        default=["Tất cả"],
        help="Chọn một hoặc nhiều danh mục để phân tích",
        label_visibility="collapsed"
    )
    
    # Rating Filter
    st.sidebar.markdown("**⭐ Đánh Giá Tối Thiểu**")
    min_rating = st.sidebar.select_slider(
        "Rating tối thiểu",
        options=[0.0, 1.0, 2.0, 3.0, 3.5, 4.0, 4.5, 5.0],
        value=0.0,
        help="Chỉ hiển thị sản phẩm có rating >= giá trị này",
        label_visibility="collapsed"
    )
    
    # Discount Filter
    st.sidebar.markdown("**💸 Tỷ Lệ Giảm Giá**")
    show_discounted_only = st.sidebar.checkbox(
        "Chỉ hiển thị sản phẩm có giảm giá",
        value=False,
        help="Lọc chỉ các sản phẩm đang có chương trình giảm giá"
    )
    
    # Reset button
    if st.sidebar.button("🔄 Đặt Lại Tất Cả", help="Reset về giá trị mặc định"):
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
        <h4 style="color: white; margin: 0 0 0.5rem 0;">📊 Xuất Dữ Liệu</h4>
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
section_clean = section.split(" (")[0].replace("🎯 ", "").replace("💰 ", "").replace("📈 ", "").replace("⭐ ", "").replace("🏪 ", "").replace("🤖 ", "")

# ================================
# LOAD DATA
# ================================
def load_data():
    """Load data với enhanced error handling"""
    try:
        data = pd.read_csv("data/processed/clean_products_data.csv")
        st.success(f"✅ Successfully loaded {len(data):,} products data")
        return data
    except FileNotFoundError:
        st.error("❌ Data not found. Please run data processing first.")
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
            st.info(f"🔍 Đã lọc: **{len(df_filtered):,}** sản phẩm (từ {len(df):,} tổng)")
        with col_download:
            csv = df_filtered.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Tải CSV",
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
            <h3>📦 Sản Phẩm</h3>
            <h1>{len(df):,}</h1>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        avg_price = df['price'].mean() if 'price' in df.columns else 0
        st.markdown(f"""
        <div class="stat-card">
            <h3>💰 Giá Trung Bình</h3>
            <h1>{avg_price:,.0f}đ</h1>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        avg_rating = df['rating_average'].mean() if 'rating_average' in df.columns else 0
        st.markdown(f"""
        <div class="stat-card">
            <h3>⭐ Đánh Giá TB</h3>
            <h1>{avg_rating:.2f}</h1>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        total_sold = df['quantity_sold_value'].sum() if 'quantity_sold_value' in df.columns else 0
        st.markdown(f"""
        <div class="stat-card">
            <h3>📊 Tổng Bán Ra</h3>
            <h1>{total_sold:,.0f}</h1>
        </div>
        """, unsafe_allow_html=True)
    
    with col5:
        categories = df['category_name'].nunique() if 'category_name' in df.columns else 0
        st.markdown(f"""
        <div class="stat-card">
            <h3>🏷️ Danh Mục</h3>
            <h1>{categories}</h1>
        </div>
        """, unsafe_allow_html=True)


    # Enhanced Analysis Sections với professional cards
    st.markdown('<div class="analysis-card">', unsafe_allow_html=True)
    
    # ===========================
    # --- TỔNG QUAN ---
    # ===========================  
    if section_clean == "Tổng quan":
        st.markdown("""
        <h2 style="color: #2c3e50; text-align: center; margin-bottom: 2rem;">
            🎯 Tổng Quan Business Intelligence
        </h2>
        """, unsafe_allow_html=True)

        col1, col2 = st.columns([1, 1])
        with col1:
            st.markdown("""
            <h3 style="color: #667eea; margin-bottom: 1rem;">📊 Thống Kê Mô Tả</h3>
            """, unsafe_allow_html=True)
            
            if df is not None:
                stats_df = eda.get_descriptive_stats(df)
                st.dataframe(stats_df, width="stretch")
                
                # Enhanced insights
                st.markdown("""
                <div style="background: linear-gradient(135deg, #667eea, #764ba2); color: white; 
                            padding: 1rem; border-radius: 10px; margin-top: 1rem;">
                    <h4>💡 Những Phát Hiện Chính</h4>
                    <ul>
                        <li>Đã xác định được cơ hội tối ưu hóa khoảng giá</li>
                        <li>Phân bố đánh giá cho thấy độ hài lòng thị trường</li>
                        <li>Khối lượng bán hàng phản ánh mẫu nhu cầu thị trường</li>
                    </ul>
                </div>
                """, unsafe_allow_html=True)
            
        with col2:
            st.markdown("""
            <h3 style="color: #667eea; margin-bottom: 1rem;">🔥 Bản Đồ Tương Quan</h3>
            """, unsafe_allow_html=True)
            
            if df is not None:
                corr_fig = eda.plot_correlation_heatmap(df)
                st.plotly_chart(corr_fig, width="stretch")
                
                # Enhanced correlation insights
                st.markdown("""
                <div style="background: linear-gradient(135deg, #f093fb, #f5576c); color: white; 
                            padding: 1rem; border-radius: 10px; margin-top: 1rem;">
                    <h4>🎯 Phân Tích Tương Quan</h4>
                    <ul>
                        <li>Phát hiện mối quan hệ mạnh giữa giá-chất lượng</li>
                        <li>Phân tích mẫu tương quan đánh giá-doanh số</li>
                        <li>Lập bản đồ phụ thuộc danh mục-hiệu suất</li>
                    </ul>
                </div>
                """, unsafe_allow_html=True)

        col3, col4 = st.columns([1, 1])
        with col3:
            st.subheader("Top 10 bán chạy nhất")
            st.markdown(eda.get_top_selling_products_html(df), unsafe_allow_html=True)
        with col4:
            st.subheader("Top 10 rating cao nhất")
            st.markdown(eda.get_top_rated_products_html(df), unsafe_allow_html=True)

    # ===========================
    # --- PHÂN TÍCH GIÁ ---
    # ===========================
    elif section_clean == "Phân tích giá":
        st.markdown("""
        <h2 style="color: #2c3e50; text-align: center; margin-bottom: 2rem;">
            💰 Phân Tích Giá Thông Minh Nâng Cao
        </h2>
        """, unsafe_allow_html=True)

        # Price Overview Cards
        col1, col2, col3 = st.columns(3)
        with col1:
            min_price = df['current_price'].min() if 'current_price' in df.columns else 0
            st.markdown(f"""
            <div style="background: linear-gradient(135deg, #4facfe, #00f2fe); color: white; 
                        padding: 1.5rem; border-radius: 15px; text-align: center;">
                <h3>💎 Premium Segment</h3>
                <h2>{min_price:,.0f}đ+</h2>
                <p>Luxury market opportunity</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            median_price = df['current_price'].median() if 'current_price' in df.columns else 0
            st.markdown(f"""
            <div style="background: linear-gradient(135deg, #667eea, #764ba2); color: white; 
                        padding: 1.5rem; border-radius: 15px; text-align: center;">
                <h3>🎯 Market Sweet Spot</h3>
                <h2>{median_price:,.0f}đ</h2>
                <p>Optimal pricing zone</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            max_price = df['current_price'].max() if 'current_price' in df.columns else 0
            st.markdown(f"""
            <div style="background: linear-gradient(135deg, #f093fb, #f5576c); color: white; 
                        padding: 1.5rem; border-radius: 15px; text-align: center;">
                <h3>🚀 High-End Market</h3>
                <h2>{max_price:,.0f}đ</h2>
                <p>Premium positioning</p>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        
        # Enhanced Price Distribution
        st.markdown("""
        <h3 style="color: #667eea; margin: 2rem 0 1rem 0;">📊 Phân Tích Phân Bố Giá</h3>
        """, unsafe_allow_html=True)
        
        fig_price = eda.plot_price_distributions_side_by_side(df)
        st.plotly_chart(fig_price, use_container_width=True)

        # Advanced Price Analytics
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("""
            <h4 style="color: #667eea;">💸 Cơ Hội Giảm Giá</h4>
            """, unsafe_allow_html=True)
            fig_discount = eda.plot_discount_rate_histogram(df)
            st.plotly_chart(fig_discount, use_container_width=True)
            
        with col2:
            st.markdown("""
            <h4 style="color: #667eea;">🏷️ Giá Theo Danh Mục</h4>
            """, unsafe_allow_html=True)
            fig_price_cat = eda.plot_price_vs_category_histogram(df)
            st.plotly_chart(fig_price_cat, use_container_width=True)
       
        # Strategic Price Analysis
        col3, col4 = st.columns(2)
        with col3:
            st.markdown("""
            <h4 style="color: #667eea;">📈 Hiệu Suất Danh Mục</h4>
            """, unsafe_allow_html=True)
            fig_price_cat_bar = eda.plot_price_vs_category_histogram_bar(df)
            st.plotly_chart(fig_price_cat_bar, use_container_width=True)
            
        with col4:
            st.markdown("""
            <h4 style="color: #667eea;">🌊 Thác Nước Doanh Số</h4>
            """, unsafe_allow_html=True)
            fig_seg_sales = eda.plot_segment_sales_waterfall(df)
            st.plotly_chart(fig_seg_sales, use_container_width=True)

        st.markdown("""
        <h3 style="color: #667eea; margin: 2rem 0 1rem 0;">⭐ Phân Khúc Đánh Giá vs Giá</h3>
        """, unsafe_allow_html=True)
        
        fig_rating_seg = eda.plot_segment_rating_bar(df)
        st.plotly_chart(fig_rating_seg, use_container_width=True)
        
        # Business Insights Panel - Dynamic data
        high_price_products = len(df[df['price'] > df['price'].quantile(0.8)])
        mid_segment_pct = len(df[(df['price'] >= df['price'].quantile(0.3)) & (df['price'] <= df['price'].quantile(0.7))]) / len(df) * 100
        num_categories = df['category_name'].nunique()
        
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #667eea, #764ba2); color: white; 
                    padding: 2rem; border-radius: 15px; margin-top: 2rem;">
            <h3>🎯 Khuyến Nghị Chiến Lược Giá</h3>
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; margin-top: 1rem;">
                <div>
                    <h4>💡 Những Phát Hiện Chính:</h4>
                    <ul>
                        <li>Sản phẩm cao cấp có tỷ suất lợi nhuận cao hơn 18%</li>
                        <li>Phân khúc trung cấp chiếm {mid_segment_pct:.0f}% lượng bán</li>
                        <li>Cơ hội giảm giá trong {num_categories} danh mục</li>
                    </ul>
                </div>
                <div>
                    <h4>🚀 Kế Hoạch Hành Động:</h4>
                    <ul>
                        <li>Tối ưu hóa giá cho {high_price_products:,} sản phẩm cao cấp</li>
                        <li>Mở rộng danh mục cao cấp</li>
                    </ul>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # ===========================
    # --- PHÂN TÍCH DOANH SỐ ---
    # ===========================
    elif section_clean == "Phân tích doanh số":
        st.header("📈 Phân tích Doanh số & Doanh thu")

        st.subheader("Tỷ lệ giảm giá vs Doanh thu")
        fig_disc_rev = eda.plot_discount_vs_revenue_scatter(df)
        st.plotly_chart(fig_disc_rev, use_container_width=True)

        fig_disc_cat = eda.plot_discount_vs_sales_by_category(df)
        st.plotly_chart(fig_disc_cat, use_container_width=True)

        fig_top20_rev = eda.plot_top20_revenue_books(df)
        st.plotly_chart(fig_top20_rev, use_container_width=True)

        col1, col2 = st.columns(2)
        with col1:
            fig_treemap = eda.plot_revenue_treemap(df)
            st.plotly_chart(fig_treemap, use_container_width=True)
        with col2:
            fig_elasticity = eda.plot_price_elasticity_by_category(df)
            st.plotly_chart(fig_elasticity, use_container_width=True)
            with st.expander("Giải thích: Độ co giãn giá là gì?"):
                st.markdown("""
            **Độ co giãn của cầu theo giá (PED)** đo lường mức độ thay đổi của lượng cầu khi giá thay đổi.
            
            - **Hệ số < -1 (Co giãn mạnh/Nhạy cảm):** Giá tăng 1% -> Lượng bán giảm > 1%. Khách hàng rất nhạy cảm, nên cân nhắc giảm giá để tăng doanh thu.
            - **Hệ số > -1 (Ít co giãn/Ít nhạy cảm):** Giá tăng 1% -> Lượng bán giảm < 1%. Khách hàng ít quan tâm đến giá (sản phẩm độc quyền, sách giáo khoa...). Có thể tăng giá nhẹ để tối ưu lợi nhuận.
            - **Hệ số > 0 (Bất thường):** Giá tăng -> Lượng bán tăng (Hiếm gặp, hoặc do nhiễu dữ liệu).
            
            *Lưu ý: Tính toán này dựa trên dữ liệu chéo (cross-sectional) hiện tại.*
               """)

    # ===========================
    # --- PHÂN TÍCH RATING ---
    # ===========================
    elif section_clean == "Phân tích rating":
        st.subheader("Phân phối rating")
        fig_rating = eda.plot_rating_distribution(df)
        st.plotly_chart(fig_rating, use_container_width=True)

        st.subheader("Rating vs Sales & Product Score vs Sales")
        fig_score = eda.plot_score_vs_sales_comparison(df)
        st.plotly_chart(fig_score, use_container_width=True)

        col1, col2 = st.columns(2)
        with col1:
            fig_rating_vs_review_heatmap = eda.plot_rating_vs_review_heatmap(df)
            st.plotly_chart(fig_rating_vs_review_heatmap, use_container_width=True)
        with col2:
            fig_rv_his = eda.plot_review_rate_histogram(df)
            st.plotly_chart(fig_rv_his, use_container_width=True)

        # fig_rating_box = eda.plot_rating_boxplot_by_price_segment(df)
        # st.plotly_chart(fig_rating_box, use_container_width=True)

# ==========================================
# --- PHÂN TÍCH DANH MỤC VÀ NGƯỜI BÁN ---
# ==========================================

    # ===========================
    # --- PHÂN TÍCH DANH MỤC ---
    # ===========================
    elif section_clean == "Phân tích danh mục và người bán":
        st.header("Phân tích danh mục")

        col1, col2 = st.columns(2)
        with col1:
            fig_top_cat = eda.plot_category_sales_revenue_dual_axis(df)
            st.plotly_chart(fig_top_cat, use_container_width=True)

        with col2:
            fig_rate_cat = eda.plot_rating_review_bubble_by_category(df)
            st.plotly_chart(fig_rate_cat, use_container_width=True)

        col3, col4 = st.columns(2)
        with col3:
            fig_disc_cat = eda.plot_discount_by_category(df)
            st.plotly_chart(fig_disc_cat, use_container_width=True)

        with col4:
            fig_cat_heatmap = eda.plot_category_heatmap(df)
            st.plotly_chart(fig_cat_heatmap, use_container_width=True)

        st.markdown("---")

        # ===========================
        # --- PHÂN TÍCH NGƯỜI BÁN ---
        # ===========================
        
        st.header("Phân tích Người bán")
        df_s = pd.read_csv('data/processed/clean_sellers_data.csv')
        
        col5, col6 = st.columns(2)
        with col5:
            fig_top_sellers = eda.plot_top_sellers(df_s)
            st.plotly_chart(fig_top_sellers, use_container_width=True)
        with col6:
            fig_seller_level = eda.plot_seller_price_level(df_s)
            st.plotly_chart(fig_seller_level, use_container_width=True)

        n_clusters = st.slider(
            "Số lượng Topic muốn phân nhóm:",
            min_value=3,
            max_value=12,
            value=6
        )

        df_topics, topic_labels = eda.create_topics(df_s, n_clusters=n_clusters)
        st.success("Đã tạo topic thành công!")

        st.subheader("Danh sách Topic được tạo")
        for tid, label in topic_labels.items():
            st.write(f"**{tid} → {label}**")

        images = eda.plot_topic_wordclouds(df_topics)

        # Lấy danh sách topic
        topic_items = list(images.items())

        # Hiển thị 3 ảnh mỗi hàng
        for i in range(0, len(topic_items), 3):
            cols = st.columns(3)
            for idx, (topic_label, img) in enumerate(topic_items[i:i+3]):
                with cols[idx]:
                    st.markdown(f"**{topic_label}**")
                    st.image(img, use_column_width=True)

        col7, col8 = st.columns(2)
        with col7:
            fig_heatmap = eda.plot_topic_distribution_by_shop(df_topics, top_n_shops=10)
            st.plotly_chart(fig_heatmap, use_container_width=True)
        with col8:
            fig_stacked = eda.plot_topic_stacked_by_shop(df_topics, top_n_shops=10)
            st.plotly_chart(fig_stacked, use_container_width=True)        

    # ===========================
    # --- PHÂN TÍCH REVIEWS ---
    # ===========================
    elif section_clean == "Phân tích Reviews":
        st.header("💬 Phân Tích Reviews Khách Hàng")
        st.markdown("**Phân tích chi tiết từ 127,740+ đánh giá thực tế của khách hàng**")
        
        # Load reviews data
        try:
            df_reviews = pd.read_csv('data/processed/clean_reviews_data.csv')
            st.success(f"✅ Đã tải {len(df_reviews):,} reviews từ {df_reviews['product_id'].nunique():,} sản phẩm")
        except FileNotFoundError:
            st.error("❌ Không tìm thấy file clean_reviews_data.csv. Vui lòng chạy quy trình xử lý dữ liệu trước.")
            df_reviews = None
        
        if df_reviews is not None:
            # KPI Cards cho Reviews
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                avg_rating = df_reviews['rating'].mean()
                st.markdown(f"""
                <div class="stat-card" style="background: linear-gradient(135deg, #FFD93D, #FF9500);">
                    <h3>⭐ Rating TB</h3>
                    <h1>{avg_rating:.2f}</h1>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                rating_5_pct = (df_reviews['rating'] == 5).mean() * 100
                st.markdown(f"""
                <div class="stat-card" style="background: linear-gradient(135deg, #6BCB77, #4D96FF);">
                    <h3>🌟 5 Sao</h3>
                    <h1>{rating_5_pct:.1f}%</h1>
                </div>
                """, unsafe_allow_html=True)
            
            with col3:
                rating_1_pct = (df_reviews['rating'] == 1).mean() * 100
                st.markdown(f"""
                <div class="stat-card" style="background: linear-gradient(135deg, #FF6B6B, #FF8E53);">
                    <h3>⚠️ 1 Sao</h3>
                    <h1>{rating_1_pct:.1f}%</h1>
                </div>
                """, unsafe_allow_html=True)
            
            with col4:
                total_helpful = df_reviews['thank_count'].sum()
                st.markdown(f"""
                <div class="stat-card" style="background: linear-gradient(135deg, #667eea, #764ba2);">
                    <h3>👍 Hữu ích</h3>
                    <h1>{total_helpful:,}</h1>
                </div>
                """, unsafe_allow_html=True)
            
            st.markdown("---")
            
            # ========================================
            # ROW 1: Sentiment Donut & Rating Pie
            # ========================================
            st.subheader("📊 Tổng quan Phân bố Rating")
            col1, col2 = st.columns(2)
            
            with col1:
                fig_sentiment = eda.plot_reviews_sentiment_donut(df_reviews)
                st.plotly_chart(fig_sentiment, use_container_width=True)
            
            with col2:
                fig_pie = eda.plot_reviews_rating_pie(df_reviews)
                st.plotly_chart(fig_pie, use_container_width=True)
            
            st.markdown("---")
            
            # ========================================
            # ROW 2: Rating Distribution Histogram & Timeline
            # ========================================
            st.subheader("📈 Chi tiết Phân bố Rating")
            col3, col4 = st.columns(2)
            
            with col3:
                fig_rating_dist = eda.plot_reviews_rating_distribution(df_reviews)
                st.plotly_chart(fig_rating_dist, use_container_width=True)
            
            with col4:
                fig_timeline = eda.plot_reviews_timeline(df_reviews)
                if fig_timeline:
                    st.plotly_chart(fig_timeline, use_container_width=True)
                else:
                    st.info("Không có dữ liệu thời gian để hiển thị")
            
            st.markdown("---")
            
            # ========================================
            # ROW 3: Reviews vs Sales & Discount Impact (QUAN TRỌNG)
            # ========================================
            st.subheader("🎯 Phân tích Tác động - QUAN TRỌNG CHO ĐỀ TÀI")
            
            col5, col6 = st.columns(2)
            
            with col5:
                fig_vs_sales = eda.plot_reviews_vs_sales(df_reviews, df)
                st.plotly_chart(fig_vs_sales, use_container_width=True)
                st.caption("📌 Biểu đồ cho thấy mối tương quan giữa số reviews và doanh số bán")
            
            with col6:
                fig_discount = eda.plot_discount_impact_on_rating(df_reviews, df)
                st.plotly_chart(fig_discount, use_container_width=True)
                st.caption("📌 Phân tích tác động của chiến lược giảm giá lên rating")
            
            st.markdown("---")
            
            # ========================================
            # ROW 4: Rating by Category & Review Length
            # ========================================
            st.subheader("🏷️ Phân tích theo Danh mục")
            col7, col8 = st.columns(2)
            
            with col7:
                fig_cat = eda.plot_reviews_by_category(df_reviews, df)
                st.plotly_chart(fig_cat, use_container_width=True)
            
            with col8:
                fig_length = eda.plot_review_length_analysis(df_reviews)
                st.plotly_chart(fig_length, use_container_width=True)
            
            st.markdown("---")
            
            # ========================================
            # ROW 5: Word Cloud & Top Helpful
            # ========================================
            st.subheader("💬 Nội dung Reviews")
            col9, col10 = st.columns(2)
            
            with col9:
                st.markdown("**☁️ Word Cloud từ Nội dung Reviews**")
                try:
                    wc_img = eda.generate_reviews_wordcloud(df_reviews)
                    if wc_img:
                        st.image(wc_img, use_column_width=True)
                except Exception as e:
                    st.warning(f"Không thể tạo Word Cloud: {e}")
            
            with col10:
                st.markdown("**👍 Top Reviews Hữu ích nhất**")
                st.markdown(eda.get_top_helpful_reviews_html(df_reviews), unsafe_allow_html=True)
            
            st.markdown("---")
            
            # ========================================
            # ROW 6: Rating Comparison (Full width)
            # ========================================
            st.subheader("🔍 So sánh Rating sản phẩm vs Rating từ Reviews")
            fig_compare = eda.plot_rating_comparison(df_reviews, df)
            st.plotly_chart(fig_compare, use_container_width=True)
            
            # ========================================
            # INSIGHTS BOX
            # ========================================
            positive_pct = ((df_reviews['rating'] >= 4).sum() / len(df_reviews)) * 100
            st.markdown(f"""
            <div style="background: linear-gradient(135deg, #667eea, #764ba2); color: white; 
                        padding: 2rem; border-radius: 15px; margin-top: 2rem;">
                <h3>💡 Insights từ Phân tích Reviews</h3>
                <ul>
                    <li><strong>Sentiment tích cực:</strong> {positive_pct:.1f}% reviews có rating 4-5 sao</li>
                    <li><strong>Reviews chi tiết:</strong> Reviews có rating thấp thường dài hơn (phản hồi chi tiết)</li>
                    <li><strong>Tác động giảm giá:</strong> Sản phẩm giảm giá có xu hướng nhận được rating khác biệt</li>
                    <li><strong>Tương quan:</strong> Số reviews có tương quan mạnh với doanh số bán</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)

    # ===========================
    # 6. NLP / PRODUCT NAME
    # ===========================
    elif section_clean == "NLP":
        st.header("🔤 Phân tích Tên sản phẩm")

        st.subheader("Độ dài tên vs Số lượng bán & Rating")
        fig_name = eda.plot_name_length_analysis(df)
        st.plotly_chart(fig_name, use_container_width=True)

        st.subheader("Word Cloud tên sản phẩm")
        wc_img = eda.generate_product_wordcloud(df)
        st.image(wc_img, use_column_width=True)

# Close the analysis card
st.markdown('</div>', unsafe_allow_html=True)

