import requests
import pandas as pd
import os
import time
import math
from datetime import datetime
from tqdm import tqdm # Thư viện giúp tạo thanh tiến trình (progress bar)

# --- Các hằng số cấu hình ---

# API của Tiki để lấy danh sách sản phẩm
BASE_API_URL = "https://tiki.vn/api/v2/products"

# Chúng ta cần giả lập một trình duyệt web (User-Agent) để Tiki không chặn
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36',
    'Accept': 'application/json, text/plain, */*',
    'Accept-Language': 'en-US,en;q=0.9,vi;q=0.8',
    'X-Guest-Token': '8Ta5XmJgO9I0Hkvflqz2YjKOR1tLqag4', # Token này có thể cần cập nhật nếu hết hạn
    'Connection': 'keep-alive',
}

# Các danh mục con của "Sách truyện tiếng Việt" (c316)
# Đầy đủ tất cả 24 danh mục từ API Tiki
CATEGORIES_TO_CRAWL = {
    # Danh mục chính
    "Văn Học": 839,
    "Sách Kinh Tế": 846,
    "Sách Thiếu Nhi": 393,
    "Sách Kỹ Năng Sống": 870,
    "Nuôi Dạy Con": 2527,
    "Sách Giáo Khoa - Giáo Trình": 2321,
    "Sách Học Ngoại Ngữ": 887,
    "Sách Tham Khảo": 2320,
    "Từ Điển": 897,
    "Sách Kiến Thức Tổng Hợp": 873,
    "Sách Khoa Học - Kỹ Thuật": 879,
    "Sách Lịch Sử": 880,
    "Điện Ảnh - Nhạc - Hoạ": 881,
    "Truyện Tranh, Manga, Comic": 1084,
    "Sách Tôn Giáo - Tâm Linh": 861,
    "Sách Văn Hóa - Địa Lý - Du Lịch": 857,
    "Sách Chính Trị - Pháp Lý": 875,
    "Sách Nông - Lâm - Ngư Nghiệp": 882,
    "Sách Công Nghệ Thông Tin": 876,
    "Sách Y Học": 885,
    "Tạp Chí - Catalogue": 1468,
    "Sách Tâm Lý - Giới Tính": 868,
    "Sách Thường Thức - Gia Đình": 862,
    "Thể Dục - Thể Thao": 6905,
}

PRODUCTS_PER_CATEGORY = 500  # Số lượng sản phẩm tối thiểu mỗi danh mục
LIMIT_PER_PAGE = 40          # Tiki API trả về 40 sản phẩm mỗi trang
OUTPUT_DIR = "data/raw"
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "raw_products_data.csv")

def get_products_from_api(category_id, page):
    """
    Gọi API của Tiki để lấy dữ liệu sản phẩm từ một trang cụ thể.
    """
    params = {
        'limit': LIMIT_PER_PAGE,
        'include': 'advertisement,badges,discount_item,meta',
        'aggregations': '2',
        'trackity_id': '197b97c0-d02f-5b6c-2401-20739988b431', # ID theo dõi, có thể thay đổi
        'category': category_id,
        'page': page,
        'urlKey':  CATEGORIES_TO_CRAWL.get(category_id, "sach-truyen-tieng-viet") # Lấy urlKey từ tên
    }
    
    try:
        response = requests.get(BASE_API_URL, headers=HEADERS, params=params, timeout=10)
        # Nếu request thành công (status code 200)
        if response.status_code == 200:
            return response.json()
        else:
            print(f"Lỗi khi gọi API: {response.status_code}")
            return None
    except requests.exceptions.RequestException as e:
        print(f"Lỗi kết nối: {e}")
        return None

def parse_product_data(product_json, category_name, category_id):
    """
    "Làm phẳng" dữ liệu JSON của 1 sản phẩm và trả về một dictionary.
    """
    # Lấy các giá trị, dùng .get() để tránh lỗi nếu key không tồn tại
    try:
        quantity_sold_info = product_json.get('quantity_sold', {})
        
        return {
            'crawl_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'category_name': category_name,
            'category_id': category_id,
            'id': product_json.get('id'),
            'sku': product_json.get('sku'),
            'name': product_json.get('name'),
            'url_path': f"https://tiki.vn/{product_json.get('url_path')}",
            'price': product_json.get('price'),
            'original_price': product_json.get('original_price'),
            'discount': product_json.get('discount'),
            'discount_rate': product_json.get('discount_rate'),
            'rating_average': product_json.get('rating_average'),
            'review_count': product_json.get('review_count'),
            'quantity_sold_value': quantity_sold_info.get('value') if quantity_sold_info else None,
            'quantity_sold_text': quantity_sold_info.get('text') if quantity_sold_info else None,
            'thumbnail_url': product_json.get('thumbnail_url'),
            'brand_name': product_json.get('brand_name'),
            'seller_id': product_json.get('seller_product_id'),
        }
    except Exception as e:
        print(f"Lỗi khi xử lý sản phẩm {product_json.get('id')}: {e}")
        return None

def crawl_all_categories():
    """
    Hàm chính điều phối việc crawl tất cả danh mục.
    """
    all_products = []
    
    # Tính toán số trang cần crawl
    pages_to_crawl = math.ceil(PRODUCTS_PER_CATEGORY / LIMIT_PER_PAGE)
    
    print(f"Bắt đầu crawl...")
    print(f"Số danh mục: {len(CATEGORIES_TO_CRAWL)}")
    print(f"Số sản phẩm mỗi danh mục: {PRODUCTS_PER_CATEGORY} (tương đương {pages_to_crawl} trang)")
    
    # Sử dụng tqdm để tạo thanh tiến trình cho vòng lặp ngoài (các danh mục)
    for category_name, category_id in tqdm(CATEGORIES_TO_CRAWL.items(), desc="Đang crawl các danh mục"):
        
        # print(f"\n--- Bắt đầu danh mục: {category_name} (ID: {category_id}) ---")
        
        # Vòng lặp trong (các trang của 1 danh mục)
        for page in range(1, pages_to_crawl + 1):
            data = get_products_from_api(category_id, page)
            
            if data and 'data' in data:
                products_on_page = data['data']
                if not products_on_page:
                    # print(f"Trang {page} không có sản phẩm. Dừng danh mục này.")
                    break # Dừng nếu trang không còn sản phẩm
                
                for product_json in products_on_page:
                    parsed_product = parse_product_data(product_json, category_name, category_id)
                    if parsed_product:
                        all_products.append(parsed_product)
            
            else:
                # print(f"Không lấy được dữ liệu trang {page}. Bỏ qua.")
                break # Dừng nếu API lỗi
                
            # Tạm dừng 1 chút để tránh bị block
            time.sleep(1) # Rất quan trọng!!

    return all_products

def save_to_csv(data_list):
    """
    Lưu danh sách sản phẩm (list of dicts) vào file CSV.
    """
    if not data_list:
        print("Không có dữ liệu để lưu.")
        return

    print(f"\nĐang chuyển đổi sang DataFrame...")
    df = pd.DataFrame(data_list)
    
    # Tạo thư mục 'data/raw' nếu chưa tồn tại
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # Lưu file CSV
    # Dùng encoding 'utf-8-sig' để đảm bảo Excel đọc tiếng Việt không bị lỗi font
    print(f"Đang lưu {len(df)} sản phẩm vào file {OUTPUT_FILE}...")
    df.to_csv(OUTPUT_FILE, index=False, encoding='utf-8-sig')
    print("Lưu file thành công!")

# --- Điểm bắt đầu chạy script ---
if __name__ == "__main__":
    # Chạy hàm crawl chính
    crawled_products = crawl_all_categories()
    
    # Lưu kết quả
    if crawled_products:
        save_to_csv(crawled_products)
    else:
        print("Quá trình crawl không thu thập được sản phẩm nào.")