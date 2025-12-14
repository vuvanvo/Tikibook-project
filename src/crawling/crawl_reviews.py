import requests
import pandas as pd
import os
import time
import math
from datetime import datetime
from tqdm import tqdm
from concurrent.futures import ThreadPoolExecutor, as_completed

# --- Các hằng số cấu hình ---
INPUT_FILE = "data/raw/raw_products_data.csv"
EXISTING_REVIEWS_FILE = "data/raw/raw_reviews_data.csv"  # File reviews cũ
OUTPUT_DIR = "data/raw"
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "raw_reviews_data.csv")

# API để lấy bình luận
REVIEW_API_URL = "https://tiki.vn/api/v2/reviews"

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36',
    'Accept': 'application/json, text/plain, */*',
    'Accept-Language': 'en-US,en;q=0.9,vi;q=0.8',
    'X-Guest-Token': '8Ta5XmJgO9I0Hkvflqz2YjKOR1tLqag4',
}

# --- CẤU HÌNH TỐI ƯU ---
LIMIT_PER_PAGE = 10
MAX_REVIEWS_PER_PRODUCT = 30  # Giảm từ 50 xuống 30 để nhanh hơn
MAX_WORKERS = 5  # Số luồng song song
DELAY_BETWEEN_REQUESTS = 0.2  # Giảm từ 0.5s xuống 0.2s

def load_product_data():
    """
    Đọc file raw_products_data.csv và trả về list các (id, review_count).
    Chỉ crawl review nếu sản phẩm CÓ review (review_count > 0).
    """
    try:
        df = pd.read_csv(INPUT_FILE)
        if 'id' not in df.columns or 'review_count' not in df.columns:
            print(f"Lỗi: Không tìm thấy cột 'id' hoặc 'review_count' trong file {INPUT_FILE}")
            return []
        
        # Lọc các sản phẩm có review_count > 0
        df_with_reviews = df[df['review_count'] > 0]
        
        # Chỉ lấy 2 cột cần thiết và loại bỏ trùng lặp
        products_to_crawl = df_with_reviews[['id', 'review_count']].drop_duplicates().values.tolist()
        
        print(f"Đã tìm thấy {len(products_to_crawl)} sản phẩm có bình luận từ {INPUT_FILE}.")
        return products_to_crawl
        
    except FileNotFoundError:
        print(f"Lỗi: Không tìm thấy file {INPUT_FILE}. Vui lòng chạy crawl_products.py trước.")
        return []

def load_existing_reviews():
    """
    Đọc file reviews cũ để lấy danh sách product_id đã được crawl.
    Giúp crawl tăng dần (incremental crawl).
    """
    try:
        df = pd.read_csv(EXISTING_REVIEWS_FILE)
        existing_product_ids = set(df['product_id'].unique())
        print(f"Đã tìm thấy {len(existing_product_ids)} sản phẩm đã có reviews.")
        return existing_product_ids, df
    except FileNotFoundError:
        print("Không tìm thấy file reviews cũ. Sẽ crawl tất cả.")
        return set(), pd.DataFrame()

def get_reviews_from_api(product_id, page):
    """
    Gọi API của Tiki để lấy dữ liệu bình luận từ một trang cụ thể.
    """
    params = {
        'product_id': product_id,
        'page': page,
        'limit': LIMIT_PER_PAGE,
        'sort': 'score,desc',
        'include': 'customer,images,thank_seller',
    }
    
    try:
        response = requests.get(REVIEW_API_URL, headers=HEADERS, params=params, timeout=10)
        if response.status_code == 200:
            return response.json()
        else:
            return None
    except requests.exceptions.RequestException as e:
        return None

def parse_review_data(review_json, product_id):
    """
    Trích xuất và chuẩn hóa thông tin từ JSON của một bình luận.
    """
    try:
        customer_info = review_json.get('customer', {})
        
        return {
            'review_id': review_json.get('id'),
            'product_id': product_id,
            'rating': review_json.get('rating'),
            'title': review_json.get('title'),
            'content': review_json.get('content'),
            'created_at': review_json.get('created_at'),
            'created_date': datetime.fromtimestamp(review_json.get('created_at')).strftime('%Y-%m-%d %H:%M:%S'),
            'customer_id': customer_info.get('id'),
            'customer_name': customer_info.get('name'),
            'thank_count': review_json.get('thank_count', 0),
        }
    except Exception as e:
        return None

def crawl_reviews_for_product(product_info):
    """
    Crawl tất cả reviews cho một sản phẩm.
    Được gọi bởi ThreadPoolExecutor.
    """
    pid, actual_review_count = product_info
    reviews = []
    pages_to_crawl = min(math.ceil(MAX_REVIEWS_PER_PRODUCT / LIMIT_PER_PAGE), 
                         math.ceil(actual_review_count / LIMIT_PER_PAGE))
    
    for page in range(1, pages_to_crawl + 1):
        data = get_reviews_from_api(pid, page)
        
        if data and 'data' in data:
            reviews_on_page = data['data']
            if not reviews_on_page:
                break
            
            for review_json in reviews_on_page:
                parsed_review = parse_review_data(review_json, pid)
                if parsed_review:
                    reviews.append(parsed_review)
            
            if len(reviews) >= MAX_REVIEWS_PER_PRODUCT:
                break
        else:
            break
        
        time.sleep(DELAY_BETWEEN_REQUESTS)
    
    return reviews

def crawl_all_reviews():
    """
    Hàm chính điều phối việc crawl tất cả bình luận sử dụng đa luồng.
    """
    products_to_crawl = load_product_data()
    if not products_to_crawl:
        return []

    # Load existing reviews để crawl tăng dần
    existing_product_ids, existing_df = load_existing_reviews()
    
    # Lọc ra sản phẩm mới chưa có reviews
    new_products = [(pid, rc) for pid, rc in products_to_crawl if pid not in existing_product_ids]
    
    print(f"\n=== CRAWL TĂNG DẦN ===")
    print(f"Tổng sản phẩm có reviews: {len(products_to_crawl)}")
    print(f"Sản phẩm đã có trong database: {len(products_to_crawl) - len(new_products)}")
    print(f"Sản phẩm mới cần crawl: {len(new_products)}")
    
    if not new_products:
        print("Không có sản phẩm mới cần crawl reviews!")
        return existing_df.to_dict('records') if not existing_df.empty else []

    all_reviews_data = []
    
    print(f"\nBắt đầu crawl reviews cho {len(new_products)} sản phẩm mới...")
    print(f"Sử dụng {MAX_WORKERS} luồng song song, delay {DELAY_BETWEEN_REQUESTS}s")
    
    # Sử dụng ThreadPoolExecutor để chạy song song
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {executor.submit(crawl_reviews_for_product, product): product for product in new_products}
        
        for future in tqdm(as_completed(futures), total=len(new_products), desc="Crawling Reviews"):
            try:
                reviews = future.result()
                all_reviews_data.extend(reviews)
            except Exception as e:
                print(f"Lỗi crawl: {e}")
    
    # Kết hợp với dữ liệu cũ
    if not existing_df.empty:
        print(f"\nKết hợp {len(existing_df)} reviews cũ + {len(all_reviews_data)} reviews mới...")
        existing_reviews = existing_df.to_dict('records')
        all_reviews_data = existing_reviews + all_reviews_data
    
    return all_reviews_data

def save_to_csv(data_list):
    """
    Lưu danh sách reviews vào file CSV.
    """
    if not data_list:
        print("Không có dữ liệu review để lưu.")
        return

    print(f"\nĐang chuyển đổi sang DataFrame...")
    df = pd.DataFrame(data_list)
    
    # Loại bỏ trùng lặp theo review_id
    df = df.drop_duplicates(subset=['review_id'])
    
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    print(f"Đang lưu {len(df)} dòng dữ liệu reviews vào {OUTPUT_FILE}...")
    df.to_csv(OUTPUT_FILE, index=False, encoding='utf-8-sig')
    print("Lưu file thành công!")

# --- Điểm bắt đầu chạy script ---
if __name__ == "__main__":
    start_time = time.time()
    
    # Chạy hàm crawl chính
    reviews_data = crawl_all_reviews()
    
    # Lưu kết quả
    if reviews_data:
        save_to_csv(reviews_data)
    else:
        print("Quá trình crawl không thu thập được bình luận nào.")
    
    elapsed_time = time.time() - start_time
    print(f"\n⏱️ Tổng thời gian: {elapsed_time/60:.1f} phút")