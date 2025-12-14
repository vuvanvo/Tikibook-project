import pandas as pd
import os

# Tên tệp đầu vào và đầu ra
input_file = 'data/raw/raw_products_data.csv'
# Chúng ta sẽ lưu tệp đã làm sạch vào thư mục làm việc hiện tại
# vì môi trường này không hỗ trợ cấu trúc thư mục '../'
output_file = 'data/processed/clean_products_data.csv'

try:
    # Đọc dữ liệu
    df = pd.read_csv(input_file)
    print(f"Đã tải thành công tệp '{input_file}'.")
    print(f"Số hàng ban đầu: {len(df)}")
    print("Thông tin dữ liệu ban đầu:")
    df.info()
    print("/n" + "="*30 + "/n")

    # 1. Bỏ các cột không cần thiết theo yêu cầu
    cols_to_drop = [
        'crawl_date',
        'discount',
        'discount_rate',
        'quantity_sold_text',
        'thumbnail_url',
        'brand_name'
    ]
    
    # Lọc ra các cột thực sự tồn tại trong DataFrame để tránh lỗi
    existing_cols_to_drop = [col for col in cols_to_drop if col in df.columns]
    
    df_cleaned = df.drop(columns=existing_cols_to_drop)
    print(f"Đã bỏ các cột: {existing_cols_to_drop}")

    # 2. Xử lý missing value
    
    # Đối với các cột số liệu (rating, review, quantity_sold),
    # giá trị thiếu (NaN) có thể hiểu là 0 (chưa có review, chưa bán được)
    cols_to_fill_zero = ['rating_average', 'review_count', 'quantity_sold_value']
    
    existing_cols_to_fill = [col for col in cols_to_fill_zero if col in df_cleaned.columns]
    
    for col in existing_cols_to_fill:
        df_cleaned[col] = df_cleaned[col].fillna(0)
        
    print(f"Đã điền giá trị 0 cho các cột: {existing_cols_to_fill}")

    # Đối với các cột quan trọng khác (như id, name, price),
    # nếu thiếu dữ liệu thì hàng đó không có nhiều giá trị.
    # Chúng ta sẽ loại bỏ các hàng bị thiếu giá trị ở các cột này.
    critical_cols = ['id', 'name', 'price', 'original_price', 'seller_id']
    
    existing_critical_cols = [col for col in critical_cols if col in df_cleaned.columns]
    
    if existing_critical_cols:
        initial_rows = len(df_cleaned)
        df_cleaned = df_cleaned.dropna(subset=existing_critical_cols)
        rows_dropped = initial_rows - len(df_cleaned)
        print(f"Đã bỏ {rows_dropped} hàng do thiếu giá trị ở các cột quan trọng: {existing_critical_cols}")

    # 3. Lưu tệp đã làm sạch
    df_cleaned.to_csv(output_file, index=False)
    
    print("/n" + "="*30 + "/n")
    print(f"Đã làm sạch dữ liệu và lưu thành công vào tệp: '{output_file}'")
    print(f"Số hàng cuối cùng: {len(df_cleaned)}")
    print("Thông tin dữ liệu đã làm sạch:")
    df_cleaned.info()
    print("5 hàng đầu tiên của dữ liệu đã làm sạch:")
    print(df_cleaned.head())

except FileNotFoundError:
    print(f"Lỗi: Không tìm thấy tệp '{input_file}'.")
except Exception as e:
    print(f"Đã xảy ra lỗi: {e}")
