import requests
import pandas as pd
import os
import time
from datetime import datetime
from tqdm import tqdm
from concurrent.futures import ThreadPoolExecutor, as_completed

# --- Các hằng số cấu hình ---
INPUT_FILE = "data/raw/raw_products_data.csv"
EXISTING_SELLERS_FILE = "data/raw/raw_sellers_data.csv"  # File sellers cũ
OUTPUT_DIR = "data/raw"
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "raw_sellers_data.csv")

# API chi tiết sản phẩm, nơi chứa thông tin các sellers
PRODUCT_DETAIL_API = "https://tiki.vn/api/v2/products/{}" 

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36',
    'Accept': 'application/json, text/plain, */*',
    'Accept-Language': 'en-US,en;q=0.9,vi;q=0.8',
    'X-Guest-Token': '8Ta5XmJgO9I0Hkvflqz2YjKOR1tLqag4',
}

# --- CẤU HÌNH TỐI ƯU ---
MAX_WORKERS = 10  # Số luồng song song (cao hơn vì sellers API nhẹ hơn)
DELAY_BETWEEN_REQUESTS = 0.1  # Delay nhỏ hơn

def load_product_ids():
    """
    Đọc file raw_data.csv và trả về một danh sách các ID sản phẩm duy nhất.
    """
    try:
        df = pd.read_csv(INPUT_FILE)
        if 'id' not in df.columns:
            print(f"Lỗi: Không tìm thấy cột 'id' trong file {INPUT_FILE}")
            return []
        
        unique_ids = df['id'].unique()
        print(f"Đã tìm thấy {len(unique_ids)} ID sản phẩm duy nhất từ {INPUT_FILE}.")
        return unique_ids
        
    except FileNotFoundError:
        print(f"Lỗi: Không tìm thấy file {INPUT_FILE}. Vui lòng chạy crawl_products.py trước.")
        return []

def load_existing_sellers():
    """
    Đọc file sellers cũ để lấy danh sách product_id đã được crawl.
    """
    try:
        df = pd.read_csv(EXISTING_SELLERS_FILE)
        existing_product_ids = set(df['product_id'].unique())
        print(f"Đã tìm thấy {len(existing_product_ids)} sản phẩm đã có sellers.")
        return existing_product_ids, df
    except FileNotFoundError:
        print("Không tìm thấy file sellers cũ. Sẽ crawl tất cả.")
        return set(), pd.DataFrame()

def get_product_details_from_api(product_id):
    """
    Gọi API chi tiết sản phẩm để lấy thông tin sellers.
    """
    url = PRODUCT_DETAIL_API.format(product_id)
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        if response.status_code == 200:
            return response.json()
        else:
            return None
    except requests.exceptions.RequestException as e:
        return None

def parse_seller_data(seller_json, product_id, product_name, is_current_seller):
    """
    Trích xuất và chuẩn hóa thông tin từ JSON của seller.
    """
    try:
        shop_id = seller_json.get('id')
        shop_name = seller_json.get('name')
        shop_link = seller_json.get('link')
        price = seller_json.get('price')
        
        if is_current_seller:
            spid = seller_json.get('product_sku')
        else:
            spid = seller_json.get('product_id')

        return {
            'crawl_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'product_id': product_id,
            'product_name': product_name,
            'is_current_seller': is_current_seller,
            'id': shop_id,  # Đổi từ shop_id sang id để consistent
            'shop_name': shop_name,
            'spid': spid,
            'price': price,
            'shop_link': shop_link,
            'seller_logo': seller_json.get('logo'),
        }
    except Exception as e:
        print(f"Lỗi parse seller: {e}")
        return None

def crawl_sellers_for_product(product_id):
    """
    Crawl thông tin sellers cho một sản phẩm.
    Được gọi bởi ThreadPoolExecutor.
    """
    sellers = []
    data = get_product_details_from_api(product_id)
    
    if data:
        product_name = data.get('name')
        
        # 1. Lấy "current seller" (người thắng buy-box)
        current_seller_json = data.get('current_seller')
        if current_seller_json:
            seller_info = parse_seller_data(current_seller_json, product_id, product_name, is_current_seller=True)
            if seller_info:
                sellers.append(seller_info)
        
        # 2. Lấy danh sách "other sellers"
        other_sellers_list = data.get('sellers')
        if other_sellers_list:
            for seller_json in other_sellers_list:
                if not current_seller_json or seller_json.get('id') != current_seller_json.get('id'):
                    seller_info = parse_seller_data(seller_json, product_id, product_name, is_current_seller=False)
                    if seller_info:
                        sellers.append(seller_info)
    
    time.sleep(DELAY_BETWEEN_REQUESTS)
    return sellers

def crawl_all_sellers():
    """
    Hàm chính điều phối việc crawl thông tin seller sử dụng đa luồng.
    """
    product_ids = load_product_ids()
    if len(product_ids) == 0:
        return []

    # Load existing sellers để crawl tăng dần
    existing_product_ids, existing_df = load_existing_sellers()
    
    # Lọc ra sản phẩm mới chưa có sellers
    new_product_ids = [pid for pid in product_ids if pid not in existing_product_ids]
    
    print(f"\n=== CRAWL TĂNG DẦN ===")
    print(f"Tổng sản phẩm: {len(product_ids)}")
    print(f"Sản phẩm đã có trong database: {len(product_ids) - len(new_product_ids)}")
    print(f"Sản phẩm mới cần crawl: {len(new_product_ids)}")
    
    if not new_product_ids:
        print("Không có sản phẩm mới cần crawl sellers!")
        return existing_df.to_dict('records') if not existing_df.empty else []

    all_sellers_data = []
    
    print(f"\nBắt đầu crawl sellers cho {len(new_product_ids)} sản phẩm mới...")
    print(f"Sử dụng {MAX_WORKERS} luồng song song, delay {DELAY_BETWEEN_REQUESTS}s")
    
    # Sử dụng ThreadPoolExecutor để chạy song song
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {executor.submit(crawl_sellers_for_product, pid): pid for pid in new_product_ids}
        
        for future in tqdm(as_completed(futures), total=len(new_product_ids), desc="Crawling Sellers"):
            try:
                sellers = future.result()
                all_sellers_data.extend(sellers)
            except Exception as e:
                print(f"Lỗi crawl: {e}")
    
    # Kết hợp với dữ liệu cũ
    if not existing_df.empty:
        print(f"\nKết hợp {len(existing_df)} sellers cũ + {len(all_sellers_data)} sellers mới...")
        existing_sellers = existing_df.to_dict('records')
        all_sellers_data = existing_sellers + all_sellers_data
    
    return all_sellers_data

def save_to_csv(data_list):
    """
    Lưu danh sách sellers vào file CSV.
    """
    if not data_list:
        print("Không có dữ liệu seller để lưu.")
        return

    print(f"\nĐang chuyển đổi sang DataFrame...")
    df = pd.DataFrame(data_list)
    
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    print(f"Đang lưu {len(df)} dòng dữ liệu sellers vào {OUTPUT_FILE}...")
    df.to_csv(OUTPUT_FILE, index=False, encoding='utf-8-sig')
    print("Lưu file thành công!")

# --- Điểm bắt đầu chạy script ---
if __name__ == "__main__":
    start_time = time.time()
    
    # Chạy hàm crawl chính
    sellers_data = crawl_all_sellers()
    
    # Lưu kết quả
    if sellers_data:
        save_to_csv(sellers_data)
    else:
        print("Quá trình crawl không thu thập được thông tin seller nào.")
    
    elapsed_time = time.time() - start_time
    print(f"\n⏱️ Tổng thời gian: {elapsed_time/60:.1f} phút")