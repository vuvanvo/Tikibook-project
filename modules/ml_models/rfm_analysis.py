"""
RFM Analysis Module for TikiAnalysis
=====================================

Phân khúc sản phẩm/khách hàng dựa trên:
- R (Recency): Sản phẩm mới/cũ - thời gian cập nhật gần đây
- F (Frequency): Tần suất bán - số lượng bán được  
- M (Monetary): Giá trị tiền - doanh thu trung bình

Kết quả: Phân loại thành các nhóm Champions, Loyal, At Risk, Lost, etc.
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
import warnings
warnings.filterwarnings('ignore')


class RFMAnalysis:
    """
    RFM Analysis để phân khúc sản phẩm/khách hàng
    
    Phương pháp:
    1. Tính điểm R, F, M từ 1-5 cho mỗi sản phẩm
    2. Phân loại dựa trên tổ hợp điểm RFM
    3. Đưa ra chiến lược cho từng phân khúc
    """
    
    def __init__(self):
        self.rfm_data = None
        self.segment_labels = None
        self.is_fitted = False
        
        # Định nghĩa phân khúc RFM
        self.segment_definitions = {
            'Champions': {'pattern': lambda r, f, m: r >= 4 and f >= 4 and m >= 4,
                         'strategy': 'Giữ chân, Upsell sản phẩm cao cấp',
                         'color': '#10B981'},
            'Loyal': {'pattern': lambda r, f, m: f >= 4 and m >= 3,
                     'strategy': 'Tăng giá trị đơn hàng, Cross-sell',
                     'color': '#6366F1'},
            'Potential': {'pattern': lambda r, f, m: r >= 4 and f >= 2 and m >= 2,
                         'strategy': 'Nurture thành Loyal, Khuyến mãi đặc biệt',
                         'color': '#8B5CF6'},
            'At Risk': {'pattern': lambda r, f, m: r <= 2 and f >= 3,
                       'strategy': 'Kích hoạt lại, Giảm giá sốc',
                       'color': '#F59E0B'},
            'Hibernating': {'pattern': lambda r, f, m: r <= 2 and f <= 2,
                           'strategy': 'Cân nhắc loại bỏ hoặc khuyến mãi mạnh',
                           'color': '#EF4444'},
            'New': {'pattern': lambda r, f, m: r >= 4 and f <= 2,
                   'strategy': 'Chào mừng, Khuyến khích mua thêm',
                   'color': '#06B6D4'},
            'Others': {'pattern': lambda r, f, m: True,
                      'strategy': 'Phân tích thêm để đưa ra chiến lược',
                      'color': '#9CA3AF'}
        }
    
    def calculate_rfm_scores(self, df):
        """
        Tính điểm RFM cho từng sản phẩm
        
        Parameters:
        -----------
        df : DataFrame
            DataFrame chứa dữ liệu sản phẩm
            
        Returns:
        --------
        DataFrame với các cột R_Score, F_Score, M_Score, RFM_Score
        """
        rfm_df = df.copy()
        
        # === RECENCY (R) ===
        # Dựa trên rating_average (sản phẩm được đánh giá cao = "mới" hơn về mặt popularity)
        if 'rating_average' in rfm_df.columns:
            rfm_df['R_Value'] = rfm_df['rating_average']
        else:
            rfm_df['R_Value'] = 3.5  # Default
            
        # === FREQUENCY (F) ===
        # Dựa trên quantity_sold_value (số lượng bán)
        if 'quantity_sold_value' in rfm_df.columns:
            rfm_df['F_Value'] = rfm_df['quantity_sold_value']
        else:
            rfm_df['F_Value'] = 100  # Default
            
        # === MONETARY (M) ===
        # Dựa trên price * quantity_sold = doanh thu
        if 'price' in rfm_df.columns and 'quantity_sold_value' in rfm_df.columns:
            rfm_df['M_Value'] = rfm_df['price'] * rfm_df['quantity_sold_value']
        elif 'price' in rfm_df.columns:
            rfm_df['M_Value'] = rfm_df['price']
        else:
            rfm_df['M_Value'] = 100000  # Default
        
        # Chuyển đổi sang điểm 1-5 bằng quantile
        rfm_df['R_Score'] = pd.qcut(rfm_df['R_Value'].rank(method='first'), q=5, labels=[1, 2, 3, 4, 5]).astype(int)
        rfm_df['F_Score'] = pd.qcut(rfm_df['F_Value'].rank(method='first'), q=5, labels=[1, 2, 3, 4, 5]).astype(int)
        rfm_df['M_Score'] = pd.qcut(rfm_df['M_Value'].rank(method='first'), q=5, labels=[1, 2, 3, 4, 5]).astype(int)
        
        # Tổng điểm RFM
        rfm_df['RFM_Score'] = rfm_df['R_Score'] + rfm_df['F_Score'] + rfm_df['M_Score']
        rfm_df['RFM_String'] = rfm_df['R_Score'].astype(str) + rfm_df['F_Score'].astype(str) + rfm_df['M_Score'].astype(str)
        
        return rfm_df
    
    def assign_segments(self, rfm_df):
        """
        Phân loại sản phẩm vào các phân khúc dựa trên điểm RFM
        """
        def get_segment(row):
            r, f, m = row['R_Score'], row['F_Score'], row['M_Score']
            
            for segment_name, segment_info in self.segment_definitions.items():
                if segment_name != 'Others' and segment_info['pattern'](r, f, m):
                    return segment_name
            return 'Others'
        
        rfm_df['Segment'] = rfm_df.apply(get_segment, axis=1)
        return rfm_df
    
    def fit_transform(self, df):
        """
        Thực hiện phân tích RFM đầy đủ
        
        Parameters:
        -----------
        df : DataFrame
            DataFrame gốc
            
        Returns:
        --------
        DataFrame với đầy đủ thông tin RFM và phân khúc
        """
        # Tính điểm RFM
        rfm_df = self.calculate_rfm_scores(df)
        
        # Phân loại phân khúc
        rfm_df = self.assign_segments(rfm_df)
        
        self.rfm_data = rfm_df
        self.is_fitted = True
        
        return rfm_df
    
    def get_segment_summary(self):
        """
        Lấy thống kê tổng hợp cho từng phân khúc
        """
        if not self.is_fitted:
            raise ValueError("Chưa thực hiện fit_transform(). Hãy gọi fit_transform() trước.")
        
        summary = self.rfm_data.groupby('Segment').agg({
            'R_Score': 'mean',
            'F_Score': 'mean', 
            'M_Score': 'mean',
            'RFM_Score': 'mean',
            'M_Value': ['mean', 'sum', 'count']
        }).round(2)
        
        summary.columns = ['Avg_R', 'Avg_F', 'Avg_M', 'Avg_RFM', 'Avg_Revenue', 'Total_Revenue', 'Count']
        summary['Percentage'] = (summary['Count'] / summary['Count'].sum() * 100).round(1)
        
        # Thêm chiến lược
        summary['Strategy'] = summary.index.map(
            lambda x: self.segment_definitions.get(x, {}).get('strategy', 'N/A')
        )
        
        return summary.sort_values('Count', ascending=False)
    
    def get_segment_colors(self):
        """Lấy màu sắc cho từng phân khúc"""
        return {name: info['color'] for name, info in self.segment_definitions.items()}
    
    def get_segment_distribution(self):
        """Lấy phân phối phân khúc"""
        if not self.is_fitted:
            return {}
        
        dist = self.rfm_data['Segment'].value_counts()
        return dist.to_dict()
    
    def get_rfm_statistics(self):
        """Lấy thống kê RFM tổng quan"""
        if not self.is_fitted:
            return {}
        
        stats = {
            'total_products': len(self.rfm_data),
            'avg_rfm_score': self.rfm_data['RFM_Score'].mean(),
            'champions_count': len(self.rfm_data[self.rfm_data['Segment'] == 'Champions']),
            'at_risk_count': len(self.rfm_data[self.rfm_data['Segment'] == 'At Risk']),
            'total_revenue': self.rfm_data['M_Value'].sum()
        }
        return stats
