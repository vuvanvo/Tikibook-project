import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import re
from wordcloud import WordCloud
import underthesea
# ===========================
# --- TỔNG QUAN ---
# ===========================

# --- Bảng thống kê ---

def get_descriptive_stats(df: pd.DataFrame):
    """
    Trả về DataFrame mô tả thống kê đã đổi tên (index và cột) sang tiếng Việt.
    """
    cols_to_describe = ['price', 'original_price', 'rating_average', 
                        'review_count', 'quantity_sold_value']
    
    stats_df = df[cols_to_describe].describe()
    
    # Định nghĩa tên tiếng Việt
    rename_cols = {
        'price': 'Giá bán',
        'original_price': 'Giá gốc',
        'rating_average': 'Rating TB',
        'review_count': 'Lượt review',
        'quantity_sold_value': 'Lượng bán'
    }
    rename_index = {
        'count': 'Số lượng',
        'mean': 'Trung bình',
        'std': 'Độ lệch chuẩn',
        'min': 'Tối thiểu',
        '25%': 'Phân vị 25%',
        '50%': 'Trung vị (50%)',
        '75%': 'Phân vị 75%',
        'max': 'Tối đa'
    }
    
    # Đổi tên và định dạng
    stats_df = stats_df.rename(columns=rename_cols, index=rename_index)
    stats_df_formatted = stats_df.applymap(lambda x: f"{x:,.2f}")
    
    return stats_df_formatted

def _create_star_rating(rating: float) -> str:
    """Hàm trợ giúp: Chuyển rating số (ví dụ 4.7) thành dạng sao (ví dụ ⭐⭐⭐⭐🌗)."""
    if pd.isna(rating) or rating == 0:
        return "Chưa có"
    
    rounded_rating = round(rating * 2) / 2
    full_stars = int(rounded_rating)
    half_star = "🌗" if (rounded_rating - full_stars) > 0 else ""
    empty_stars = "☆" * (5 - full_stars - len(half_star))
    
    return "⭐" * full_stars + half_star + empty_stars

def _format_top_table_to_html(df: pd.DataFrame, headers: list) -> str:
    """
    Hàm trợ giúp: Chuyển DataFrame đã xử lý thành một bảng HTML 
    với Top 3 được highlight.
    """
    # Bắt đầu bảng HTML và thêm CSS
    html = """
    <style>
        .styled-table {
            border-collapse: collapse;
            width: 100%;
            font-size: 0.9em;
        }
        .styled-table th, .styled-table td {
            padding: 8px 6px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }
        .styled-table th {
            background-color: #CCFFE5;
        }
    </style>
    <table class='styled-table'>
    """
    
    # Thêm tiêu đề (headers)
    html += "<tr>"
    for h in headers:
        html += f"<th>{h}</th>"
    html += "</tr>"
    
    # Thêm các hàng (rows)
    for index, row in df.iterrows():
        style = ""
        stt = index + 1 
        
        # Áp dụng style cho Top 3
        if stt == 1:
            style = "font-weight: bold; font-size: 1.2m; color: #980000;"
        elif stt == 2:
            style = "font-weight: bold; color: #980000;"
        elif stt == 3:
            style = "color: #980000;"
            
        html += f"<tr style='{style}'>"
        html += f"<td>{stt}</td>" # Thêm cột STT
        
        # Thêm các giá trị cột còn lại
        for col_val in row.values:
            # Định dạng số cho đẹp
            if isinstance(col_val, (int, float)) and col_val > 1000:
                 html += f"<td>{col_val:,.0f}</td>"
            else:
                 html += f"<td>{col_val}</td>"
        html += "</tr>"
        
    html += "</table>"
    return html

# --- Bảng Top Sản phẩm ---
def get_top_selling_products_html(df: pd.DataFrame, n=10):
    """
    Trả về một chuỗi HTML của bảng Top N sản phẩm bán chạy nhất,
    với Top 3 được style.
    """
    top_selling = df.sort_values(by="quantity_sold_value", ascending=False).head(n)
    cols_to_show = ['name', 'quantity_sold_value', 'price', 'rating_average']
    
    # SỬA LỖI STT: Reset index để đảm bảo STT bắt đầu từ 0
    df_processed = top_selling[cols_to_show].reset_index(drop=True) 
    
    headers = ["STT", "Tên sách", "SL bán", "Giá bán", "Rating"]
    
    return _format_top_table_to_html(df_processed, headers)

# --- Bảng Top Sản phẩm được đánh giá cao ---
def get_top_rated_products_html(df: pd.DataFrame, n=10, min_reviews=20):
    """
    Trả về một chuỗi HTML của bảng Top N sản phẩm rating cao nhất,
    với Top 3 được style.
    """
    df_filtered = df[df['review_count'] >= min_reviews].copy()
    
    # THAY ĐỔI: Sắp xếp theo rating, sau đó là review_count (để phá vỡ thế hòa)
    top_rated = df_filtered.sort_values(
        by=["rating_average", "review_count"], 
        ascending=[False, False]
    ).head(n)
    
    # Tạo cột rating sao
    top_rated['rating_sao'] = top_rated['rating_average'].apply(_create_star_rating)
    
    # THAY ĐỔI: Bỏ cột 'rating_average'
    cols_to_show = ['name', 'rating_sao','review_count'] 
    
    # SỬA LỖI STT: Reset index để đảm bảo STT bắt đầu từ 0
    df_processed = top_rated[cols_to_show].reset_index(drop=True) 

    # THAY ĐỔI: Bỏ "Rating" (số) khỏi headers
    headers = ["STT", "Tên sách", "Xếp hạng (Sao)", "Số lượt review"] 
    
    return _format_top_table_to_html(df_processed, headers)

# ===========================
# --- PHÂN TÍCH GIÁ ---
# ===========================

# --- Histogram phân phối giá bán và giá gốc  ---
def plot_price_distributions_side_by_side(df: pd.DataFrame):
    """
    Tạo 2 biểu đồ histogram (price và original_price) đặt cạnh nhau.
    Highlight cột có giá trị cao nhất.
    """
    # Lọc outliers (98th percentile) để biểu đồ dễ nhìn hơn
    price_cap = df['price'].quantile(0.98)
    orig_price_cap = df['original_price'].quantile(0.98)
    
    df_filtered = df[(df['price'] < price_cap) & 
                     (df['original_price'] < orig_price_cap)]
    
    fig = make_subplots(
        rows=1, cols=2, 
        subplot_titles=("Phân phối Giá Bán", 
                        "Phân phối Giá Gốc")
    )
    
    # --- Biểu đồ 1: Giá Bán ---
    # Tính toán bins
    counts_price, bins_price = np.histogram(df_filtered['price'], bins=50)
    bin_centers_price = (bins_price[:-1] + bins_price[1:]) / 2
    
    # Tạo màu chuyên nghiệp
    colors_price = ['#6366F1'] * len(counts_price)
    max_idx_price = np.argmax(counts_price)
    colors_price[max_idx_price] = '#FF6B9D' # Màu hồng nổi bật cho cột cao nhất
    
    fig.add_trace(
        go.Bar(x=bin_centers_price, y=counts_price, marker_color=colors_price, name="Giá bán"),
        row=1, col=1
    )
    
    # --- Biểu đồ 2: Giá Gốc ---
    counts_orig, bins_orig = np.histogram(df_filtered['original_price'], bins=50)
    bin_centers_orig = (bins_orig[:-1] + bins_orig[1:]) / 2
    
    colors_orig = ["#00D9FF"] * len(counts_orig)
    max_idx_orig = np.argmax(counts_orig)
    colors_orig[max_idx_orig] = '#FFB84D' # Màu vàng cam nổi bật
    
    fig.add_trace(
        go.Bar(x=bin_centers_orig, y=counts_orig, marker_color=colors_orig, name="Giá gốc"),
        row=1, col=2
    )
    
    fig.update_layout(
        title_text="📊 Phân phối giá (đã lọc 1% outliers, highlight cột cao nhất)",
        showlegend=False,
        height=450,
        hovermode='x unified',
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)'
    )
    fig.update_xaxes(title_text="Giá (VND)", row=1, col=1, tickformat=',.0f')
    fig.update_xaxes(title_text="Giá gốc (VND)", row=1, col=2, tickformat=',.0f')
    fig.update_yaxes(title_text="Số lượng sản phẩm", row=1, col=1)
    
    # Add mean lines
    mean_price = df_filtered['price'].mean()
    fig.add_vline(x=mean_price, line_dash="dash", line_color="#FF1493", 
                  annotation_text=f"TB: {mean_price:,.0f}đ", row=1, col=1)
    
    return fig

# --- Histogram phân phối Tỷ lệ Chiết khấu ---
def plot_discount_rate_histogram(df: pd.DataFrame):
    df_plot = df.copy()
    
    # Tính toán discount_rate
    df_plot['discount_rate'] = np.where(
        df_plot['original_price'] > 0, 
        (df_plot['original_price'] - df_plot['price']) / df_plot['original_price'], 
        0
    )
    
    # Lọc các giá trị vô lý (ví dụ: giảm giá > 100% hoặc < 0%)
    df_plot = df_plot[(df_plot['discount_rate'] >= 0) & (df_plot['discount_rate'] <= 1)]
    
    # Tạo color gradient dựa trên mức giảm giá
    fig = px.histogram(
        df_plot, 
        x="discount_rate", 
        nbins=20,
        title="💸 Phân phối Tỷ lệ Chiết khấu (0% - 100%)",
        labels={"discount_rate": "Tỷ lệ Chiết khấu", "count": "Số lượng sản phẩm"},
        color_discrete_sequence=['#FF6B9D']  # Màu hồng chuyên nghiệp
    )
    
    # Styling nâng cao
    fig.update_traces(
        marker=dict(
            color='#FF6B9D',
            line=dict(color='#FF1493', width=1.2),
            opacity=0.8
        ),
        hovertemplate="<b>Tỷ lệ giảm giá:</b> %{x:.1%}<br>" +
                     "<b>Số sản phẩm:</b> %{y}<br>" +
                     "<extra></extra>"
    )
    
    # Layout cải tiến với gradient background
    fig.update_layout(
        title=dict(
            text="💸 Phân phối Tỷ lệ Chiết khấu (0% - 100%)",
            x=0.5,
            font=dict(size=18, color='#2c3e50', family="Inter")
        ),
        xaxis_title="Tỷ lệ Chiết khấu",
        yaxis_title="Số lượng sản phẩm",
        xaxis_tickformat='.0%',
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(
            showgrid=True,
            gridcolor='rgba(128,128,128,0.2)',
            gridwidth=1,
            showline=True,
            linecolor='#34495e',
            tickfont=dict(color='#34495e', size=12)
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor='rgba(128,128,128,0.2)',
            gridwidth=1,
            showline=True,
            linecolor='#34495e',
            tickfont=dict(color='#34495e', size=12)
        ),
        font=dict(color='#2c3e50'),
        height=400
    )
    
    # Thêm annotation về insight (với safe check)
    max_discount = df_plot['discount_rate'].mode().iloc[0] if not df_plot['discount_rate'].mode().empty else 0
    
    # Safe check cho histogram data
    try:
        if hasattr(fig.data[0], 'y') and fig.data[0].y is not None:
            max_y = max(fig.data[0].y) if len(fig.data[0].y) > 0 else 100
        else:
            max_y = len(df_plot) / 20  # Estimate based on data size and bins
            
        fig.add_annotation(
            x=max_discount,
            y=max_y * 0.8,
            text=f"Peak: {max_discount:.0%}",
            showarrow=True,
            arrowhead=2,
            arrowcolor='#FF4757',
            bgcolor='#FF6B6B',
            bordercolor='#FF4757',
            font=dict(color='white', size=12)
        )
    except (AttributeError, IndexError, TypeError):
        # Skip annotation if there's any issue with data access
        pass
    
    return fig

# --- Trực quan hóa Doanh số theo Phân khúc giá ---
def _get_price_segment_labels():
    """Hàm trợ giúp trả về bins và labels cho phân khúc giá."""
    bins = [0, 50000, 100000, 150000, 300000, np.inf]
    labels = ['1. Rất rẻ (<50k)', '2. Rẻ (50-100k)', '3. Trung bình (100-150k)', 
              '4. Cao (150-300k)', '5. Cao cấp (>300k)']
    return bins, labels
def plot_segment_sales_waterfall(df: pd.DataFrame):
    df_plot = df.copy()
    bins, labels = _get_price_segment_labels()

    df_plot['price_segment'] = pd.cut(df_plot['price'], bins=bins, labels=labels, right=False)
    segment_sales = df_plot.groupby('price_segment', observed=True)['quantity_sold_value'].sum().reset_index()

    fig = go.Figure(go.Waterfall(
        x=segment_sales['price_segment'],
        y=segment_sales['quantity_sold_value'],
        text=[f"{v:,}" for v in segment_sales['quantity_sold_value']],
        connector={"line":{"color":"lightgray"}}
    ))

    fig.update_layout(
        title="Đóng góp doanh số theo từng phân khúc giá",
        xaxis_title="Phân khúc giá",
        yaxis_title="Số lượng bán"
    )
    return fig

# --- Trực quan hóa Rating theo Phân khúc giá ---
def plot_segment_rating_bar(df: pd.DataFrame):
    df_plot = df[df['rating_average'] > 0].copy() # Chỉ tính sản phẩm có rating
    bins, labels = _get_price_segment_labels()
    
    df_plot['price_segment'] = pd.cut(df_plot['price'], bins=bins, labels=labels, right=False)

    # Nhóm và tính rating trung bình
    segment_rating = df_plot.groupby('price_segment', observed=True)['rating_average'].mean().reset_index()

    fig = px.bar(
        segment_rating,
        x='price_segment',
        y='rating_average',
        title="Rating Trung bình theo Phân khúc giá",
        text_auto='.2f' # Hiển thị số rating trên cột
    )
    
    # Set Y-axis range để thể hiện rõ sự khác biệt nhỏ
    min_rating = segment_rating['rating_average'].min()
    fig.update_layout(
        xaxis_title="Phân khúc giá",
        yaxis_title="Rating Trung bình (1-5)",
        yaxis_range=[min_rating - 0.1, 5] # Bắt đầu trục Y gần giá trị nhỏ nhất
    )
    return fig

# ===================================
# --- PHÂN TÍCH RATING ---
# ===================================
# --- Histogram phân phối rating_average ---
def plot_rating_distribution(df: pd.DataFrame):
    """
    Tạo biểu đồ histogram thể hiện phân phối của rating_average.
    Highlight cột có giá trị cao nhất.
    """
    df_rated = df[df['rating_average'] > 0].copy()
    
    # Tính toán bins
    counts, bins = np.histogram(df_rated['rating_average'], bins=20)
    bin_centers = (bins[:-1] + bins[1:]) / 2
    
    # Tạo màu chuyên nghiệp
    colors = ['#8B5CF6'] * len(counts)
    max_idx = np.argmax(counts)
    colors[max_idx] = '#FFB84D' # Màu vàng cam nổi bật
    
    # Dùng go.Bar thay vì px.histogram
    fig = go.Figure(data=[
        go.Bar(x=bin_centers, y=counts, marker_color=colors)
    ])
    
    fig.update_layout(
        title="⭐ Phân phối điểm Rating",
        xaxis_title="Điểm Rating (1-5)",
        yaxis_title="Số lượng sản phẩm",
        height=400,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        hovermode='closest'
    )
    
    # Add median line
    median_rating = df_rated['rating_average'].median()
    mean_rating = df_rated['rating_average'].mean()
    fig.add_vline(x=median_rating, line_dash="solid", line_color="#00D9FF", line_width=2,
                  annotation_text=f"Median: {median_rating:.2f}")
    fig.add_vline(x=mean_rating, line_dash="dash", line_color="#FF6B9D", line_width=2,
                  annotation_text=f"Mean: {mean_rating:.2f}")
    
    return fig

# ==========================
# --- PHÂN TÍCH DOANH SỐ ---
# ==========================

# --- Scatter plot Giảm giá vs Doanh thu ---
def plot_discount_vs_revenue_scatter(df: pd.DataFrame):
# ... (Nội dung hàm giữ nguyên) ...
    df_plot = df.copy()
    
    # 1. Tính toán 'discount_rate'
    df_plot['discount_rate'] = np.where(
        df_plot['original_price'] > 0, 
        (df_plot['original_price'] - df_plot['price']) / df_plot['original_price'], 
        0
    )
    
    # 2. (MỚI) Tính toán 'revenue' (Doanh thu)
    df_plot['revenue'] = df_plot['price'] * df_plot['quantity_sold_value']
    
    # 3. Lọc dữ liệu bất thường
    df_plot = df_plot[(df_plot['discount_rate'] >= 0) & (df_plot['discount_rate'] <= 1)]
    # Lọc outliers theo Doanh thu (top 1%)
    revenue_cap = df_plot['revenue'].quantile(0.99)
    df_plot = df_plot[df_plot['revenue'] < revenue_cap]
    
    # 4. Vẽ scatter plot với trendline
    fig = px.scatter(
        df_plot,
        x="discount_rate",
        y="revenue", # (CẬP NHẬT)
        title="Tương quan: Tỷ lệ Giảm giá vs. Doanh thu (lọc 1% outliers)",
        trendline="ols", 
        opacity=0.5,
        hover_data=['name', 'revenue'], # (CẬP NHẬT)
        trendline_color_override="red"
    )
    
    fig.update_layout(
        xaxis_title="Tỷ lệ Chiết khấu",
        yaxis_title="Doanh thu (VND)", # (CẬP NHẬT)
        xaxis_tickformat='.0%'
    )
    return fig

# --- Scatter plot Phân theo Danh mục ---
def plot_discount_vs_sales_by_category(df: pd.DataFrame):
    """
    (MỚI) Tạo Scatter plot (facet) giữa Giảm giá và Số lượng bán,
    phân theo các Danh mục sản phẩm chính.
    """
    df_plot = df.copy()

    # 1. Tính toán 'discount_rate'
    df_plot['discount_rate'] = np.where(
        df_plot['original_price'] > 0,
        (df_plot['original_price'] - df_plot['price']) / df_plot['original_price'],
        0
    )

    # 2. Nhóm các danh mục: Lấy 5 danh mục có nhiều sản phẩm nhất
    # (hoặc bạn có thể dùng 'quantity_sold_value'.sum() tùy mục đích)
    top_categories = df_plot['category_name'].value_counts().nlargest(5).index
    
    df_plot['category_plot'] = np.where(
        df_plot['category_name'].isin(top_categories),
        df_plot['category_name'],
        'Danh mục khác' # 'Other'
    )

    # 3. Lọc outliers để biểu đồ dễ đọc
    sales_cap = df_plot['quantity_sold_value'].quantile(0.99)
    df_plot = df_plot[df_plot['quantity_sold_value'] < sales_cap]
    df_plot = df_plot[(df_plot['discount_rate'] >= 0) & (df_plot['discount_rate'] <= 1)]

    # 4. Vẽ biểu đồ Facet
    fig = px.scatter(
        df_plot,
        x="discount_rate",
        y="quantity_sold_value",
        color="category_plot",      # Tô màu theo nhóm
        facet_col="category_plot",    # (QUAN TRỌNG) Tạo 6 biểu đồ con
        facet_col_wrap=3,           # Ngắt dòng sau 3 biểu đồ
        title="Tác động Giảm giá lên Số lượng bán (Phân theo Danh mục)",
        trendline="ols",            # Thêm đường xu hướng cho TỪNG biểu đồ con
        # Thay đổi màu trendline để dễ nhìn
        trendline_color_override="grey",
        hover_data=['name', 'category_name'],
        opacity=0.3
    )
    
    # 5. Tùy chỉnh layout
    fig.update_layout(
        xaxis_title="Tỷ lệ Chiết khấu",
        yaxis_title="Số lượng bán",
        xaxis_tickformat='.0%'
    )
    # Đổi tên tiêu đề của các biểu đồ con
    fig.for_each_annotation(lambda a: a.update(text=a.text.split("=")[-1]))
    # Ẩn chú thích màu (vì đã có tiêu đề)
    fig.update_layout(showlegend=False)
    
    return fig
# --- (Kết thúc hàm mới) ---

# --- 2. Trực quan hóa Tương tác ---
def plot_score_vs_sales_comparison(df: pd.DataFrame):
    """
    So sánh tương quan giữa (Rating vs Sales) và (Product Score vs Sales).
    """
    df_plot = df[df['review_count'] > 0].copy() # Chỉ tính SP có review
    
    # Tính toán product_score (Điểm uy tín)
    C = df_plot['rating_average'].mean()
    m = df_plot['review_count'].quantile(0.90) # Số review tối thiểu (top 90%)
    
    R = df_plot['rating_average']
    v = df_plot['review_count']
    
    df_plot['product_score'] = (v / (v + m) * R) + (m / (v + m) * C)
    
    # Tạo subplot
    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=(
            "Rating Gốc vs Số lượng bán",
            "Điểm Uy tín (Score) vs Số lượng bán"
        )
    )
    
    # Biểu đồ 1: Rating Gốc
    fig.add_trace(
        go.Scatter(
            x=df_plot['rating_average'], 
            y=df_plot['quantity_sold_value'], 
            mode='markers',
            marker=dict(opacity=0.5, color='#6366F1')
        ),
        row=1, col=1
    )
    
    # Biểu đồ 2: Product Score
    fig.add_trace(
        go.Scatter(
            x=df_plot['product_score'], 
            y=df_plot['quantity_sold_value'], 
            mode='markers',
            marker=dict(opacity=0.5, color='#FFB84D')
        ),
        row=1, col=2
    )
    
    fig.update_layout(
        title_text="So sánh Tương quan (Trục Y Log)",
        height=500,
        showlegend=False
    )
    fig.update_xaxes(title_text="Rating Gốc (1-5)", row=1, col=1)
    fig.update_xaxes(title_text="Điểm Uy tín (đã chuẩn hóa)", row=1, col=2)
    fig.update_yaxes(title_text="Số lượng bán (Log Scale)", type="log") # Áp dụng Log cho cả 2
    
    return fig

# --- 3. Trực quan hóa theo Nhóm ---
def plot_price_vs_category_histogram(df: pd.DataFrame):
    """
    Phân tích chiến lược định giá so với Trung bình của Danh mục.
    """
    df_plot = df.copy()
    
    # Tính toán giá trung bình theo category
    df_plot['category_avg_price'] = df_plot.groupby('category_id')['price'].transform('mean')
    
    # Tính chênh lệch
    df_plot['price_vs_category'] = df_plot['price'] - df_plot['category_avg_price']
    
    # Lọc outliers (ví dụ: 1% thấp nhất và 99% cao nhất) để biểu đồ dễ nhìn
    low = df_plot['price_vs_category'].quantile(0.01)
    high = df_plot['price_vs_category'].quantile(0.99)
    df_plot = df_plot[(df_plot['price_vs_category'] > low) & (df_plot['price_vs_category'] < high)]
    
    # Tạo colors dựa trên vị trí so với 0
    colors = ['#4ECDC4' if x >= 0 else '#FF6B6B' for x in df_plot['price_vs_category']]
    
    fig = px.histogram(
        df_plot,
        x='price_vs_category',
        nbins=50,
        title="🏷️ Phân phối chênh lệch giá so với Trung bình Danh mục",
        labels={
            "price_vs_category": "Chênh lệch Giá", 
            "count": "Số lượng sản phẩm"
        },
        color_discrete_sequence=['#00D9FF']  # Màu cyan chuyên nghiệp
    )
    
    # Styling nâng cao với gradient colors
    fig.update_traces(
        marker=dict(
            color='#00D9FF',
            line=dict(color='#00BFFF', width=1.2),
            opacity=0.8
        ),
        hovertemplate="<b>Chênh lệch giá:</b> %{x:,.0f}đ<br>" +
                     "<b>Số sản phẩm:</b> %{y}<br>" +
                     "<b>Ý nghĩa:</b> %{customdata}<br>" +
                     "<extra></extra>"
    )
    
    # Thêm đường vạch reference line tại 0 với styling đẹp
    fig.add_vline(
        x=0, 
        line_dash="dash", 
        line_color="#FF4757",
        line_width=3,
        annotation_text="📊 Giá TB Danh mục",
        annotation_position="top",
        annotation=dict(
            font=dict(size=12, color='#FF4757', family="Inter"),
            bgcolor='rgba(255, 71, 87, 0.1)',
            bordercolor='#FF4757',
            borderwidth=1
        )
    )
    
    # Layout cải tiến với professional styling
    fig.update_layout(
        title=dict(
            text="🏷️ Phân phối chênh lệch giá so với Trung bình Danh mục",
            x=0.5,
            font=dict(size=18, color='#2c3e50', family="Inter")
        ),
        xaxis_title="Chênh lệch Giá (Giá SP - Giá TB Danh mục)",
        yaxis_title="Số lượng sản phẩm",
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(
            showgrid=True,
            gridcolor='rgba(128,128,128,0.2)',
            gridwidth=1,
            showline=True,
            linecolor='#34495e',
            tickfont=dict(color='#34495e', size=12),
            tickformat=',.0f'
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor='rgba(128,128,128,0.2)',
            gridwidth=1,
            showline=True,
            linecolor='#34495e',
            tickfont=dict(color='#34495e', size=12)
        ),
        font=dict(color='#2c3e50'),
        height=400
    )
    
    # Thêm annotations về insights (với safe check)
    mean_diff = df_plot['price_vs_category'].mean()
    std_diff = df_plot['price_vs_category'].std()
    
    # Safe check cho histogram data
    try:
        if hasattr(fig.data[0], 'y') and fig.data[0].y is not None:
            max_y = max(fig.data[0].y) if len(fig.data[0].y) > 0 else 100
        else:
            max_y = len(df_plot) / 50  # Estimate based on data size and bins
        
        # Zone annotations
        fig.add_annotation(
            x=mean_diff + std_diff,
            y=max_y * 0.7,
            text="💰 Giá cao hơn TB",
            showarrow=True,
            arrowhead=2,
            arrowcolor='#4ECDC4',
            bgcolor='#4ECDC4',
            bordercolor='#26D0CE',
            font=dict(color='white', size=11)
        )
        
        fig.add_annotation(
            x=mean_diff - std_diff,
            y=max_y * 0.7,
            text="🏷️ Giá thấp hơn TB",
            showarrow=True,
            arrowhead=2,
            arrowcolor='#FF6B6B',
            bgcolor='#FF6B6B',
            bordercolor='#FF4757',
            font=dict(color='white', size=11)
        )
    except (AttributeError, IndexError, TypeError):
        # Skip annotations if there's any issue with data access
        pass
    
    return fig
    
def plot_price_vs_category_histogram_bar(df: pd.DataFrame):
# ... (Nội dung hàm giữ nguyên) ...
    df_plot = df.copy()
    
    # 1. Tính toán giá trung bình theo category
    df_plot['category_avg_price'] = df_plot.groupby('category_id')['price'].transform('mean')
    
    # 2. Tính chênh lệch
    df_plot['price_vs_category_diff'] = df_plot['price'] - df_plot['category_avg_price']
    
    # 3. (MỚI) Định nghĩa 3 nhóm chiến lược
    def set_strategy_group(diff):
        # Đặt một ngưỡng (ví dụ: 5000đ) để coi là "Quanh TB"
        threshold = 5000 
        if diff < -threshold:
            return "1. Định giá thấp (Rẻ hơn TB)"
        elif diff > threshold:
            return "3. Định giá cao (Đắt hơn TB)"
        else:
            return "2. Quanh giá TB"
            
    df_plot['strategy_group'] = df_plot['price_vs_category_diff'].apply(set_strategy_group)
    
    # 4. (MỚI) Đếm số lượng sản phẩm trong mỗi nhóm
    strategy_counts = df_plot['strategy_group'].value_counts().reset_index()
    strategy_counts.columns = ['strategy_group', 'product_count']
    
    # 5. (MỚI) Vẽ Bar Chart
    fig = px.bar(
        strategy_counts,
        x='strategy_group',
        y='product_count',
        title="Chiến lược Định giá (so với Trung bình Danh mục)",
        text_auto=True # Hiển thị số lượng trên cột
    )
    
    fig.update_layout(
        xaxis_title="Loại chiến lược định giá",
        yaxis_title="Số lượng sản phẩm"
    )
    fig.update_traces(marker_color=["#6366F1", "#8B5CF6", "#10B981"]) # Màu chuyên nghiệp
    
    return fig

# --- 4. Ma trận Tương quan (CẬP NHẬT) ---

def plot_correlation_heatmap(df: pd.DataFrame):
    """
    Tạo ma trận tương quan (heatmap) cho các biến số quan trọng.
    (CẬP NHẬT: Che nửa trên của ma trận)
    """
    df_corr = df.copy()
    
    # 1. Tính toán 'discount_rate'
    df_corr['discount_rate'] = np.where(
        df_corr['original_price'] > 0, 
        (df_corr['original_price'] - df_corr['price']) / df_corr['original_price'], 
        0
    )
    
    # 2. Chọn và Đổi tên các cột
    cols_to_corr = {
        'price': 'Giá bán',
        'rating_average': 'Rating',
        'review_count': 'Lượt review',
        'quantity_sold_value': 'Số lượng bán',
        'discount_rate': 'Tỷ lệ giảm giá'
    }
    
    df_corr_final = df_corr[cols_to_corr.keys()].rename(columns=cols_to_corr)
    
    # 3. Tính ma trận tương quan
    corr_matrix = df_corr_final.corr()
    
    # 4. (CẬP NHẬT) Tạo mặt nạ (mask) để che nửa trên
    mask = np.triu(np.ones_like(corr_matrix, dtype=bool), k=1) # k=1 để giữ đường chéo
    corr_matrix_masked = corr_matrix.where(~mask) # Áp dụng mask
    
    # 5. Vẽ Heatmap
    fig = px.imshow(
        corr_matrix_masked, # Sử dụng ma trận đã che
        text_auto=True, # Hiển thị số trong ô
        aspect="auto",
        color_continuous_scale='RdBu_r', # Đỏ (dương) - Xanh (âm)
        zmin=-1, # Đảm bảo thang màu từ -1
        zmax=1,  # đến 1
        title="Ma trận tương quan"
    )
    
    fig.update_layout(
        xaxis_title=None,
        yaxis_title=None
    )
    return fig

# --- (MỚI) PHẦN 4: PHÂN TÍCH TÊN SẢN PHẨM ---

def plot_name_length_analysis(df: pd.DataFrame):
    """
    Phân tích ảnh hưởng của độ dài tên sản phẩm đến
    Số lượng bán và Rating.
    """
    df_plot = df.copy()
    
    # 1. Tính toán độ dài tên
    df_plot['name_length'] = df_plot['name'].str.len()

    # 2. Lọc outliers
    sales_cap = df_plot['quantity_sold_value'].quantile(0.99)
    df_filtered = df_plot[df_plot['quantity_sold_value'] < sales_cap]
    
    length_cap = df_plot['name_length'].quantile(0.99)
    df_filtered = df_filtered[df_filtered['name_length'] < length_cap]
    
    # 3. Tạo 2 biểu đồ
    fig = make_subplots(
        rows=1, cols=2, 
        subplot_titles=("Tên dài vs. Số lượng bán", "Tên dài vs. Rating")
    )

    # Biểu đồ 1: vs Sales
    fig_sales = px.scatter(
        df_filtered, 
        x='name_length', 
        y='quantity_sold_value', 
        trendline="ols",
        trendline_color_override="#ed3737",
        opacity=0.5
    )
    # Thêm scatter và trendline vào subplot
    fig.add_trace(fig_sales.data[0], row=1, col=1)
    fig.add_trace(fig_sales.data[1], row=1, col=1)

    # Biểu đồ 2: vs Rating
    df_rated = df_filtered[df_filtered['rating_average'] > 0]
    fig_rating = px.scatter(
        df_rated, 
        x='name_length', 
        y='rating_average', 
        trendline="ols",
        trendline_color_override="#ed3737",
        opacity=0.5
    )
    # Thêm scatter và trendline vào subplot
    fig.add_trace(fig_rating.data[0], row=1, col=2)
    fig.add_trace(fig_rating.data[1], row=1, col=2)
    
    # Cập nhật màu cho trendline thứ 2

    fig.update_layout(
        title_text="Phân tích ảnh hưởng độ dài tên sản phẩm", 
        showlegend=False
    )
    fig.update_xaxes(title_text="Độ dài tên (số ký tự)", row=1, col=1)
    fig.update_xaxes(title_text="Độ dài tên (số ký tự)", row=1, col=2)
    fig.update_yaxes(title_text="Số lượng bán", row=1, col=1)
    fig.update_yaxes(title_text="Rating Trung bình", row=1, col=2)
    
    return fig

def generate_product_wordcloud(df: pd.DataFrame):
    """
    Tạo Word Cloud từ tên sản phẩm,
    trả về một đối tượng PIL Image.
    """
    if 'WordCloud' not in globals():
        print("Lỗi: Thư viện 'wordcloud' chưa được tải.")
        return None

    # 1. Gộp tất cả tên sản phẩm, bỏ qua NaN
    text = " ".join(name for name in df.name if name and isinstance(name, str))
    
    # 2. Làm sạch văn bản: bỏ dấu câu, số, chuyển sang chữ thường
    text = re.sub(r'[^\w\s]', '', text) # Bỏ dấu câu
    text = re.sub(r'\d+', '', text)      # Bỏ số
    text = text.lower()                # Chuyển sang chữ thường
    
    # 3. Danh sách stopwords tiếng Việt (mở rộng)
    stopwords = set([
        'sách', 'bìa', 'mềm', 'cứng', 'tập', 'bộ', 'và', 'của', 'là', 'có', 'cuốn', 'truyện',
        'tranh', 'cho', 'bé', 'tác', 'giả', 'combo', 'trọn', 'phần', 'đặc', 'biệt', 'tái', 'bản',
        'lẻ', 'phát', 'hành', 'tuyển', 'chọn', 'kèm', 'quà', 'tặng', 'gồm', 'in', 'màu', 'nhiều',
        'về', 'cái', 'làm', 'một', 'để', 'các', 'những', 'này', 'đó', 'từ', 'trong', 'với',
        'không', 'khi', 'như', 'thì', 'lại', 'ra', 'vào', 'đây', 'đến', 'người', 'tại', 'cùng',
        'quyển', 'cuốn', 'thế', 'giới', 'việt', 'nam', 'nhật', 'bản'
    ])

    # 4. Tạo WordCloud
    wc = WordCloud(
        stopwords=stopwords, 
        background_color="white", 
        width=1000, 
        height=500,
        collocations=True, # Tắt việc gộp 2 từ
        font_path=None # Sẽ dùng font mặc định
    )
    
    wc.generate(text)
    
    return wc.to_image() # Trả về PIL Image

def plot_top20_revenue_books(df: pd.DataFrame):
    """Biểu đồ cột ngang Top 20 sách doanh thu cao nhất."""
    df_plot = df.copy()
    df_plot['revenue'] = df_plot['price'] * df_plot['quantity_sold_value']
    
    top20 = df_plot.sort_values('revenue', ascending=False).head(20)
    
    fig = px.bar(
        top20,
        x='revenue',
        y='name',
        orientation='h',
        title='Top 20 Sách có Doanh thu Cao nhất',
        text_auto='.3s',
        labels={'revenue': 'Doanh thu (VND)', 'name': 'Tên sách'}
    )
    fig.update_layout(yaxis=dict(autorange="reversed"))
    fig.update_traces(marker_color='#1f77b4')
    
    return fig

def plot_revenue_treemap(df: pd.DataFrame):
    """Treemap doanh thu theo thể loại sách."""
    df_plot = df.copy()
    df_plot['revenue'] = df_plot['price'] * df_plot['quantity_sold_value']
    
    df_grouped = df_plot.groupby('category_name')['revenue'].sum().reset_index()
    
    fig = px.treemap(
        df_grouped,
        path=['category_name'],
        values='revenue',
        title='Phân bố Doanh thu theo Thể loại Sách',
        color='revenue',
        color_continuous_scale='Earth'
    )
    fig.update_layout(margin = dict(t=50, l=25, r=25, b=25))
    return fig

def plot_price_elasticity_by_category(df: pd.DataFrame, min_products=30):
    """
    Tính và vẽ biểu đồ Độ co giãn của giá (Price Elasticity) theo danh mục.
    Dùng hồi quy tuyến tính trên thang Log-Log: ln(Quantity) = a + b * ln(Price)
    Hệ số b chính là độ co giãn.
    """
    results = []
    df_clean = df[(df['price'] > 0) & (df['quantity_sold_value'] > 0)].copy()
    
    df_clean['log_price'] = np.log(df_clean['price'])
    df_clean['log_quantity'] = np.log(df_clean['quantity_sold_value'])
    
    for cat, group in df_clean.groupby('category_name'):
        if len(group) < min_products:
            continue
        # Tính hồi quy tuyến tính (Slope = Elasticity)
        slope, intercept = np.polyfit(group['log_price'], group['log_quantity'], 1)
        
        results.append({
            'category': cat,
            'elasticity': slope,
            'num_products': len(group)
        })
    
    if not results:
        return None
        
    df_elasticity = pd.DataFrame(results)
    df_elasticity = df_elasticity.sort_values('elasticity')
    
    def classify_elasticity(e):
        if e < -1: return "Co giãn mạnh (Nhạy cảm giá)"
        elif e > 0: return "Bất thường (Tương quan dương)"
        else: return "Ít co giãn (Ít nhạy cảm)"
        
    df_elasticity['type'] = df_elasticity['elasticity'].apply(classify_elasticity)
    
    fig = px.bar(
        df_elasticity,
        x='elasticity',
        y='category',
        orientation='h',
        color='type',
        title='Độ co giãn của cầu theo giá (Price Elasticity) theo Danh mục',
        labels={'elasticity': 'Hệ số co giãn (Elasticity)', 'category': 'Danh mục'},
        hover_data=['num_products']
    )
    
    fig.add_vline(x=-1, line_dash="dash", line_color="red", annotation_text="Ngưỡng đàn hồi (-1)")
    fig.add_vline(x=0, line_color="black")
    
    return fig

# --- PHÂN TÍCH RATING ---

def plot_rating_vs_review_heatmap(df: pd.DataFrame):
    df_plot = df[df["review_count"] > 0].copy()

    fig = px.scatter(
        df_plot,
        x="rating_average",
        y="category_name",
        size="review_count",
        title="Bubble Chart: Rating vs Review theo Danh mục",
        size_max=40
    )
    return fig

def plot_review_rate_histogram(df: pd.DataFrame):
    """
    Tính toán và vẽ biểu đồ phân phối Tỷ lệ Review (Review Rate).
    Review Rate = review_count / quantity_sold_value
    (Tỷ lệ khách hàng để lại đánh giá sau khi mua)
    """
    df_plot = df.copy()
    
    # Chỉ tính cho sản phẩm đã bán được hàng
    df_plot = df_plot[df_plot['quantity_sold_value'] > 0]
    
    # Tính Review Rate
    df_plot['review_rate'] = df_plot['review_count'] / df_plot['quantity_sold_value']
    
    # Lọc các giá trị vô lý (rate > 1, tức review nhiều hơn bán - có thể do buff ảo hoặc lỗi data)
    # và lọc rate = 0 để xem phân phối thực tế của những người CÓ review
    df_plot = df_plot[(df_plot['review_rate'] <= 1) & (df_plot['review_rate'] > 0)]
    
    # Tính trung bình để hiển thị
    avg_rate = df_plot['review_rate'].mean()
    
    fig = px.histogram(
        df_plot, 
        x="review_rate", 
        nbins=50, 
        title=f"Phân phối Tỷ lệ Review (Trung bình: {avg_rate:.2%})",
        labels={'review_rate': 'Tỷ lệ Review (Review / Sold)'}
    )
    
    # Thêm đường trung bình
    fig.add_vline(x=avg_rate, line_dash="dash", line_color="red", 
                  annotation_text=f"TB: {avg_rate:.1%}")
    
    fig.update_layout(
        xaxis_tickformat='.0%', # Hiển thị trục X dạng %
        yaxis_title="Số lượng sản phẩm"
    )
    return fig

def plot_rating_boxplot_by_price_segment(df: pd.DataFrame):
    """
    Tạo biểu đồ Box Plot thể hiện phân phối Rating theo Phân khúc giá.
    """
    df_plot = df.copy()
    
    # Định nghĩa phân khúc giá
    bins = [0, 50000, 100000, 150000, 300000, np.inf]
    labels = ['1. Rất rẻ (<50k)', '2. Rẻ (50-100k)', '3. Trung bình (100-150k)', 
              '4. Cao (150-300k)', '5. Cao cấp (>300k)']
    
    df_plot['price_segment'] = pd.cut(df_plot['price'], bins=bins, labels=labels, right=False)
    
    # Chỉ lấy sản phẩm có rating
    df_plot = df_plot[df_plot['rating_average'] > 0]

    fig = px.box(
        df_plot, 
        x="price_segment", 
        y="rating_average", 
        title="Phân phối Rating theo Phân khúc Giá",
        color="price_segment",
        points="outliers" # Chỉ hiển thị điểm ngoại lai (đỡ rối)
    )
    
    fig.update_layout(
        xaxis_title="Phân khúc Giá",
        yaxis_title="Rating Trung bình",
        showlegend=False # Ẩn chú giải vì màu đã rõ theo trục X
    )
    
    return fig

# --- PHÂN TÍCH DANH MỤC ---

# Top categories by sales
def plot_category_sales_revenue_dual_axis(df: pd.DataFrame, top_n=10):
    """
    Biểu đồ cột kép: plot_category_sales_revenue_dual_axis
    - Trục Y bên trái: Doanh thu
    - Trục Y bên phải: Số lượng bán
    - X: Category (Top N theo số lượng bán)
    """
    import plotly.graph_objects as go

    df_plot = df.copy()
    df_plot["revenue"] = df_plot["price"] * df_plot["quantity_sold_value"]

    # Gom nhóm theo category
    category_stats = (
        df_plot.groupby("category_name")
        .agg({
            "quantity_sold_value": "sum",
            "revenue": "sum"
        })
        .sort_values("quantity_sold_value", ascending=False)
        .head(top_n)
        .reset_index()
    )

    categories = category_stats["category_name"]
    sales = category_stats["quantity_sold_value"]
    revenue = category_stats["revenue"]

    # Compute gradient colors
    revenue_colors = px.colors.sample_colorscale(
        "Blues", 
        revenue / revenue.max()
    )
    sales_colors = px.colors.sample_colorscale(
        "Greens", 
        sales / sales.max()
    )

    fig = go.Figure()

    # ========= BAR 1 — REVENUE (Left Axis) =========
    fig.add_trace(
        go.Bar(
            x=categories,
            y=revenue,
            name="Doanh thu",
            marker=dict(color=revenue_colors),
            yaxis="y1",
            offsetgroup=0,
            text=[f"{v:,.0f}" for v in revenue],
            textposition="outside"
        )
    )

    # ========= BAR 2 — SALES (Right Axis) =========
    fig.add_trace(
        go.Bar(
            x=categories,
            y=sales,
            name="Số lượng bán",
            marker=dict(color=sales_colors),
            yaxis="y2",
            offsetgroup=1,
            text=[f"{v:,.0f}" for v in sales],
            textposition="outside"
        )
    )

    # ========= Layout (Dual Axis) =========
    fig.update_layout(
        title=f"Top {top_n} Danh mục – Doanh thu & Số lượng bán (Dual Axis + Gradient Color)",
        xaxis=dict(title="Danh mục"),

        yaxis=dict(
            title="Doanh thu (VND)",
            # titlefont=dict(color="#1f77b4"),
            tickfont=dict(color="#1f77b4")
        ),

        yaxis2=dict(
            title="Số lượng bán",
            overlaying="y",
            side="right",
            # titlefont=dict(color="#00af3a"),
            tickfont=dict(color="#00af3a")
        ),

        barmode="group",
        bargap=0.25,
        xaxis_tickangle=45,
        legend=dict(title="Chỉ số")
    )

    return fig

# Rating trung bình theo category
def plot_rating_review_bubble_by_category(df: pd.DataFrame, min_reviews=1):
    df_plot = df[df["review_count"] >= min_reviews].copy()

    category_stats = df_plot.groupby("category_name").agg({
        "rating_average": "mean",
        "review_count": "mean",
        "quantity_sold_value": "sum"
    }).reset_index()

    fig = px.scatter(
        category_stats,
        x="rating_average",
        y="review_count",
        size="quantity_sold_value",
        color="category_name",
        title="Rating vs Review Count theo Category",
        hover_data=["category_name"],
        size_max=70
    )

    fig.update_layout(
        xaxis_title="Rating TB",
        yaxis_title="Số review TB (độ tin cậy)"
    )
    return fig

# Discount rate trung bình theo category
def plot_discount_by_category(df: pd.DataFrame):
    """
    Trực quan hóa mức giảm giá trung bình theo danh mục.
    """
    df_plot = df.copy()
    df_plot["discount_rate"] = np.where(
        df_plot["original_price"] > 0,
        (df_plot["original_price"] - df_plot["price"]) / df_plot["original_price"],
        0
    )

    fig = px.box(
        df_plot,
        x="category_name",
        y="discount_rate",
        color="category_name",
        title="Phân phối giảm giá theo danh mục (Boxplot)",
        points="suspectedoutliers"
    )

    fig.update_layout(
        xaxis_tickangle=45,
        yaxis_tickformat=".0%",
        showlegend=False
    )
    return fig

# Category heatmap
def plot_category_heatmap(df: pd.DataFrame):
    """
    Tạo heatmap cho các metric theo từng danh mục:
    - Rating trung bình
    - Tổng số lượng bán
    - Tỷ lệ giảm giá trung bình
    - Doanh thu
    """
    df_plot = df.copy()

    # Tính discount_rate & revenue
    df_plot["discount_rate"] = np.where(
        df_plot["original_price"] > 0,
        (df_plot["original_price"] - df_plot["price"]) / df_plot["original_price"],
        0
    )
    df_plot["revenue"] = df_plot["price"] * df_plot["quantity_sold_value"]

    # Tính theo category
    category_stats = df_plot.groupby("category_name").agg({
        "rating_average": "mean",
        "quantity_sold_value": "sum",
        "discount_rate": "mean",
        "revenue": "sum"
    }).reset_index()

    category_stats.rename(columns={
        "rating_average": "Rating TB",
        "quantity_sold_value": "Tổng bán",
        "discount_rate": "Giảm giá TB",
        "revenue": "Doanh thu"
    }, inplace=True)

    # Chuẩn hóa scale cho heatmap (Z-score theo cột)
    numeric_cols = ["Rating TB", "Tổng bán", "Giảm giá TB", "Doanh thu"]

    category_norm = category_stats.copy()
    category_norm[numeric_cols] = category_norm[numeric_cols].apply(
        lambda x: (x - x.mean()) / x.std()
    )

    fig = px.imshow(
        category_norm[numeric_cols],
        labels=dict(color="Z-score"),
        x=numeric_cols,
        y=category_norm["category_name"],
        color_continuous_scale="RdBu",
        aspect="auto",
        title="Heatmap: Hiệu suất theo Danh mục (Rating – Doanh số – Giảm giá – Doanh thu)"
    )

    return fig

# --- PHÂN TÍCH NGƯỜI BÁN ---

# Top sellers by sales
def plot_top_sellers(df: pd.DataFrame, top_n=10):
    """
    Trực quan hóa Top N Seller theo tổng số lượng bán.
    """
    """
    Top seller theo số lượng sản phẩm bán ra (không có sales → dùng count).
    """
    seller_counts = (
        df.groupby(["shop_id", "shop_name"])["product_id"]
        .nunique()
        .reset_index(name="product_count")
        .sort_values("product_count", ascending=False)
        .head(top_n)
    )

    fig = px.pie(
        seller_counts,
        names="shop_name",
        values="product_count",
        hole=0.4,
        title=f"Top {top_n} Seller – Marktet Share Donut"
    )

    return fig

# Seller price-level score
def plot_seller_price_level(df, top_n=15):
    """
    Biểu đồ định vị Seller theo:
    - Trục X: Số lượng đầu sách (product_count)
    - Trục Y: Giá trung bình (avg_price)
    """
    df_plot = df.copy()

    # 1. Tính số lượng đầu sách mỗi seller
    seller_counts = (
        df_plot.groupby(["shop_id", "shop_name"])["product_id"]
        .nunique()
        .reset_index(name="product_count")
    )

    # 2. Tính giá trung bình mỗi seller
    seller_avg_price = (
        df_plot.groupby(["shop_id", "shop_name"])["price"]
        .mean()
        .reset_index(name="avg_price")
    )

    # 3. Merge hai bảng lại
    seller_stats = seller_counts.merge(
        seller_avg_price, on=["shop_id", "shop_name"]
    )

    # 4. Lấy Top N theo số lượng đầu sách
    seller_stats = seller_stats.sort_values("product_count", ascending=False).head(top_n)

    # 5. Vẽ scatter plot
    fig = px.scatter(
        seller_stats,
        x="product_count",
        y="avg_price",
        size="product_count",  # size theo số đầu sách (có thể đổi sang avg_price)
        color="avg_price",
        color_continuous_scale="Viridis",
        hover_name="shop_name",
        hover_data={
            "product_count": True,
            "avg_price": True,
            "shop_id": True
        },
        size_max=50,
        title="Định vị Seller: Số lượng đầu sách vs Giá trung bình",
    )

    fig.update_layout(
        xaxis_title="Số lượng đầu sách (product_count)",
        yaxis_title="Giá trung bình (VND)",
    )
    return fig

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans
import numpy as np

def create_topics(df, n_clusters=6, top_k=5):
    """
    Dùng TF-IDF + KMeans để tạo topic tự động từ product_name.
    Đồng thời tạo topic_label từ top keywords của mỗi topic.
    Trả về dataframe có cột 'topic' và 'topic_label'.
    """
    df_plot = df.copy()
    texts = df_plot["product_name"].astype(str)

    # TF-IDF
    vectorizer = TfidfVectorizer(
        stop_words="english",
        max_features=5000,
        ngram_range=(1, 2)
    )
    X = vectorizer.fit_transform(texts)

    # KMeans clustering
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init="auto")
    df_plot["topic"] = kmeans.fit_predict(X)

    # Lấy keyword top-k cho từng topic
    feature_names = np.array(vectorizer.get_feature_names_out())
    topic_labels = {}

    for topic_id in range(n_clusters):
        mask = kmeans.labels_ == topic_id
        center = kmeans.cluster_centers_[topic_id]
        top_indices = center.argsort()[-top_k:][::-1]
        keywords = ", ".join(feature_names[top_indices])
        topic_labels[topic_id] = f"Topic {topic_id}: {keywords}"

    df_plot["topic_label"] = df_plot["topic"].map(topic_labels)

    return df_plot, topic_labels

from wordcloud import WordCloud
from PIL import Image

def plot_topic_wordclouds(df_topics):
    """
    Tạo wordcloud cho từng topic, dựa trên product_name.
    Trả về dict {topic_label: image}
    """
    VI_STOPWORDS = {
        'sách', 'bìa', 'mềm', 'cứng', 'tập', 'bộ', 'và', 'của', 'là', 'có', 'cuốn', 'truyện',
        'tranh', 'cho', 'bé', 'tác', 'giả', 'combo', 'trọn', 'phần', 'đặc', 'biệt', 'tái', 'bản',
        'lẻ', 'phát', 'hành', 'tuyển', 'chọn', 'kèm', 'quà', 'tặng', 'gồm', 'in', 'màu', 'nhiều',
        'về', 'cái', 'làm', 'một', 'để', 'các', 'những', 'này', 'đó', 'từ', 'trong', 'với',
        'không', 'khi', 'như', 'thì', 'lại', 'ra', 'vào', 'đây', 'đến', 'người', 'tại', 'cùng',
        'quyển', 'cuốn', 'thế', 'giới', 'việt', 'nam', 'nhật', 'bản'
    }

    images = {}

    for topic_label in df_topics["topic_label"].unique():
        texts = " ".join(df_topics[df_topics["topic_label"] == topic_label]["product_name"])

        wc = WordCloud(
            background_color="white",
            width=800,
            height=500,
            max_words=150,
            stopwords=VI_STOPWORDS,
            collocations=True
        ).generate(texts)

        img = wc.to_image()
        images[topic_label] = img

    return images

def plot_topic_distribution_by_shop(df_topics, top_n_shops=10):
    """
    Heatmap phân bố chủ đề (topic) theo từng shop.
    """
    df_plot = df_topics.copy()

    # Lấy top seller theo số lượng sản phẩm
    top_sellers = (
        df_plot.groupby("shop_name")["product_id"]
        .nunique()
        .sort_values(ascending=False)
        .head(top_n_shops)
        .index
    )

    df_plot = df_plot[df_plot["shop_name"].isin(top_sellers)]

    pivot = (
        df_plot.groupby(["shop_name", "topic_label"])["product_id"]
        .count()
        .reset_index()
        .pivot(index="shop_name", columns="topic_label", values="product_id")
        .fillna(0)
    )

    pivot.columns = [col.split(":")[0] for col in pivot.columns]  # Lấy phần "Topic X"

    fig = px.imshow(
        pivot,
        text_auto=True,
        color_continuous_scale="Blues",
        title="Heatmap: Phân bố Topic giữa các Shop",
        aspect="auto"
    )

    fig.update_layout(
        xaxis_title="Topic",
        yaxis_title="Shop",
        xaxis={'side': 'bottom'}
    )

    return fig

def plot_topic_stacked_by_shop(df_topics, top_n_shops=10):
    df_plot = df_topics.copy()

    seller_counts = (
        df_plot.groupby("shop_name")["product_id"]
        .nunique()
        .sort_values(ascending=False)
        .head(top_n_shops)
        .index
    )
    df_plot = df_plot[df_plot["shop_name"].isin(seller_counts)]

    agg = (
        df_plot.groupby(["shop_name", "topic_label"])["product_id"]
        .count()
        .reset_index()
    )

    fig = px.bar(
        agg,
        x="shop_name",
        y="product_id",
        color="topic_label",
        title="Biểu đồ phân bố Topic theo Seller (Stacked Bar)"
    )

    fig.update_layout(
        xaxis_title="Seller",
        yaxis_title="Số lượng sách theo Topic",
        xaxis_tickangle=45
    )

    return fig

# ===========================
# --- PHÂN TÍCH REVIEWS ---
# ===========================

def plot_reviews_rating_distribution(df_reviews: pd.DataFrame):
    """
    Biểu đồ histogram phân phối rating từ reviews data.
    Hiển thị số lượng reviews theo từng mức sao (1-5).
    """
    df_plot = df_reviews.copy()
    
    # Tính toán thống kê
    avg_rating = df_plot['rating'].mean()
    total_reviews = len(df_plot)
    
    # Đếm số reviews theo rating
    rating_counts = df_plot['rating'].value_counts().sort_index()
    
    # Tạo màu gradient đẹp
    colors = ['#FF6B6B', '#FFA07A', '#FFD93D', '#6BCB77', '#4D96FF']
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=rating_counts.index,
        y=rating_counts.values,
        marker_color=colors,
        text=rating_counts.values,
        textposition='outside',
        texttemplate='%{text:,}',
        hovertemplate='<b>%{x} sao</b><br>Số reviews: %{y:,}<extra></extra>'
    ))
    
    fig.update_layout(
        title=f'Phân phối Rating từ Reviews (Tổng: {total_reviews:,} | TB: {avg_rating:.2f}⭐)',
        xaxis_title='Số sao đánh giá',
        yaxis_title='Số lượng reviews',
        xaxis=dict(tickvals=[1, 2, 3, 4, 5], ticktext=['1⭐', '2⭐', '3⭐', '4⭐', '5⭐']),
        showlegend=False,
        bargap=0.2
    )
    
    # Thêm đường trung bình
    fig.add_vline(x=avg_rating, line_dash="dash", line_color="red",
                  annotation_text=f"TB: {avg_rating:.2f}")
    
    return fig

def plot_reviews_timeline(df_reviews: pd.DataFrame):
    """
    Biểu đồ số lượng reviews theo thời gian (created_date).
    Hiển thị xu hướng reviews theo ngày/tháng.
    """
    df_plot = df_reviews.copy()
    
    # Chuyển đổi sang datetime
    if 'created_date' in df_plot.columns:
        df_plot['date'] = pd.to_datetime(df_plot['created_date']).dt.date
    elif 'created_at' in df_plot.columns:
        df_plot['date'] = pd.to_datetime(df_plot['created_at'], unit='s').dt.date
    else:
        return None
    
    # Đếm reviews theo ngày
    daily_reviews = df_plot.groupby('date').size().reset_index(name='count')
    daily_reviews['date'] = pd.to_datetime(daily_reviews['date'])
    
    # Tính đường trung bình động (7 ngày)
    daily_reviews['ma_7'] = daily_reviews['count'].rolling(7, min_periods=1).mean()
    
    fig = go.Figure()
    
    # Bar chart cho số reviews hàng ngày
    fig.add_trace(go.Bar(
        x=daily_reviews['date'],
        y=daily_reviews['count'],
        name='Số reviews/ngày',
        marker_color='rgba(99, 102, 241, 0.6)'
    ))
    
    # Line chart cho đường MA
    fig.add_trace(go.Scatter(
        x=daily_reviews['date'],
        y=daily_reviews['ma_7'],
        name='Trung bình 7 ngày',
        line=dict(color='#FF6B9D', width=2)
    ))
    
    fig.update_layout(
        title='Xu hướng Reviews theo Thời gian',
        xaxis_title='Ngày',
        yaxis_title='Số lượng reviews',
        hovermode='x unified',
        legend=dict(orientation='h', yanchor='bottom', y=1.02)
    )
    
    return fig

def plot_reviews_by_category(df_reviews: pd.DataFrame, df_products: pd.DataFrame):
    """
    Biểu đồ so sánh rating trung bình theo danh mục.
    Kết hợp reviews với products để lấy category.
    """
    # Merge reviews với products để lấy category
    df_merged = df_reviews.merge(
        df_products[['id', 'category_name']], 
        left_on='product_id', 
        right_on='id', 
        how='left'
    )
    
    # Tính rating trung bình và số reviews theo category
    category_stats = df_merged.groupby('category_name').agg({
        'rating': ['mean', 'count']
    }).round(2)
    category_stats.columns = ['avg_rating', 'review_count']
    category_stats = category_stats.reset_index()
    category_stats = category_stats.sort_values('avg_rating', ascending=True)
    
    # Tạo màu dựa trên rating
    colors = px.colors.sample_colorscale(
        'RdYlGn', 
        (category_stats['avg_rating'] - category_stats['avg_rating'].min()) / 
        (category_stats['avg_rating'].max() - category_stats['avg_rating'].min())
    )
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=category_stats['avg_rating'],
        y=category_stats['category_name'],
        orientation='h',
        marker_color=colors,
        text=[f"{r:.2f}⭐ ({c:,})" for r, c in zip(category_stats['avg_rating'], category_stats['review_count'])],
        textposition='outside',
        hovertemplate='<b>%{y}</b><br>Rating TB: %{x:.2f}<br>Số reviews: %{customdata:,}<extra></extra>',
        customdata=category_stats['review_count']
    ))
    
    fig.update_layout(
        title='Rating Trung bình theo Danh mục (từ Reviews thực tế)',
        xaxis_title='Rating trung bình',
        yaxis_title='Danh mục',
        xaxis=dict(range=[0, 5.5]),
        height=max(400, len(category_stats) * 30)
    )
    
    # Thêm đường trung bình tổng
    overall_avg = df_reviews['rating'].mean()
    fig.add_vline(x=overall_avg, line_dash="dash", line_color="red",
                  annotation_text=f"TB tổng: {overall_avg:.2f}")
    
    return fig

def plot_review_length_analysis(df_reviews: pd.DataFrame):
    """
    Phân tích mối quan hệ giữa độ dài review (content) và rating.
    """
    df_plot = df_reviews.copy()
    
    # Tính độ dài content
    df_plot['content_length'] = df_plot['content'].fillna('').str.len()
    
    # Lọc bỏ reviews không có content
    df_plot = df_plot[df_plot['content_length'] > 0]
    
    # Lọc outliers (giữ 99%)
    length_cap = df_plot['content_length'].quantile(0.99)
    df_plot = df_plot[df_plot['content_length'] <= length_cap]
    
    # Tính trung bình độ dài theo rating
    avg_length_by_rating = df_plot.groupby('rating')['content_length'].mean().round(0)
    
    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=("Độ dài Review theo Rating", "Trung bình độ dài content theo Rating")
    )
    
    # Scatter plot
    fig.add_trace(
        go.Scatter(
            x=df_plot['rating'],
            y=df_plot['content_length'],
            mode='markers',
            marker=dict(
                color=df_plot['rating'],
                colorscale='RdYlGn',
                opacity=0.4,
                size=5
            ),
            name='Reviews'
        ),
        row=1, col=1
    )
    
    # Bar chart trung bình
    fig.add_trace(
        go.Bar(
            x=avg_length_by_rating.index,
            y=avg_length_by_rating.values,
            marker_color=['#FF6B6B', '#FFA07A', '#FFD93D', '#6BCB77', '#4D96FF'],
            text=[f'{int(v)}' for v in avg_length_by_rating.values],
            textposition='outside',
            name='TB độ dài'
        ),
        row=1, col=2
    )
    
    fig.update_layout(
        title='Phân tích Độ dài Review vs Rating',
        showlegend=False,
        height=400
    )
    
    fig.update_xaxes(title_text="Rating", row=1, col=1)
    fig.update_xaxes(title_text="Rating", tickvals=[1,2,3,4,5], row=1, col=2)
    fig.update_yaxes(title_text="Độ dài content (ký tự)", row=1, col=1)
    fig.update_yaxes(title_text="Độ dài TB (ký tự)", row=1, col=2)
    
    return fig

def get_top_helpful_reviews_html(df_reviews: pd.DataFrame, n=10):
    """
    Trả về bảng HTML Top N reviews có thank_count (hữu ích) cao nhất.
    """
    df_plot = df_reviews.copy()
    
    # Sắp xếp theo thank_count
    top_reviews = df_plot.sort_values('thank_count', ascending=False).head(n)
    
    # Chuẩn bị dữ liệu hiển thị
    display_df = top_reviews[['rating', 'title', 'content', 'thank_count']].copy()
    display_df['rating'] = display_df['rating'].apply(lambda x: '⭐' * int(x))
    display_df['content'] = display_df['content'].fillna('').str[:100] + '...'
    display_df['title'] = display_df['title'].fillna('Không có tiêu đề').str[:50]
    
    display_df.columns = ['Rating', 'Tiêu đề', 'Nội dung', '👍 Hữu ích']
    
    # Tạo HTML table
    html = """
    <style>
        .reviews-table { 
            width: 100%; 
            border-collapse: collapse; 
            font-size: 0.9rem;
            background: white;
            border-radius: 10px;
            overflow: hidden;
        }
        .reviews-table th { 
            background: linear-gradient(135deg, #667eea, #764ba2); 
            color: white; 
            padding: 12px 8px;
            text-align: left;
        }
        .reviews-table td { 
            padding: 10px 8px; 
            border-bottom: 1px solid #eee;
            color: #333;
        }
        .reviews-table tr:hover { background: #f5f5f5; }
        .reviews-table tr:nth-child(-n+3) td { background: rgba(16, 185, 129, 0.1); }
    </style>
    <table class="reviews-table">
        <thead><tr>
    """
    
    for col in display_df.columns:
        html += f"<th>{col}</th>"
    html += "</tr></thead><tbody>"
    
    for _, row in display_df.iterrows():
        html += "<tr>"
        for val in row:
            html += f"<td>{val}</td>"
        html += "</tr>"
    
    html += "</tbody></table>"
    
    return html

def generate_reviews_wordcloud(df_reviews: pd.DataFrame):
    """
    Tạo Word Cloud từ nội dung reviews.
    Trả về PIL Image.
    """
    if 'WordCloud' not in globals():
        print("Lỗi: Thư viện 'wordcloud' chưa được tải.")
        return None
    
    # Gộp tất cả content, bỏ NaN
    texts = df_reviews['content'].dropna().tolist()
    text = " ".join(str(t) for t in texts)
    
    # Làm sạch văn bản
    text = re.sub(r'[^\w\s]', '', text)
    text = re.sub(r'\d+', '', text)
    text = text.lower()
    
    # Stopwords tiếng Việt mở rộng cho reviews
    stopwords = set([
        'sách', 'cuốn', 'mua', 'đọc', 'hay', 'tốt', 'rất', 'được', 'và', 'của', 'là', 'có',
        'cho', 'này', 'với', 'như', 'không', 'khi', 'thì', 'lại', 'ra', 'vào', 'đây', 'đến',
        'người', 'tại', 'cùng', 'nên', 'cũng', 'thấy', 'đã', 'sẽ', 'còn', 'mình', 'bạn',
        'một', 'những', 'các', 'trong', 'về', 'từ', 'đó', 'để', 'làm', 'nào', 'bao',
        'ship', 'giao', 'hàng', 'nhanh', 'đóng', 'gói', 'cẩn', 'thận', 'ok', 'oke',
        'tiki', 'seller', 'shop', 'nhà', 'sàn', 'trang'
    ])
    
    wc = WordCloud(
        stopwords=stopwords,
        background_color="white",
        width=1000,
        height=500,
        max_words=200,
        colormap='viridis',
        collocations=True
    )
    
    wc.generate(text)
    
    return wc.to_image()

def plot_rating_comparison(df_reviews: pd.DataFrame, df_products: pd.DataFrame):
    """
    So sánh rating từ reviews thực tế vs rating trên trang sản phẩm.
    """
    # Tính rating trung bình từ reviews theo product
    review_ratings = df_reviews.groupby('product_id')['rating'].mean().reset_index()
    review_ratings.columns = ['product_id', 'review_avg_rating']
    
    # Merge với products
    df_merged = df_products.merge(review_ratings, left_on='id', right_on='product_id', how='inner')
    
    # Scatter plot
    fig = px.scatter(
        df_merged,
        x='rating_average',
        y='review_avg_rating',
        color='category_name',
        opacity=0.6,
        title='So sánh: Rating sản phẩm vs Rating từ Reviews',
        labels={
            'rating_average': 'Rating trên trang sản phẩm',
            'review_avg_rating': 'Rating TB từ Reviews'
        },
        hover_data=['name']
    )
    
    # Thêm đường y=x (lý tưởng)
    fig.add_trace(go.Scatter(
        x=[0, 5], y=[0, 5],
        mode='lines',
        line=dict(color='red', dash='dash'),
        name='Đường lý tưởng (y=x)'
    ))
    
    fig.update_layout(
        xaxis=dict(range=[0, 5.5]),
        yaxis=dict(range=[0, 5.5])
    )
    
    return fig

def get_reviews_summary_stats(df_reviews: pd.DataFrame):
    """
    Trả về dictionary chứa các thống kê tổng hợp từ reviews.
    """
    stats = {
        'total_reviews': len(df_reviews),
        'unique_products': df_reviews['product_id'].nunique(),
        'avg_rating': df_reviews['rating'].mean(),
        'rating_5_pct': (df_reviews['rating'] == 5).mean() * 100,
        'rating_1_pct': (df_reviews['rating'] == 1).mean() * 100,
        'avg_content_length': df_reviews['content'].fillna('').str.len().mean(),
        'total_helpful': df_reviews['thank_count'].sum()
    }
    return stats


# ===========================
# --- BIỂU ĐỒ REVIEWS BỔ SUNG ---
# ===========================

def plot_reviews_sentiment_donut(df_reviews: pd.DataFrame):
    """
    Biểu đồ Donut phân loại sentiment từ rating.
    Positive (4-5), Neutral (3), Negative (1-2)
    """
    df_plot = df_reviews.copy()
    
    # Phân loại sentiment dựa trên rating
    def classify_sentiment(rating):
        if rating >= 4:
            return 'Tích cực (4-5⭐)'
        elif rating == 3:
            return 'Trung lập (3⭐)'
        else:
            return 'Tiêu cực (1-2⭐)'
    
    df_plot['sentiment'] = df_plot['rating'].apply(classify_sentiment)
    sentiment_counts = df_plot['sentiment'].value_counts()
    
    colors = ['#10B981', '#FFD93D', '#EF4444']  # Green, Yellow, Red
    
    fig = go.Figure(data=[go.Pie(
        labels=sentiment_counts.index,
        values=sentiment_counts.values,
        hole=0.5,
        marker_colors=colors,
        textinfo='percent+label',
        textfont_size=14,
        hovertemplate='<b>%{label}</b><br>Số reviews: %{value:,}<br>Tỷ lệ: %{percent}<extra></extra>'
    )])
    
    # Thêm text ở giữa
    total = len(df_reviews)
    fig.add_annotation(
        text=f"<b>{total:,}</b><br>Reviews",
        x=0.5, y=0.5,
        font_size=16,
        showarrow=False
    )
    
    fig.update_layout(
        title='Phân bố Sentiment từ Reviews',
        showlegend=True,
        legend=dict(orientation='h', yanchor='bottom', y=-0.1)
    )
    
    return fig

def plot_reviews_vs_sales(df_reviews: pd.DataFrame, df_products: pd.DataFrame):
    """
    Biểu đồ scatter: Số reviews vs Doanh số bán.
    Phân tích correlation giữa reviews và sales.
    """
    # Đếm số reviews theo product
    review_counts = df_reviews.groupby('product_id').size().reset_index(name='num_reviews')
    
    # Merge với products
    df_merged = df_products.merge(review_counts, left_on='id', right_on='product_id', how='left')
    df_merged['num_reviews'] = df_merged['num_reviews'].fillna(0)
    
    # Lọc outliers
    sales_cap = df_merged['quantity_sold_value'].quantile(0.99)
    df_plot = df_merged[df_merged['quantity_sold_value'] < sales_cap]
    
    fig = px.scatter(
        df_plot,
        x='num_reviews',
        y='quantity_sold_value',
        color='category_name',
        opacity=0.6,
        trendline='ols',
        trendline_color_override='red',
        title='Tương quan: Số Reviews vs Số lượng Bán',
        labels={
            'num_reviews': 'Số lượng Reviews',
            'quantity_sold_value': 'Số lượng Bán'
        }
    )
    
    fig.update_layout(height=500)
    
    return fig

def plot_discount_impact_on_rating(df_reviews: pd.DataFrame, df_products: pd.DataFrame):
    """
    Biểu đồ phân tích tác động của giảm giá lên rating từ reviews.
    """
    # Tính discount rate cho products
    df_prod = df_products.copy()
    df_prod['discount_rate'] = (df_prod['original_price'] - df_prod['price']) / df_prod['original_price']
    df_prod['discount_rate'] = df_prod['discount_rate'].clip(0, 1)
    
    # Phân loại discount
    def categorize_discount(rate):
        if rate == 0:
            return 'Không giảm'
        elif rate < 0.1:
            return 'Giảm nhẹ (<10%)'
        elif rate < 0.3:
            return 'Giảm TB (10-30%)'
        else:
            return 'Giảm mạnh (>30%)'
    
    df_prod['discount_category'] = df_prod['discount_rate'].apply(categorize_discount)
    
    # Merge với reviews
    df_merged = df_reviews.merge(
        df_prod[['id', 'discount_category']], 
        left_on='product_id', 
        right_on='id', 
        how='left'
    )
    
    # Tính rating trung bình theo discount category
    rating_by_discount = df_merged.groupby('discount_category')['rating'].agg(['mean', 'count']).reset_index()
    rating_by_discount.columns = ['Discount', 'Rating TB', 'Số reviews']
    
    # Sắp xếp
    order = ['Không giảm', 'Giảm nhẹ (<10%)', 'Giảm TB (10-30%)', 'Giảm mạnh (>30%)']
    rating_by_discount['Discount'] = pd.Categorical(rating_by_discount['Discount'], categories=order, ordered=True)
    rating_by_discount = rating_by_discount.sort_values('Discount')
    
    colors = ['#9CA3AF', '#6BCB77', '#FFD93D', '#FF6B6B']
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=rating_by_discount['Discount'],
        y=rating_by_discount['Rating TB'],
        marker_color=colors,
        text=[f"{r:.2f}⭐<br>({c:,} reviews)" for r, c in zip(rating_by_discount['Rating TB'], rating_by_discount['Số reviews'])],
        textposition='outside',
        hovertemplate='<b>%{x}</b><br>Rating TB: %{y:.2f}<extra></extra>'
    ))
    
    fig.update_layout(
        title='Tác động của Giảm giá lên Rating Reviews',
        xaxis_title='Mức độ Giảm giá',
        yaxis_title='Rating Trung bình',
        yaxis=dict(range=[0, 5.5])
    )
    
    return fig

def plot_reviews_monthly_trend(df_reviews: pd.DataFrame):
    """
    Biểu đồ xu hướng reviews theo tháng (nếu có dữ liệu thời gian).
    """
    df_plot = df_reviews.copy()
    
    # Thử parse created_at hoặc created_date
    if 'created_at' in df_plot.columns:
        df_plot['month'] = pd.to_datetime(df_plot['created_at'], unit='s').dt.to_period('M').astype(str)
    elif 'created_date' in df_plot.columns:
        df_plot['month'] = pd.to_datetime(df_plot['created_date']).dt.to_period('M').astype(str)
    else:
        return None
    
    # Đếm theo tháng và rating
    monthly_data = df_plot.groupby(['month', 'rating']).size().reset_index(name='count')
    
    fig = px.bar(
        monthly_data,
        x='month',
        y='count',
        color='rating',
        title='Xu hướng Reviews theo Tháng',
        labels={'month': 'Tháng', 'count': 'Số Reviews', 'rating': 'Rating'},
        color_continuous_scale='RdYlGn'
    )
    
    fig.update_layout(xaxis_tickangle=45)
    
    return fig

def plot_reviews_rating_pie(df_reviews: pd.DataFrame):
    """
    Biểu đồ tròn đơn giản phân bố rating 1-5 sao.
    """
    rating_counts = df_reviews['rating'].value_counts().sort_index()
    
    colors = ['#EF4444', '#F97316', '#EAB308', '#22C55E', '#10B981']
    labels = ['1 sao', '2 sao', '3 sao', '4 sao', '5 sao']
    
    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=rating_counts.values,
        marker_colors=colors,
        textinfo='percent+value',
        textfont_size=12,
        hole=0.3
    )])
    
    fig.update_layout(
        title='Phân bố Rating Reviews (1-5 sao)',
        showlegend=True
    )
    
    return fig
