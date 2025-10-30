import undetected_chromedriver as uc
import os
try:
    # optional: load variables from a local .env file if python-dotenv is installed
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options
from selenium import webdriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from time import sleep
from bs4 import BeautifulSoup
from tqdm import tqdm
import pandas as pd
import undetected_chromedriver as uc
import pickle
import ssl
ssl._create_default_https_context = ssl._create_stdlib_contextimport 
from selenium.webdriver.chrome.options import Options


config = {
    # Read sensitive values from environment; keep defaults minimal/empty for safety.
    'phone_number': os.getenv('PHONE_NUMBER', ''),
    'password': os.getenv('PASSWORD', ''),
    'delay_time': int(os.getenv('DELAY_TIME', '10')),
    'base_url': os.getenv('BASE_URL', 'https://shopee.vn'),
    'brand_url': os.getenv('BRAND_URL', 'Máy-Tính-Laptop-cat.11035954')
}
# Tạo đối tượng ChromeOptions
chrome_options = Options()

# Cấu hình các tùy chọn
chrome_options.headless = False  # Hiển thị trình duyệt
chrome_options.add_argument('--start-maximized')
chrome_options.add_argument('disable-infobars')
chrome_options.add_argument('--disable-extensions')
chrome_options.add_argument('--no-sandbox')
# chrome_options.add_argument('--disable-dev-shm-usage')

# Sử dụng chrome_options thay vì options
driver = uc.Chrome(chrome_options=chrome_options)

# Mở rộng cửa sổ trình duyệt
# driver.maximize_window()

# Truy cập Shopee
driver.get("https://shopee.vn")
# hàm để cuộn trang
def scroll_down(pct=0.55, time_sleep=1):
    height = driver.execute_script("return document.body.scrollHeight")

    height = int(height*pct)
    for i in range(0, height, 300):
        driver.execute_script("window.scrollTo({}, {});".format(i, i+300))
        sleep(time_sleep)
        import pickle

def saveCookie(driver, cookieName):
    with open('.' + '/' + cookieName, 'wb') as filehandler:
        pickle.dump(driver.get_cookies(), filehandler)
saveCookie(driver, 'cookies.pkl')
def loadCookie(driver, cookieName):
    with open('.' + '/' + cookieName, 'rb') as cookiesfile:
        for cookie in pickle.load(cookiesfile):
            # return pickle.load(cookiesfile)
            driver.add_cookie(cookie)
loadCookie(driver, "cookies.pkl")
driver.refresh()

driver.get(f"{config['base_url']}/{config['brand_url']}")
box = driver.find_element(By.XPATH, '//li[@data-sqe="item"]')
link_image = box.find_element(By.XPATH, '//div[@class="relative z-0 w-full pt-full"]//img').get_attribute('src')
link_product = box.find_element(By.XPATH, '//a[@class="contents"]').get_attribute('href')
print(f'link ảnh: {link_image}\nlink sản phẩm: {link_product}')



driver.get(link_product)
sleep(1)
scroll_down(1.0)
soup = BeautifulSoup(driver.page_source)
def log(text):
    with open("log_error.txt", "a", encoding='utf-8') as f:
        f.write(text + "\n")
def get_data(soup, selector_string):
    try:
        data = soup.select(selector_string)
        return data[0].text
    except:
        return None
    

def info_shop(soup):
    res = {'Đánh giá': None,
            'tỉ lệ phản hồi': None,
            'tham gia': None,
            'Sản phẩm': None,
            'thời gian phản hồi': None,
            'Người theo dõi': None}
    res['shop_name'] = get_data(soup, ".fV3TIn")
    brand = get_data(soup, ".ZUZ1FO") # shop yêu thích
    if not brand:
        brand = 'mall' if get_data(soup, ".official-shop-new-badge")=='' else 'normal' # shop mall
    res['shop_brand'] = brand
    try:
        for i in soup.select('.NGzCXN > .YnZi6x'):
            try:
                res[i.label.text] = i.span.text
            except:
                pass
    except:
                pass
    return res

def extract_feedback(soup) -> list:
    """
    Hàm này để trích xuất feedback (tên người đánh giá, số sao, bình luận)
    """
    feedbacks = []
    # Tìm tất cả các thẻ chứa thông tin đánh giá
    feedback_list = soup.find_all('div', class_='shopee-product-rating')
    
    for feedback in feedback_list:
        try:
            author = feedback.find('div', class_='shopee-product-rating__main')
            if author.find('a'):
                user_name = author.find('a').text

            elif author.find('div'):
                user_name = author.find('div').text.strip()

            else:
                user_name = "Ẩn danh"
        except:
            user_name = "Ẩn danh"
        
        try:
            # Lấy số sao đánh giá bằng cách đếm số SVG có class 'icon-rating-solid--active'
            star_elements = feedback.find_all('svg', class_='icon-rating-solid--active')
            star_rating = len(star_elements)
        except:
            star_rating = None
        
        try:
            # Lấy bình luận
            # Bình luận nằm trong một thẻ <div> với style chứa 'color: rgba(0, 0, 0, 0.87)'
            comment_div = feedback.find('div', style=lambda value: value and 'color: rgba(0, 0, 0, 0.87)' in value)
            if comment_div:
                # Loại bỏ các thẻ <span> để chỉ lấy phần bình luận
                for span in comment_div.find_all('span'):
                    span.decompose()
                comment = comment_div.get_text(separator=' ', strip=True)
            else:
                comment = None
        except:
            comment = None
        
        # Thêm feedback vào danh sách
        feedbacks.append({
            'user_name': user_name,
            'star_rating': star_rating,
            'comment': comment
        })
    
    return feedbacks

def extract_data(soup) -> dict:
    '''hàm này để trích xuất dữ liệu'''
    res = {}
    # lấy tên sản phẩm
    res['name_product'] = get_data(soup, ".WBVL_7 > span") #soup.find(class_="WBVL_7").span.text
    # lấy giá
    res['price_origin'] = get_data(soup, ".qg2n76")
    res['price'] = get_data(soup, ".G27FPf")
    res['rate'] = get_data(soup, ".dQEiAI")
    res['review_count'] = get_data(soup, ".e2p50f > div[class='F9RHbS']")
    res['sale_count'] = get_data(soup, ".AcmPRb")
    res['like_count'] = get_data(soup, ".w2JMKY > .rhG6k7")
    res['fee_delivery'] = get_data(soup, ".PZGOkt")
    res['is_flash_sale'] = 1 if get_data(soup, ".x7M8PV") else 0
    res['quantity'] = get_data(soup, ".OaFP0p > div > div:nth-child(2)")
    res['descibe'] = get_data(soup, ".e8lZp3")
    res['detail'] = get_data(soup, ".Gf4Ro0")
    shop = info_shop(soup.find(class_="page-product__shop"))
    res.update(shop)
    
    res['feedbacks'] = extract_feedback(soup)

    return res

detail_data = extract_data(soup)
n_page = 10
save_file = 'shopee.csv'
for page in range(n_page):
    log(f'# {page}')
    url_page = f"{config['base_url']}/{config['brand_url']}?page={page}"
    driver.get(url_page)
    sleep(8)
    scroll_down(0.55)
    boxs = driver.find_elements(By.XPATH, '//a[@data-sqe="link"]')
    link_images = [box.find_element(By.XPATH, '//div[@class="vB_w8D xNzlqX"]//img').get_attribute('src') for box in boxs]
    link_products = [box.get_attribute('href') for box in boxs]
    loop = tqdm(link_products, desc=f"Page {page}", ncols=100, colour='green') # tạo thanh tiến trình cho đẹp thôi nha :>>
    for idx, link_product in enumerate(loop):
        driver.get(link_product)
        sleep(8)
        scroll_down(0.8)
        soup = BeautifulSoup(driver.page_source)
        detail_data = extract_data(soup)
        result = {
            "link_image": link_images[idx],
            "link_product": link_products[idx],
        }
        result.update(detail_data)
        df = pd.DataFrame([result])
        df.to_csv(save_file, mode='a', header=not pd.io.common.file_exists(save_file), index=False)
        check = df['product_name'][0]
        if check==None:
            log(f'{idx}')