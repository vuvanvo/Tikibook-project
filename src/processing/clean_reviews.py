import pandas as pd
import os

# Tên tệp đầu vào và đầu ra
input_file = 'data/raw/raw_reviews_data.csv'
# Sửa tên tệp đầu ra cho đúng với nội dung (reviews)
# và lưu vào thư mục làm việc hiện tại
output_file = 'data/processed/clean_reviews_data.csv' 

try:
    # Đọc dữ liệu
    df = pd.read_csv(input_file)
    print(f"Đã tải thành công tệp '{input_file}'.")
    print(f"Số hàng ban đầu: {len(df)}")
    print("Thông tin dữ liệu ban đầu:")
    df.info()
    print("\n" + "="*30 + "\n")

    # 1. Bỏ các cột không cần thiết theo yêu cầu
    cols_to_drop = [
        'created_at',
        'created_date',
        'customer_id',
        'customer_name'
    ]
    
    # Lọc ra các cột thực sự tồn tại trong DataFrame để tránh lỗi
    existing_cols_to_drop = [col for col in cols_to_drop if col in df.columns]
    
    df_cleaned = df.drop(columns=existing_cols_to_drop)
    print(f"Đã bỏ các cột: {existing_cols_to_drop}")

    # 2. Xử lý missing value
    
    # Đối với cột 'title' và 'content', giá trị thiếu (NaN) có thể
    # hiểu là người dùng không nhập nội dung, ta sẽ điền bằng chuỗi rỗng
    text_cols_to_fill = ['title', 'content']
    existing_text_cols = [col for col in text_cols_to_fill if col in df_cleaned.columns]
    for col in existing_text_cols:
        df_cleaned[col] = df_cleaned[col].fillna('')
    print(f"Đã điền chuỗi rỗng cho các cột: {existing_text_cols}")

    # Đối với cột 'thank_count', giá trị thiếu có thể hiểu là 0
    if 'thank_count' in df_cleaned.columns:
        df_cleaned['thank_count'] = df_cleaned['thank_count'].fillna(0)
        print("Đã điền giá trị 0 cho cột 'thank_count'")

    # Đối với các cột quan trọng (như id, product_id, rating),
    # nếu thiếu dữ liệu thì hàng đó không có nhiều giá trị.
    critical_cols = ['review_id', 'product_id', 'rating']
    existing_critical_cols = [col for col in critical_cols if col in df_cleaned.columns]
    
    if existing_critical_cols:
        initial_rows = len(df_cleaned)
        df_cleaned = df_cleaned.dropna(subset=existing_critical_cols)
        rows_dropped = initial_rows - len(df_cleaned)
        print(f"Đã bỏ {rows_dropped} hàng do thiếu giá trị ở các cột quan trọng: {existing_critical_cols}")

    # 3. Lưu tệp đã làm sạch
    df_cleaned.to_csv(output_file, index=False)
    
    print("\n" + "="*30 + "\n")
    print(f"Đã làm sạch dữ liệu và lưu thành công vào tệp: '{output_file}'")
    print(f"Số hàng cuối cùng: {len(df_cleaned)}")
    print("Thông tin dữ liệu đã làm sạch:")
    df_cleaned.info()
    print("\n5 hàng đầu tiên của dữ liệu đã làm sạch:")
    print(df_cleaned.head())

except FileNotFoundError:
    print(f"Lỗi: Không tìm thấy tệp '{input_file}'.")
except Exception as e:
    print(f"Đã xảy ra lỗi: {e}")