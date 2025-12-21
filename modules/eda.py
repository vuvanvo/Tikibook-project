import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import re
from wordcloud import WordCloud
# import underthesea # Commented out if not strictly used to avoid dependency issues, enable if needed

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
            background-color: #90CAF9;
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
            style = "font-weight: bold; font-size: 1.2m; color: #1565C0;"
        elif stt == 2:
            style = "font-weight: bold; color: #1565C0;"
        elif stt == 3:
            style = "color: #1565C0;"
            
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
    Trả về một chuỗi HTML của bảng Top N sản phẩm bán chạy nhất.
    """
    top_selling = df.sort_values(by="quantity_sold_value", ascending=False).head(n)
    cols_to_show = ['name', 'quantity_sold_value', 'price', 'rating_average']
    
    # Reset index để đảm bảo STT bắt đầu từ 0
    df_processed = top_selling[cols_to_show].reset_index(drop=True) 
    
    headers = ["STT", "Tên sách", "SL bán", "Giá bán", "Rating"]
    
    return _format_top_table_to_html(df_processed, headers)

# --- Bảng Top Sản phẩm được đánh giá cao ---
def get_top_rated_products_html(df: pd.DataFrame, n=10, min_reviews=20):
    """
    Trả về một chuỗi HTML của bảng Top N sản phẩm rating cao nhất.
    """
    df_filtered = df[df['review_count'] >= min_reviews].copy()
    
    # Sắp xếp theo rating, sau đó là review_count
    top_rated = df_filtered.sort_values(
        by=["rating_average", "review_count"], 
        ascending=[False, False]
    ).head(n)
    
    # Tạo cột rating text
    top_rated['rating_text'] = top_rated['rating_average'].apply(lambda x: f"{x:.1f}")
    
    cols_to_show = ['name', 'rating_text','review_count'] 
    
    # Reset index
    df_processed = top_rated[cols_to_show].reset_index(drop=True) 

    headers = ["STT", "Tên sách", "Điểm Rating", "Số lượt review"] 
    
    return _format_top_table_to_html(df_processed, headers)

# ===========================
# --- PHÂN TÍCH GIÁ ---
# ===========================

# --- Histogram phân phối giá bán và giá gốc  ---
def plot_price_distributions_side_by_side(df: pd.DataFrame):
    """
    Tạo 2 biểu đồ histogram (price và original_price) đặt cạnh nhau.
    """
    # Lọc outliers (98th percentile)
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
    counts_price, bins_price = np.histogram(df_filtered['price'], bins=50)
    bin_centers_price = (bins_price[:-1] + bins_price[1:]) / 2
    
    colors_price = ["#63C4F1"] * len(counts_price)
    max_idx_price = np.argmax(counts_price)
    colors_price[max_idx_price] = "#3670A0" # Màu xanh nổi bật
    
    fig.add_trace(
        go.Bar(x=bin_centers_price, y=counts_price, marker_color=colors_price, name="Giá bán"),
        row=1, col=1
    )
    # Add mean line
    mean_orig_price = df_filtered['original_price'].mean()
    fig.add_vline(x=mean_orig_price, line_dash="dash", line_color="#1565C0",
                    annotation_text=f"TB: {mean_orig_price:,.0f}đ", row=1, col=2)
    
    # --- Biểu đồ 2: Giá Gốc ---
    counts_orig, bins_orig = np.histogram(df_filtered['original_price'], bins=50)
    bin_centers_orig = (bins_orig[:-1] + bins_orig[1:]) / 2
    
    colors_orig = ["#90CAF9"] * len(counts_orig)
    max_idx_orig = np.argmax(counts_orig)
    colors_orig[max_idx_orig] = '#1E88E5' # Màu xanh đậm nổi bật
    
    fig.add_trace(
        go.Bar(x=bin_centers_orig, y=counts_orig, marker_color=colors_orig, name="Giá gốc"),
        row=1, col=2
    )
    
    fig.update_layout(
        showlegend=False,
        height=450,
        hovermode='x unified',
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#2c3e50')
    )
    fig.update_xaxes(title_text="Giá (VND)", row=1, col=1, tickformat=',.0f')
    fig.update_xaxes(title_text="Giá gốc (VND)", row=1, col=2, tickformat=',.0f')
    fig.update_yaxes(title_text="Số lượng sản phẩm", row=1, col=1)
    
    # Add mean lines
    mean_price = df_filtered['price'].mean()
    fig.add_vline(x=mean_price, line_dash="dash", line_color="#1565C0", 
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
    
    # Lọc các giá trị vô lý
    df_plot = df_plot[(df_plot['discount_rate'] >= 0) & (df_plot['discount_rate'] <= 1)]
    
    fig = px.histogram(
        df_plot, 
        x="discount_rate", 
        nbins=20,
        labels={"discount_rate": "Tỷ lệ Chiết khấu", "count": "Số lượng sản phẩm"},
        color_discrete_sequence=['#42A5F5']
    )
    
    fig.update_traces(
        marker=dict(
            color='#42A5F5',
            line=dict(color='#1E88E5', width=1.2),
            opacity=0.8
        ),
        hovertemplate="<b>Tỷ lệ giảm giá:</b> %{x:.1%}<br>" +
                      "<b>Số sản phẩm:</b> %{y}<br>" +
                      "<extra></extra>"
    )
    
    fig.update_layout(
        xaxis_title="Tỷ lệ Chiết khấu",
        yaxis_title="Số lượng sản phẩm",
        xaxis_tickformat='.0%',
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(
            showgrid=True,
            gridcolor='rgba(128,128,128,0.2)',
            showline=True,
            linecolor='#34495e'
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor='rgba(128,128,128,0.2)',
            showline=True,
            linecolor='#34495e'
        ),
        font=dict(color='#2c3e50'),
        height=400
    )
    
    max_discount = df_plot['discount_rate'].mode().iloc[0] if not df_plot['discount_rate'].mode().empty else 0
    
    try:
        if hasattr(fig.data[0], 'y') and fig.data[0].y is not None:
            max_y = max(fig.data[0].y) if len(fig.data[0].y) > 0 else 100
        else:
            max_y = len(df_plot) / 20 
            
        fig.add_annotation(
            x=max_discount,
            y=max_y * 0.9,
            text=f"Peak: {max_discount:.0%}",
            showarrow=True,
            arrowhead=2,
            arrowcolor='#1565C0',
            bgcolor='#E3F2FD',
            bordercolor='#1565C0',
            font=dict(color='#1565C0', size=12)
        )
    except (AttributeError, IndexError, TypeError):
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
        connector={"line":{"color":"lightgray"}},
        decreasing={"marker":{"color":"#EF5350"}},
        increasing={"marker":{"color":"#42A5F5"}},
        totals={"marker":{"color":"#1E88E5"}}
    ))

    fig.update_layout(
        xaxis_title="Phân khúc giá",
        yaxis_title="Số lượng bán",
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#2c3e50')
    )
    return fig

# --- Trực quan hóa Rating theo Phân khúc giá ---
def plot_segment_rating_bar(df: pd.DataFrame):
    df_plot = df[df['rating_average'] > 0].copy()
    bins, labels = _get_price_segment_labels()
    
    df_plot['price_segment'] = pd.cut(df_plot['price'], bins=bins, labels=labels, right=False)

    segment_rating = df_plot.groupby('price_segment', observed=True)['rating_average'].mean().reset_index()

    fig = px.bar(
        segment_rating,
        x='price_segment',
        y='rating_average',
        text_auto='.2f',
        color_discrete_sequence=['#64B5F6']
    )
    
    min_rating = segment_rating['rating_average'].min()
    max_rating = segment_rating['rating_average'].max()
    fig.update_layout(
        xaxis_title="Phân khúc giá",
        yaxis_title="Rating Trung bình (1-5)",
        yaxis_range=[min_rating - 0.1, max_rating + 0.1],
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#2c3e50')
    )
    return fig

# ===================================
# --- PHÂN TÍCH RATING ---
# ===================================
def plot_rating_distribution(df: pd.DataFrame):
    """
    Tạo biểu đồ histogram thể hiện phân phối của rating_average.
    """
    df_rated = df[df['rating_average'] > 0].copy()
    
    counts, bins = np.histogram(df_rated['rating_average'], bins=20)
    bin_centers = (bins[:-1] + bins[1:]) / 2
    
    colors = ['#90CAF9'] * len(counts)
    max_idx = np.argmax(counts)
    colors[max_idx] = '#1E88E5' # Màu đậm nổi bật
    
    fig = go.Figure(data=[
        go.Bar(x=bin_centers, y=counts, marker_color=colors)
    ])
    
    fig.update_layout(
        xaxis_title="Điểm Rating (1-5)",
        yaxis_title="Số lượng sản phẩm",
        height=400,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        hovermode='closest',
        font=dict(color='#2c3e50')
    )
    
    median_rating = df_rated['rating_average'].median()
    mean_rating = df_rated['rating_average'].mean()
    fig.add_vline(x=median_rating, line_dash="solid", line_color="#0D47A1", line_width=2,
                  annotation_text=f"Median: {median_rating:.2f}")
    fig.add_vline(x=mean_rating, line_dash="dash", line_color="#42A5F5", line_width=2,
                  annotation_text=f"Mean: {mean_rating:.2f}")
    
    return fig

# ==========================
# --- PHÂN TÍCH DOANH SỐ ---
# ==========================

def plot_discount_vs_revenue_scatter(df: pd.DataFrame):
    df_plot = df.copy()
    
    df_plot['discount_rate'] = np.where(
        df_plot['original_price'] > 0, 
        (df_plot['original_price'] - df_plot['price']) / df_plot['original_price'], 
        0
    )
    
    df_plot['revenue'] = df_plot['price'] * df_plot['quantity_sold_value']
    
    df_plot = df_plot[(df_plot['discount_rate'] >= 0) & (df_plot['discount_rate'] <= 1)]
    revenue_cap = df_plot['revenue'].quantile(0.99)
    df_plot = df_plot[df_plot['revenue'] < revenue_cap]
    
    fig = px.scatter(
        df_plot,
        x="discount_rate",
        y="revenue",
        trendline="ols", 
        opacity=0.5,
        hover_data=['name', 'revenue'],
        trendline_color_override="#D32F2F"
    )
    
    fig.update_layout(
        xaxis_title="Tỷ lệ Chiết khấu",
        yaxis_title="Doanh thu (VND)",
        xaxis_tickformat='.0%',
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#2c3e50')
    )
    fig.update_traces(marker=dict(color='#42A5F5'))
    return fig

def plot_discount_vs_sales_by_category(df: pd.DataFrame):
    """
    Tạo Scatter plot (facet) giữa Giảm giá và Số lượng bán, phân theo Danh mục.
    """
    df_plot = df.copy()

    df_plot['discount_rate'] = np.where(
        df_plot['original_price'] > 0,
        (df_plot['original_price'] - df_plot['price']) / df_plot['original_price'],
        0
    )

    top_categories = df_plot['category_name'].value_counts().nlargest(5).index
    
    df_plot['category_plot'] = np.where(
        df_plot['category_name'].isin(top_categories),
        df_plot['category_name'],
        'Danh mục khác'
    )

    sales_cap = df_plot['quantity_sold_value'].quantile(0.99)
    df_plot = df_plot[df_plot['quantity_sold_value'] < sales_cap]
    df_plot = df_plot[(df_plot['discount_rate'] >= 0) & (df_plot['discount_rate'] <= 1)]

    fig = px.scatter(
        df_plot,
        x="discount_rate",
        y="quantity_sold_value",
        color="category_plot",      
        facet_col="category_plot",    
        facet_col_wrap=3,           
        trendline="ols",            
        trendline_color_override="grey",
        hover_data=['name', 'category_name'],
        opacity=0.3
    )
    
    fig.update_layout(
        xaxis_title="Tỷ lệ Chiết khấu",
        yaxis_title="Số lượng bán",
        xaxis_tickformat='.0%',
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#2c3e50'),
        showlegend=False
    )
    
    fig.for_each_annotation(lambda a: a.update(text=a.text.split("=")[-1]))
    
    return fig

def plot_score_vs_sales_comparison(df: pd.DataFrame):
    """
    So sánh tương quan giữa (Rating vs Sales) và (Product Score vs Sales).
    """
    df_plot = df[df['review_count'] > 0].copy() 
    
    C = df_plot['rating_average'].mean()
    m = df_plot['review_count'].quantile(0.90) 
    
    R = df_plot['rating_average']
    v = df_plot['review_count']
    
    df_plot['product_score'] = (v / (v + m) * R) + (m / (v + m) * C)
    
    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=(
            "Rating Gốc vs Số lượng bán",
            "Điểm Uy tín (Score) vs Số lượng bán"
        )
    )
    
    fig.add_trace(
        go.Scatter(
            x=df_plot['rating_average'], 
            y=df_plot['quantity_sold_value'], 
            mode='markers',
            marker=dict(opacity=0.5, color='#42A5F5')
        ),
        row=1, col=1
    )
    
    fig.add_trace(
        go.Scatter(
            x=df_plot['product_score'], 
            y=df_plot['quantity_sold_value'], 
            mode='markers',
            marker=dict(opacity=0.5, color='#1E88E5')
        ),
        row=1, col=2
    )
    
    fig.update_layout(
        height=500,
        showlegend=False,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#2c3e50')
    )
    fig.update_xaxes(title_text="Rating Gốc (1-5)", row=1, col=1)
    fig.update_xaxes(title_text="Điểm Uy tín (đã chuẩn hóa)", row=1, col=2)
    fig.update_yaxes(title_text="Số lượng bán (Log Scale)", type="log")
    
    return fig

# --- 3. Trực quan hóa theo Nhóm ---
def plot_price_vs_category_histogram(df: pd.DataFrame):
    """
    Phân tích chiến lược định giá so với Trung bình của Danh mục.
    """
    df_plot = df.copy()
    
    df_plot['category_avg_price'] = df_plot.groupby('category_id')['price'].transform('mean')
    df_plot['price_vs_category'] = df_plot['price'] - df_plot['category_avg_price']
    
    low = df_plot['price_vs_category'].quantile(0.01)
    high = df_plot['price_vs_category'].quantile(0.99)
    df_plot = df_plot[(df_plot['price_vs_category'] > low) & (df_plot['price_vs_category'] < high)]
    
    fig = px.histogram(
        df_plot,
        x='price_vs_category',
        nbins=50,
        labels={
            "price_vs_category": "Chênh lệch Giá", 
            "count": "Số lượng sản phẩm"
        },
        color_discrete_sequence=['#29B6F6']
    )
    
    fig.update_traces(
        marker=dict(
            color='#29B6F6',
            line=dict(color='#039BE5', width=1.2),
            opacity=0.8
        ),
        hovertemplate="<b>Chênh lệch giá:</b> %{x:,.0f}đ<br>" +
                      "<b>Số sản phẩm:</b> %{y}<br>" +
                      "<extra></extra>"
    )
    
    fig.add_vline(
        x=0, 
        line_dash="dash", 
        line_color="#E53935",
        line_width=3,
        annotation_text="Giá TB Danh mục",
        annotation_position="top",
        annotation=dict(
            font=dict(size=12, color='#E53935', family="Inter"),
            bgcolor='rgba(229, 57, 53, 0.1)',
            bordercolor='#E53935',
            borderwidth=1
        )
    )
    
    fig.update_layout(
        xaxis_title="Chênh lệch Giá",
        yaxis_title="Số lượng sản phẩm",
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(
            showgrid=True,
            gridcolor='rgba(128,128,128,0.2)',
            showline=True,
            linecolor='#34495e',
            tickformat=',.0f'
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor='rgba(128,128,128,0.2)',
            showline=True,
            linecolor='#34495e'
        ),
        font=dict(color='#2c3e50'),
        height=400
    )
    
    return fig
    
def plot_price_vs_category_histogram_bar(df: pd.DataFrame):
    df_plot = df.copy()
    
    df_plot['category_avg_price'] = df_plot.groupby('category_id')['price'].transform('mean')
    df_plot['price_vs_category_diff'] = df_plot['price'] - df_plot['category_avg_price']
    
    def set_strategy_group(diff):
        threshold = 5000 
        if diff < -threshold:
            return "1. Định giá thấp (Rẻ hơn TB)"
        elif diff > threshold:
            return "3. Định giá cao (Đắt hơn TB)"
        else:
            return "2. Quanh giá TB"
            
    df_plot['strategy_group'] = df_plot['price_vs_category_diff'].apply(set_strategy_group)
    
    strategy_counts = df_plot['strategy_group'].value_counts().reset_index()
    strategy_counts.columns = ['strategy_group', 'product_count']
    
    fig = px.bar(
        strategy_counts,
        x='strategy_group',
        y='product_count',
        text_auto=True
    )
    
    fig.update_layout(
        xaxis_title="Loại chiến lược định giá",
        yaxis_title="Số lượng sản phẩm",
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#2c3e50')
    )
    fig.update_traces(marker_color=["#42A5F5", "#90CAF9", "#1E88E5"])
    
    return fig

# --- 4. Ma trận Tương quan ---

def plot_correlation_heatmap(df: pd.DataFrame):
    df_corr = df.copy()
    
    df_corr['discount_rate'] = np.where(
        df_corr['original_price'] > 0, 
        (df_corr['original_price'] - df_corr['price']) / df_corr['original_price'], 
        0
    )
    
    cols_to_corr = {
        'price': 'Giá bán',
        'rating_average': 'Rating',
        'review_count': 'Lượt review',
        'quantity_sold_value': 'Số lượng bán',
        'discount_rate': 'Tỷ lệ giảm giá'
    }
    
    df_corr_final = df_corr[cols_to_corr.keys()].rename(columns=cols_to_corr)
    
    corr_matrix = df_corr_final.corr()
    mask = np.triu(np.ones_like(corr_matrix, dtype=bool), k=1) 
    corr_matrix_masked = corr_matrix.where(~mask) 
    
    fig = px.imshow(
        corr_matrix_masked, 
        text_auto=True, 
        aspect="auto",
        color_continuous_scale='Blues',
        zmin=-1, 
        zmax=1
    )
    
    fig.update_layout(
        xaxis_title=None,
        yaxis_title=None,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#2c3e50')
    )
    return fig

# --- Word Cloud ---

def generate_product_wordcloud(df: pd.DataFrame):
    """
    Tạo Word Cloud từ tên sản phẩm.
    """
    if 'WordCloud' not in globals():
        return None

    text = " ".join(name for name in df.name if name and isinstance(name, str))
    
    text = re.sub(r'[^\w\s]', '', text) 
    text = re.sub(r'\d+', '', text)      
    text = text.lower()                
    
    stopwords = set([
        'sách', 'bìa', 'mềm', 'cứng', 'tập', 'bộ', 'và', 'của', 'là', 'có', 'cuốn', 'truyện',
        'tranh', 'cho', 'bé', 'tác', 'giả', 'combo', 'trọn', 'phần', 'đặc', 'biệt', 'tái', 'bản',
        'lẻ', 'phát', 'hành', 'tuyển', 'chọn', 'kèm', 'quà', 'tặng', 'gồm', 'in', 'màu', 'nhiều',
        'về', 'cái', 'làm', 'một', 'để', 'các', 'những', 'này', 'đó', 'từ', 'trong', 'với',
        'không', 'khi', 'như', 'thì', 'lại', 'ra', 'vào', 'đây', 'đến', 'người', 'tại', 'cùng',
        'quyển', 'cuốn', 'thế', 'giới', 'việt', 'nam', 'nhật', 'bản'
    ])

    wc = WordCloud(
        stopwords=stopwords, 
        background_color="white",
        collocations=True, 
        font_path= None,
        colormap='Blues'
    )
    
    wc.generate(text)
    
    return wc.to_image() 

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
        text_auto='.3s',
        labels={'revenue': 'Doanh thu (VND)', 'name': 'Tên sách'}
    )
    fig.update_layout(
        yaxis=dict(autorange="reversed"),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#2c3e50')
    )
    fig.update_traces(marker_color='#42A5F5')
    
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
        color='revenue',
        color_continuous_scale='Blues'
    )
    fig.update_layout(
        margin = dict(t=50, l=25, r=25, b=25),
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color="#d9d9d9")
    )
    return fig

def plot_price_elasticity_by_category(df: pd.DataFrame, min_products=30):
    """
    Tính và vẽ biểu đồ Độ co giãn của cầu theo giá.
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
        if e < -1: return "Co giãn mạnh"
        elif e > 0: return "Bất thường"
        else: return "Ít co giãn"
        
    df_elasticity['type'] = df_elasticity['elasticity'].apply(classify_elasticity)
    
    fig = px.bar(
        df_elasticity,
        x='elasticity',
        y='category',
        orientation='h',
        color='type',
        labels={'elasticity': 'Hệ số co giãn', 'category': 'Danh mục'},
        hover_data=['num_products'],
        color_discrete_map={
            "Co giãn mạnh": "#1E88E5",
            "Ít co giãn": "#90CAF9",
            "Bất thường": "#EF5350"
        }
    )
    
    fig.add_vline(x=-1, line_dash="dash", line_color="red", annotation_text="Ngưỡng (-1)")
    fig.add_vline(x=0, line_color="black")
    
    fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#2c3e50')
    )
    
    return fig

# --- PHÂN TÍCH RATING (Bubble Chart) ---

def plot_rating_vs_review_heatmap(df: pd.DataFrame):
    df_plot = df[df["review_count"] > 0].copy()

    fig = px.scatter(
        df_plot,
        x="rating_average",
        y="category_name",
        size="review_count",
        size_max=40,
        color_discrete_sequence=['#42A5F5']
    )

    fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#2c3e50')
    )

    fig.update_xaxes(
        range=[4,5.2],
        title_text="Rating trung bình (4 - 5)"
    )

    return fig

def plot_review_rate_histogram(df: pd.DataFrame):
    df_plot = df.copy()
    
    df_plot = df_plot[df_plot['quantity_sold_value'] > 0]
    df_plot['review_rate'] = df_plot['review_count'] / df_plot['quantity_sold_value']
    df_plot = df_plot[(df_plot['review_rate'] <= 1) & (df_plot['review_rate'] > 0)]
    
    avg_rate = df_plot['review_rate'].mean()
    
    fig = px.histogram(
        df_plot, 
        x="review_rate", 
        nbins=50, 
        labels={'review_rate': 'Tỷ lệ Review (Review / Sold)'},
        color_discrete_sequence=['#90CAF9']
    )
    
    fig.add_vline(x=avg_rate, line_dash="dash", line_color="#1565C0", 
                  annotation_text=f"TB: {avg_rate:.1%}")
    
    fig.update_layout(
        xaxis_tickformat='.0%',
        yaxis_title="Số lượng sản phẩm",
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#2c3e50')
    )
    return fig

# --- PHÂN TÍCH DANH MỤC ---

def plot_category_sales_revenue_dual_axis(df: pd.DataFrame, top_n=10):
    """
    Biểu đồ cột kép: Doanh thu và Số lượng bán theo Danh mục.
    """
    df_plot = df.copy()
    df_plot["revenue"] = df_plot["price"] * df_plot["quantity_sold_value"]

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

    fig = go.Figure()

    # ========= BAR 1 — REVENUE (Left Axis) =========
    fig.add_trace(
        go.Bar(
            x=categories,
            y=revenue,
            name="Doanh thu",
            marker=dict(color='#1E88E5'),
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
            marker=dict(color='#90CAF9'),
            yaxis="y2",
            offsetgroup=1,
            text=[f"{v:,.0f}" for v in sales],
            textposition="outside"
        )
    )

    # ========= Layout (Dual Axis) =========
    fig.update_layout(
        title=dict(
            text=f"Top {top_n} danh mục về doanh thu và số lượng bán",
            x=0.5,                # căn giữa
            xanchor="center",
            font=dict(
                size=22,
                color="#1E88E5"    # xanh dương
            )
        ),
        yaxis=dict(
            title="Doanh thu (VND)",
            tickfont=dict(color="#1E88E5")
        ),
        yaxis2=dict(
            title="Số lượng bán",
            overlaying="y",
            side="right",
            tickfont=dict(color="#64B5F6")
        ),
        barmode="group",
        bargap=0.25,
        xaxis_tickangle=45,
        legend=dict(
            orientation="h",     # legend nằm ngang
            x=0.5,               # căn giữa theo trục X
            xanchor="center",
            y=-0.5,             # đẩy xuống dưới biểu đồ
            yanchor="top"
        ),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#2c3e50')
    )

    return fig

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
        hover_data=["category_name"],
        size_max=70,
        color_continuous_scale='ice'
    )

    fig.update_layout(
        xaxis_title="Rating TB",
        yaxis_title="Số review TB",
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#2c3e50'),
        showlegend=False,
        title=dict(
            text="Rating và luợt review trung bình theo danh mục",
            x=0.5,                # căn giữa
            xanchor="center",
            font=dict(
                size=22,
                color="#1E88E5"    # xanh dương
            )
        )
    )
    return fig

def plot_discount_by_category(df: pd.DataFrame):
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
        points="suspectedoutliers",
    )

    fig.update_layout(
        title=dict(
            text="Phân phối giảm giá theo danh mục",
            x=0.5,                # căn giữa
            xanchor="center",
            font=dict(
                size=22,
                color="#1E88E5"    # xanh dương
            )
        ),
        xaxis_tickangle=45,
        yaxis_tickformat=".0%",
        showlegend=False,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#2c3e50'),
        xaxis_title=None,
        yaxis_title="Tỷ lệ giảm giá",
    )
    return fig

def plot_category_heatmap(df: pd.DataFrame):
    """
    Tạo heatmap cho các metric theo từng danh mục.
    """
    df_plot = df.copy()

    df_plot["discount_rate"] = np.where(
        df_plot["original_price"] > 0,
        (df_plot["original_price"] - df_plot["price"]) / df_plot["original_price"],
        0
    )
    df_plot["revenue"] = df_plot["price"] * df_plot["quantity_sold_value"]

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
        color_continuous_scale="Blues",
        aspect="auto"
    )

    fig.update_layout(
        title=dict(
            text="Heatmap: Hiệu suất theo Danh mục",
            x=0.5,                # căn giữa
            xanchor="center",
            font=dict(
                size=22,
                color="#1E88E5"    # xanh dương
            )
        ),
        xaxis_title=None,
        yaxis_title=None,
        xaxis={'side': 'bottom'},
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#2c3e50')
    )

    return fig

# --- PHÂN TÍCH NGƯỜI BÁN ---

def plot_top_sellers(df: pd.DataFrame, top_n=10):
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
        color_discrete_sequence=px.colors.sequential.Blues_r
    )
    
    fig.update_layout(
        title=dict(
            text=f"Top {top_n} Seller – Market Share",
            x=0.5,                # căn giữa
            xanchor="center",
            font=dict(
                size=22,
                color="#1E88E5"    # xanh dương
            )
        ),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#2c3e50')
    )

    return fig

def plot_seller_price_level(df, top_n=15):
    df_plot = df.copy()

    seller_counts = (
        df_plot.groupby(["shop_id", "shop_name"])["product_id"]
        .nunique()
        .reset_index(name="product_count")
    )

    seller_avg_price = (
        df_plot.groupby(["shop_id", "shop_name"])["price"]
        .mean()
        .reset_index(name="avg_price")
    )

    seller_stats = seller_counts.merge(
        seller_avg_price, on=["shop_id", "shop_name"]
    )

    seller_stats = seller_stats.sort_values("product_count", ascending=False).head(top_n)

    fig = px.scatter(
        seller_stats,
        x="product_count",
        y="avg_price",
        size="product_count", 
        color="avg_price",
        color_continuous_scale="ice",
        hover_name="shop_name",
        size_max=50,
    )

    fig.update_layout(
        title=dict(
            text="Định vị seller: Số lượng đầu sách và giá trung bình",
            x=0.5,                # căn giữa
            xanchor="center",
            font=dict(
                size=22,
                color="#1E88E5"    # xanh dương
            )
        ),
        xaxis_title="Số lượng đầu sách",
        yaxis_title="Giá trung bình (VND)",
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#2c3e50')
    )
    return fig

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans

def create_topics(df, n_clusters=6, top_k=5):
    """
    Dùng TF-IDF + KMeans để tạo topic tự động từ product_name.
    """
    df_plot = df.copy()
    texts = df_plot["product_name"].astype(str)

    vectorizer = TfidfVectorizer(
        stop_words="english",
        max_features=5000,
        ngram_range=(1, 2)
    )
    X = vectorizer.fit_transform(texts)

    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init="auto")
    df_plot["topic"] = kmeans.fit_predict(X)

    feature_names = np.array(vectorizer.get_feature_names_out())
    topic_labels = {}

    for topic_id in range(n_clusters):
        center = kmeans.cluster_centers_[topic_id]
        top_indices = center.argsort()[-top_k:][::-1]
        keywords = ", ".join(feature_names[top_indices])
        topic_labels[topic_id] = f"Topic {topic_id}: {keywords}"

    df_plot["topic_label"] = df_plot["topic"].map(topic_labels)

    return df_plot, topic_labels

def plot_topic_wordclouds(df_topics):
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
            collocations=True,
            colormap="Blues"
        ).generate(texts)

        img = wc.to_image()
        images[topic_label] = img

    return images

def plot_topic_distribution_by_shop(df_topics, top_n_shops=10):
    df_plot = df_topics.copy()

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

    pivot.columns = [col.split(":")[0] for col in pivot.columns]

    fig = px.imshow(
        pivot,
        text_auto=True,
        color_continuous_scale="Blues",
        aspect="auto"
    )

    fig.update_layout(
        title=dict(
            text="Heatmap: Phân bố topic giữa các Shop",
            x=0.5,                # căn giữa
            xanchor="center",
            font=dict(
                size=22,
                color="#1E88E5"    # xanh dương
            )
        ),
        xaxis_title=None,
        yaxis_title=None,
        xaxis={'side': 'bottom'},
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#2c3e50')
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
        color="topic_label"
    )

    fig.update_layout(
        title=dict(
            text="Biểu đồ phân bố topic theo seller",
            x=0.5,                # căn giữa
            xanchor="center",
            font=dict(
                size=22,
                color="#1E88E5"    # xanh dương
            )
        ),
        xaxis_title=None,
        yaxis_title="Số lượng sách",
        xaxis_tickangle=45,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#2c3e50')
    )

    return fig

# ===========================
# --- PHÂN TÍCH REVIEWS ---
# ===========================

def plot_reviews_rating_distribution(df_reviews: pd.DataFrame):
    df_plot = df_reviews.copy()
    
    avg_rating = df_plot['rating'].mean()
    total_reviews = len(df_plot)
    
    rating_counts = df_plot['rating'].value_counts().sort_index()
    
    colors = ['#EF9A9A', '#FFCC80', '#FFF59D', '#A5D6A7', '#90CAF9']
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=rating_counts.index,
        y=rating_counts.values,
        marker_color=colors,
        text=rating_counts.values,
        textposition='outside',
        texttemplate='%{text:,}',
    ))
    
    fig.update_layout(
        title=f'Phân phối Rating từ Reviews (Tổng: {total_reviews:,} | TB: {avg_rating:.2f})',
        xaxis_title='Số sao đánh giá',
        yaxis_title='Số lượng reviews',
        xaxis=dict(tickvals=[1, 2, 3, 4, 5], ticktext=['1', '2', '3', '4', '5']),
        showlegend=False,
        bargap=0.2,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#2c3e50')
    )
    
    fig.add_vline(x=avg_rating, line_dash="dash", line_color="red",
                  annotation_text=f"TB: {avg_rating:.2f}")
    
    return fig

def plot_reviews_timeline(df_reviews: pd.DataFrame):
    df_plot = df_reviews.copy()
    
    if 'created_date' in df_plot.columns:
        df_plot['date'] = pd.to_datetime(df_plot['created_date']).dt.date
    elif 'created_at' in df_plot.columns:
        df_plot['date'] = pd.to_datetime(df_plot['created_at'], unit='s').dt.date
    else:
        return None
    
    daily_reviews = df_plot.groupby('date').size().reset_index(name='count')
    daily_reviews['date'] = pd.to_datetime(daily_reviews['date'])
    
    daily_reviews['ma_7'] = daily_reviews['count'].rolling(7, min_periods=1).mean()
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=daily_reviews['date'],
        y=daily_reviews['count'],
        name='Số reviews/ngày',
        marker_color='rgba(66, 165, 245, 0.6)'
    ))
    
    fig.add_trace(go.Scatter(
        x=daily_reviews['date'],
        y=daily_reviews['ma_7'],
        name='Trung bình 7 ngày',
        line=dict(color='#1E88E5', width=2)
    ))
    
    fig.update_layout(
        title='Xu hướng Reviews theo Thời gian',
        xaxis_title='Ngày',
        yaxis_title='Số lượng reviews',
        hovermode='x unified',
        legend=dict(orientation='h', yanchor='bottom', y=1.02),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#2c3e50')
    )
    
    return fig

def plot_reviews_by_category(df_reviews: pd.DataFrame, df_products: pd.DataFrame):
    df_merged = df_reviews.merge(
        df_products[['id', 'category_name']], 
        left_on='product_id', 
        right_on='id', 
        how='left'
    )
    
    category_stats = df_merged.groupby('category_name').agg({
        'rating': ['mean', 'count']
    }).round(2)
    category_stats.columns = ['avg_rating', 'review_count']
    category_stats = category_stats.reset_index()
    category_stats = category_stats.sort_values('avg_rating', ascending=True)
    
    colors = px.colors.sample_colorscale(
        'Blues', 
        (category_stats['avg_rating'] - category_stats['avg_rating'].min()) / 
        (category_stats['avg_rating'].max() - category_stats['avg_rating'].min())
    )
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=category_stats['avg_rating'],
        y=category_stats['category_name'],
        orientation='h',
        marker_color=colors,
        text=[f"{r:.2f} ({c:,})" for r, c in zip(category_stats['avg_rating'], category_stats['review_count'])],
        textposition='outside',
        customdata=category_stats['review_count']
    ))
    
    fig.update_layout(
        title=dict(
            text="Rating trung bình theo danh mục từ reviews",
            x=0.5,                # căn giữa
            xanchor="center",
            font=dict(
                size=22,
                color="#1E88E5"    # xanh dương
            )
        ),
        xaxis_title='Rating trung bình',
        yaxis_title='Danh mục',
        xaxis=dict(range=[0, 5.5]),
        height=max(400, len(category_stats) * 30),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#2c3e50')
    )
    
    overall_avg = df_reviews['rating'].mean()
    fig.add_vline(x=overall_avg, line_dash="dash", line_color="red",
                  annotation_text=f"TB tổng: {overall_avg:.2f}")
    
    return fig

def plot_review_length_analysis(df_reviews: pd.DataFrame):
    df_plot = df_reviews.copy()
    
    df_plot['content_length'] = df_plot['content'].fillna('').str.len()
    
    df_plot = df_plot[df_plot['content_length'] > 0]
    length_cap = df_plot['content_length'].quantile(0.99)
    df_plot = df_plot[df_plot['content_length'] <= length_cap]
    
    avg_length_by_rating = df_plot.groupby('rating')['content_length'].mean().round(0)
    
    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=("Độ dài Review theo Rating", "Trung bình độ dài content theo Rating")
    )
    
    # Scatter plot
    fig.add_trace(
        go.Violin(
            x=df_plot['rating'],
            y=df_plot['content_length'],
            box_visible=True,
            meanline_visible=True,
            fillcolor='#90CAF9',
            opacity=0.7,
            name='Phân phối độ dài'
        ),
        row=1, col=1
        )
    
    # Bar chart trung bình
    fig.add_trace(
        go.Bar(
            x=avg_length_by_rating.index,
            y=avg_length_by_rating.values,
            marker_color=['#90CAF9', '#64B5F6', '#42A5F5', '#1E88E5', '#1565C0'],
            text=[f'{int(v)}' for v in avg_length_by_rating.values],
            textposition='outside',
            name='TB độ dài'
        ),
        row=1, col=2
    )
    
    fig.update_layout(
        title=dict(
            text="Phân tích độ dài reviews theo Rating",
            x=0.5,                # căn giữa
            xanchor="center",
            font=dict(
                size=22,
                color="#1E88E5"    # xanh dương
            )
        ),
        showlegend=False,
        height=500,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#2c3e50')
    )
    
    fig.update_xaxes(title_text="Rating", row=1, col=1)
    fig.update_xaxes(title_text="Rating", tickvals=[1,2,3,4,5], row=1, col=2)
    fig.update_yaxes(title_text="Độ dài content", row=1, col=1)
    fig.update_yaxes(title_text="Độ dài TB", row=1, col=2)
    
    return fig

def get_top_helpful_reviews_html(df_reviews: pd.DataFrame, n=10):
    df_plot = df_reviews.copy()
    # Safety checks
    if 'thank_count' not in df_plot.columns:
        return "<p>Không có dữ liệu lượt cảm ơn.</p>"

    for col in ['title', 'content']:
        if col not in df_plot.columns:
            df_plot[col] = ''

    df_plot['thank_count'] = df_plot['thank_count'].fillna(0)

    top_reviews = df_plot.sort_values('thank_count', ascending=False).head(n)

    display_df = top_reviews[['rating', 'title', 'content', 'thank_count']].copy()
    display_df['rating'] = display_df['rating'].apply(lambda x: f"{x}/5")
    display_df['content'] = display_df['content'].fillna('').str[:100] + '...'
    display_df['title'] = display_df['title'].fillna('Không có tiêu đề').str[:50]

    display_df.columns = ['Rating', 'Tiêu đề', 'Nội dung', 'Hữu ích']
    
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
            background: #42A5F5; 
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
    if 'WordCloud' not in globals():
        return None
    
    texts = df_reviews['content'].dropna().tolist()
    text = " ".join(str(t) for t in texts)
    
    text = re.sub(r'[^\w\s]', '', text)
    text = re.sub(r'\d+', '', text)
    text = text.lower()
    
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
        colormap='Blues',
        collocations=True
    )
    
    wc.generate(text)
    
    return wc.to_image()

def plot_rating_comparison(df_reviews: pd.DataFrame, df_products: pd.DataFrame):
    review_ratings = df_reviews.groupby('product_id')['rating'].mean().reset_index()
    review_ratings.columns = ['product_id', 'review_avg_rating']
    
    df_merged = df_products.merge(review_ratings, left_on='id', right_on='product_id', how='inner')
    
    fig = px.scatter(
        df_merged,
        x='rating_average',
        y='review_avg_rating',
        color='category_name',
        opacity=0.6,
        labels={
            'rating_average': 'Rating trên trang sản phẩm',
            'review_avg_rating': 'Rating TB từ Reviews'
        },
        hover_data=['name']
    )
    
    fig.add_trace(go.Scatter(
        x=[0, 5], y=[0, 5],
        mode='lines',
        line=dict(color='red', dash='dash'),
        name='Đường lý tưởng (y=x)'
    ))
    
    fig.update_layout(
        title=dict(
            text="So sánh rating sản phẩm và rating từ reviews",
            x=0.5,                # căn giữa
            xanchor="center",
            font=dict(
                size=22,
                color="#1E88E5"    # xanh dương
            )
        ),
        xaxis=dict(range=[0, 5.5]),
        yaxis=dict(range=[0, 5.5]),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#2c3e50')
    )
    
    return fig

# ===========================
# --- BIỂU ĐỒ REVIEWS BỔ SUNG ---
# ===========================

def plot_reviews_sentiment_donut(df_reviews: pd.DataFrame):
    df_plot = df_reviews.copy()
    
    def classify_sentiment(rating):
        if rating >= 4:
            return 'Tích cực'
        elif rating == 3:
            return 'Trung lập'
        else:
            return 'Tiêu cực'
    
    df_plot['sentiment'] = df_plot['rating'].apply(classify_sentiment)
    sentiment_counts = df_plot['sentiment'].value_counts()
    
    colors = ['#1976D2','#42A5F5', '#64B5F6'] # Blue, Light Blue, Lighter Blue
    
    fig = go.Figure(data=[go.Pie(
        labels=sentiment_counts.index,
        values=sentiment_counts.values,
        hole=0.5,
        marker_colors=colors,
        textinfo='percent+label',
        textfont_size=14,
        hovertemplate='<b>%{label}</b><br>Số reviews: %{value:,}<br>Tỷ lệ: %{percent}<extra></extra>'
    )])
    
    total = len(df_reviews)
    fig.add_annotation(
        text=f"<b>{total:,}</b><br>Reviews",
        x=0.5, y=0.5,
        font_size=16,
        showarrow=False
    )
    
    fig.update_layout(
        showlegend=False,
        legend=dict(orientation='h', yanchor='bottom', y=-0.1),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#2c3e50')
    )
    
    return fig

def plot_reviews_vs_sales(df_reviews: pd.DataFrame, df_products: pd.DataFrame):
    review_counts = df_reviews.groupby('product_id').size().reset_index(name='num_reviews')
    
    df_merged = df_products.merge(
        review_counts, left_on='id', right_on='product_id', how='left'
    )
    df_merged['num_reviews'] = df_merged['num_reviews'].fillna(0)
    
    sales_cap = df_merged['quantity_sold_value'].quantile(0.99)
    df_plot = df_merged[df_merged['quantity_sold_value'] < sales_cap]
    
    fig = px.scatter(
        df_plot,
        x='num_reviews',
        y='quantity_sold_value',
        color='category_name',
        opacity=0.65,
        trendline='ols',
        color_discrete_sequence=px.colors.sequential.Blues,
        labels={
            'num_reviews': 'Số lượng Reviews',
            'quantity_sold_value': 'Số lượng Bán'
        }
    )
    
    # Đổi màu trendline sang xanh đậm
    fig.update_traces(
        selector=dict(mode='lines'),
        line=dict(color='#0D47A1', width=3)
    )
    
    fig.update_layout(
        height=500,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#1E3A5F'),
        legend_title_text='Danh mục'
    )
    
    return fig


def plot_discount_impact_on_rating(df_reviews: pd.DataFrame, df_products: pd.DataFrame):
    df_prod = df_products.copy()
    df_prod['discount_rate'] = (df_prod['original_price'] - df_prod['price']) / df_prod['original_price']
    df_prod['discount_rate'] = df_prod['discount_rate'].clip(0, 1)
    
    def categorize_discount(rate):
        if rate == 0:
            return 'Không giảm'
        elif rate < 0.1:
            return 'Giảm nhẹ'
        elif rate < 0.3:
            return 'Giảm TB'
        else:
            return 'Giảm mạnh'
    
    df_prod['discount_category'] = df_prod['discount_rate'].apply(categorize_discount)
    
    df_merged = df_reviews.merge(
        df_prod[['id', 'discount_category']], 
        left_on='product_id', 
        right_on='id', 
        how='left'
    )
    
    rating_by_discount = df_merged.groupby('discount_category')['rating'].agg(['mean', 'count']).reset_index()
    rating_by_discount.columns = ['Discount', 'Rating TB', 'Số reviews']
    
    order = ['Không giảm', 'Giảm nhẹ', 'Giảm TB', 'Giảm mạnh']
    rating_by_discount['Discount'] = pd.Categorical(rating_by_discount['Discount'], categories=order, ordered=True)
    rating_by_discount = rating_by_discount.sort_values('Discount')
    
    colors = ['#1976D2','#42A5F5', '#64B5F6', '#90CAF9']
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=rating_by_discount['Discount'],
        y=rating_by_discount['Rating TB'],
        marker_color=colors,
        text=[f"{r:.2f} ({c:,} reviews)" for r, c in zip(rating_by_discount['Rating TB'], rating_by_discount['Số reviews'])],
        textposition='outside',
        hovertemplate='<b>%{x}</b><br>Rating TB: %{y:.2f}<extra></extra>'
    ))
    
    fig.update_layout(
        xaxis_title='Mức độ Giảm giá',
        yaxis_title='Rating Trung bình',
        yaxis=dict(range=[0, 5.5]),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#2c3e50')
    )
    
    return fig

def plot_reviews_rating_pie(df_reviews: pd.DataFrame):
    rating_counts = df_reviews['rating'].value_counts().sort_index()
    
    colors = ['#1565C0','#1976D2','#42A5F5', '#64B5F6', '#90CAF9']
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
        showlegend=True,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#2c3e50')
    )
    
    return fig
