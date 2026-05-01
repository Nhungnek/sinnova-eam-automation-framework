# Mô hình POM với Selenium cho trang bán hàng và EAM

## Mục tiêu
Tạo mẫu Page Object Model (POM) bằng Python + Selenium để:
- truy cập trang web bán hàng
- đăng nhập
- mở trang báo cáo EAM
- thống kê số liệu từ trang EAM
- chạy test suite tự động với báo cáo chi tiết

## Cấu trúc
- `config.py`: cấu hình URL và thông tin đăng nhập
- `common/browser.py`: helper khởi tạo Chrome driver dùng chung
- `common/test_reporter.py`: tạo báo cáo test suite (HTML, JSON, TXT, LOG)
- `pages/base_page.py`: lớp cơ sở chung cho các page
- `pages/locators/`: thư mục chứa file locator riêng cho mỗi page
- `test/run_test.py`: script chạy test suite
- `test/test_logic.py`: lớp TestEAM chứa các test cases
- `reports/run_YYYYMMDD_HHMMSS/`: thư mục báo cáo theo lần chạy (HTML, JSON, TXT)
- `log/run_YYYYMMDD_HHMMSS/`: thư mục log theo lần chạy

## Cài đặt
1. Tạo môi trường ảo Python
2. Cài Selenium

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

## Chạy Test Suite

### Chạy tất cả tests
```bash
cd test
python run_test.py
```

### Chạy tests cụ thể
```bash
python run_test.py --tests test_add_asset test_allocate_equipment
```

### Chạy một test
```bash
python run_test.py --tests test_add_asset
```

### Liệt kê các tests có sẵn
```bash
python run_test.py --list-tests
```

### Options khác
- `-v` hoặc `--verbose`: hiển thị chi tiết lỗi
- `--headless`: chạy trình duyệt ở chế độ headless

## Báo cáo Test
Sau mỗi lần chạy test suite, sẽ tạo thư mục `run_YYYYMMDD_HHMMSS` trong:
- `reports/`: chứa báo cáo HTML, JSON, TXT
- `log/`: chứa log chi tiết của quá trình test

### Các file báo cáo
1. **HTML Report** (`test_suite_YYYYMMDD_HHMMSS.html`): báo cáo tương tác với đồ thị và chi tiết từng step
2. **JSON Report** (`test_suite_YYYYMMDD_HHMMSS.json`): báo cáo JSON chứa tất cả thông tin test
3. **Text Report** (`test_suite_YYYYMMDD_HHMMSS.txt`): báo cáo dạng text dễ đọc
4. **Log File** (`test_suite_YYYYMMDD_HHMMSS.log`): log chi tiết tất cả các hoạt động của test

## Cấu trúc Test Suite
Mỗi lần chạy test suite sẽ:
1. Thực hiện **Suite Setup** - chạy một lần ở đầu suite
2. Chạy từng test (mỗi test có setup/teardown riêng)
3. Thực hiện **Suite Teardown** - chạy một lần ở cuối suite
4. Tạo báo cáo với tất cả các hoạt động đã ghi log

## Chú ý
- Thay `BASE_URL`, `USERNAME`, `PASSWORD` bằng dữ liệu thực tế trong `config.py`.
- Đổi selector trong `pages/locators/*.py` theo HTML của website.
- Nếu cần dùng ChromeDriver riêng, sửa `CHROME_DRIVER_PATH` trong `config.py`.
- Các báo cáo tự động lưu trong thư mục với timestamp, không ghi đè lẫn nhau.
