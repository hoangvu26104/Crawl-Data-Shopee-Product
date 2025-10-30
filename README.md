## Tiêu đề & mô tả ngắn

Dự án là script tự động mở trình duyệt Chrome (sử dụng `undetected_chromedriver`), duyệt danh mục sản phẩm trên Shopee, truy cập từng trang sản phẩm và trích xuất thông tin (tên, giá, đánh giá, thông tin shop, feedback, v.v.), rồi lưu kết quả vào file CSV (`shopee.csv`).

## Tính năng chính

- Khởi tạo Chrome (undetected_chromedriver) với `chrome_options`.
- Tự động load/restore cookie (từ `cookies.pkl`) nếu có.
- Duyệt một trang danh mục (configurable) và thu thập danh sách link sản phẩm.
- Truy cập từng sản phẩm, cuộn trang để tải nội dung, parse bằng `BeautifulSoup`, trích xuất thông tin (tên, giá, rating, thông tin shop, feedbacks, ...).
- Ghi dữ liệu vào `shopee.csv` (append mode).

## Quan điểm bảo mật & cấu hình

- Mã đã được cập nhật để đọc các giá trị nhạy cảm từ biến môi trường (không lưu trực tiếp trong mã). Dùng `.env` cục bộ nếu cần (mẫu: `.env.example`).
- Không commit `cookies.pkl`, `.env`, hoặc các tệp chứa credentials. `.gitignore` đã được thêm vào repo để loại trừ những file này.

Các biến môi trường (tương ứng trong `.env.example`):

- PHONE_NUMBER — số điện thoại để đăng nhập.
- PASSWORD — mật khẩu đăng nhập.
- DELAY_TIME — thời gian chờ giữa các thao tác (mặc định 10 giây).
- BASE_URL — mặc định `https://shopee.vn`.
- BRAND_URL — slug danh mục cần duyệt.

## Yêu cầu (dependencies)

- Python 3.8+
- undetected-chromedriver
- selenium
- beautifulsoup4
- pandas
- tqdm
- lxml
- python-dotenv

## Cài đặt nhanh

1) Tạo virtual environment và kích:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt
```

2) Tạo file `.env` từ mẫu:

```powershell
copy .env.example .env
```

## Chạy script
Chạy:

```powershell
python main.py

