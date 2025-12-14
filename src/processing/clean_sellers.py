import pandas as pd
import os

# Tên tệp đầu vào và đầu ra
input_file = 'data/raw/raw_sellers_data.csv'
# Lưu tệp đã làm sạch vào thư mục làm việc hiện tại
output_file = 'data/processed/clean_sellers_data.csv'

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
        'crawl_date',
        'is_current_seller',
        'seller_logo',
        'spid'
    ]
    
    # Lọc ra các cột thực sự tồn tại trong DataFrame để tránh lỗi
    existing_cols_to_drop = [col for col in cols_to_drop if col in df.columns]
    
    df_cleaned = df.drop(columns=existing_cols_to_drop)
    print(f"Đã bỏ các cột: {existing_cols_to_drop}")

    # 2. Xử lý missing value
    
    # Đối với tệp người bán, các cột quan trọng là thông tin về sản phẩm và cửa hàng
    # Nếu thiếu các thông tin này, hàng dữ liệu sẽ không có nhiều giá trị
    critical_cols = ['product_id', 'product_name', 'shop_id', 'shop_name', 'price']
    
    existing_critical_cols = [col for col in critical_cols if col in df_cleaned.columns]
    
    if existing_critical_cols:
        initial_rows = len(df_cleaned)
        df_cleaned = df_cleaned.dropna(subset=existing_critical_cols)
        rows_dropped = initial_rows - len(df_cleaned)
        print(f"Đã bỏ {rows_dropped} hàng do thiếu giá trị ở các cột quan trọng: {existing_critical_cols}")

    # 3. Lưu tệp đã làm sạch
    # (Lưu ý: Chúng ta sẽ lưu vào thư mục làm việc hiện tại vì không thể
    # đảm bảo thư mục 'data/processed/' tồn tại trong môi trường thực thi)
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