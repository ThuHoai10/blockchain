# RSA Lab — Sinh số nguyên tố và tạo cặp khóa RSA

Dự án minh họa cách sinh số nguyên tố xác suất và xây dựng khóa RSA. Giao diện web chạy cục bộ, không cần cài package bên ngoài.

## Chạy demo

Yêu cầu Python 3.9 trở lên. Từ thư mục dự án, chạy:

```powershell
python server.py
```

Nếu terminal Windows báo lỗi mã hóa khi in tiếng Việt, chạy `$env:PYTHONUTF8='1'` trước lệnh trên.

Mở http://127.0.0.1:8000 trên trình duyệt. Dừng bằng `Ctrl+C`.

## Thuật toán tự cài đặt

- Module `modules/prime_generation.py` sinh ứng viên và gọi bộ lọc dùng chung trong `modules/prime_sieve.py`; ứng viên qua sàng được gửi đến `modules/primality_test.py` để chạy Miller–Rabin.
- Lũy thừa modulo bằng bình phương và nhân.
- Euclid và Euclid mở rộng; nghịch đảo modulo.
- Sinh hai số nguyên tố p, q, rồi tính n = pq, φ(n) = (p−1)(q−1), e = 65537 và d = e⁻¹ mod φ(n).
- Mã hóa/giải mã textbook RSA theo từng byte UTF-8 để dễ quan sát phép toán.

`secrets` chỉ cung cấp bit ngẫu nhiên; chương trình không dùng thư viện mật mã hay thư viện RSA có sẵn. HTTP server, JSON và giao diện dùng thư viện chuẩn/trình duyệt.

## Tối ưu và đo hiệu năng sinh số nguyên tố

- Website gọi `rsa_core.generate_prime()`, hàm này chuyển thẳng tới bộ sinh tối ưu trong `modules/prime_generation.py`.
- `modules/prime_sieve.py` chứa danh sách số nguyên tố nhỏ và hàm tìm ước nhỏ do phần sinh số phụ trách; cả bộ sinh và checker đều dùng chung, không chép danh sách.
- `modules/primality_test.py` cung cấp Miller–Rabin; bộ sinh gọi checker này sau khi ứng viên qua bước sàng.
- Bản cơ bản được lưu riêng ở `tests/reference_prime.py`, chỉ dùng làm đối chứng; server không import bản này.
- Benchmark chạy ngoại tuyến, không thêm chức năng đo đạc vào website. `benchmarks/benchmark_prime_generation.py` so sánh thời gian và số ứng viên; thí nghiệm sàng số nhỏ dùng cùng tập đầu vào để đo bật/tắt bộ lọc.
- `benchmarks/benchmark_primality.py` gọi thí nghiệm sàng dùng chung để tổng hợp các kết quả thực nghiệm.

Chạy benchmark với số nguyên tố 256 bit, mỗi phiên bản 100 lần để giảm nhiễu ngẫu nhiên:

```powershell
python -m benchmarks.benchmark_prime_generation --bits 256 --runs 100
```

Thay `--bits` và `--runs` để đo cấu hình khác. Khi đưa số liệu vào Chương 5, ghi rõ cấu hình, số lượt, môi trường chạy và kết quả thực nghiệm trên máy của nhóm.

## Phần TV4 — Dương Văn Hưng

- `modules/modular_arithmetic.py`: `mod_pow`, bình phương và nhân; thời gian O(log exponent), giảm modulo mỗi bước.
- `modules/rsa_crypto.py`: `encrypt_text` và `decrypt_text`, RSA theo byte UTF-8.
- `rsa_core.py` tiếp tục cung cấp các import cũ; Miller–Rabin và RSA dùng chung `mod_pow`.
- Khóa là dictionary chứa `n`, `e` hoặc `d` dạng chuỗi số thập phân. Bản mã là danh sách chuỗi số thập phân, mỗi số trong `[0, n)`. Giải mã cũng nhận phần tử số nguyên.
- Thông điệp/bản mã rỗng bị từ chối như demo ban đầu. Bản mã sai định dạng, ngoài miền, byte không hợp lệ hoặc UTF-8 lỗi đều báo `ValueError` (API trả HTTP 400).
- Giữ `server.py` và HTML/JavaScript theo demo hiện có, dù tài liệu đề xuất Streamlit. Không cần cài Streamlit.
- Kết quả được so sánh với thông điệp tại lúc mã hóa. Sinh khóa mới xóa bản mã/kết quả cũ; các thao tác không chạy chồng nhau.

Chạy kiểm thử Python (thư viện chuẩn; API test dùng cổng động):

```powershell
python -m unittest discover -v
```

Kiểm thử logic giao diện với Node.js, không cần package ngoài:

```powershell
node --test tests/test_ui.js tests/test_primality_ui.js
```

Test Python kiểm tra HTTP thật trên cổng động và luồng sinh khóa → mã hóa → giải mã.
Test JavaScript dùng DOM/fetch giả lập. Script minh chứng bên dưới chạy `python server.py` và kiểm thử Chromium thật.
Để kiểm tra thủ công: chạy demo, sinh khóa, mã hóa “Xin chào Hưng!”, sửa ô nhập rồi giải mã;
kết quả vẫn báo “Khớp với thông điệp ban đầu”. Sinh khóa lần nữa phải xóa kết quả và khóa nút giải mã.

Giao diện hiển thị bit p/q/n chính xác bằng BigInt và thông số đo từ backend: ký tự Unicode code point,
byte UTF-8, phần tử bản mã, thời gian sinh khóa/mã hóa/giải mã/tổng. API giữ trường `ciphertext`/`message`
và thêm `metrics`. JSON body phải là object; số bit không nhận float/boolean.

Benchmark TV4 (không cần package ngoài, mặc định 5 lượt/cấu hình):

```powershell
python -m benchmarks.benchmark_rsa_crypto
python -m benchmarks.benchmark_rsa_crypto --quick --output .tools/quick_rsa_crypto
```

Công cụ báo cáo tùy chọn; không phải dependency của website:

```powershell
python -m pip install -r docs/tools/requirements_tv4.txt
python docs/tools/plot_rsa_crypto.py
python docs/tools/draw_rsa_diagrams.py
python docs/tools/capture_tv4_evidence.py
```

Script minh chứng mặc định dùng Chrome tại đường dẫn Windows; có thể truyền `--browser <đường-dẫn>`.
Nếu dùng Chromium do Playwright quản lý, cài bằng `python -m playwright install chromium` rồi truyền đường dẫn executable.
Script cần cổng 8000 trống, không dừng server có sẵn. Số liệu và hướng dẫn đầy đủ: [ghi chú TV4](docs/hung_tv4_notes.md),
[benchmark](docs/benchmarks/tv4_rsa_crypto/benchmark_summary.md), [minh chứng](docs/evidence/tv4/README.md).

## Giới hạn bảo mật

Đây là bản demo giáo dục. RSA textbook theo từng byte không có padding, không có xác thực và không an toàn cho dữ liệu thực tế. Khóa riêng cùng p, q được trình bày để phục vụ học tập. Không tái sử dụng khóa của demo.
