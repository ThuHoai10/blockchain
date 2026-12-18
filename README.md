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

- Module `modules/prime_generation.py` là bộ sinh duy nhất được tích hợp ứng dụng: lọc ứng viên bằng các số nguyên tố nhỏ đến 97 trước Miller–Rabin 32 vòng.
- Lũy thừa modulo bằng bình phương và nhân.
- Euclid và Euclid mở rộng; nghịch đảo modulo.
- Sinh hai số nguyên tố p, q, rồi tính n = pq, φ(n) = (p−1)(q−1), e = 65537 và d = e⁻¹ mod φ(n).
- Mã hóa/giải mã textbook RSA theo từng byte UTF-8 để dễ quan sát phép toán.

`secrets` chỉ cung cấp bit ngẫu nhiên; chương trình không dùng thư viện mật mã hay thư viện RSA có sẵn. HTTP server, JSON và giao diện dùng thư viện chuẩn/trình duyệt.

## Tối ưu và đo hiệu năng sinh số nguyên tố

- Website gọi `rsa_core.generate_prime()`, hàm này chuyển thẳng tới bộ sinh tối ưu trong `modules/prime_generation.py`.
- Bản cơ bản được lưu riêng ở `tests/reference_prime.py`, chỉ dùng làm đối chứng; server không import bản này.
- Benchmark chạy ngoại tuyến, không thêm chức năng đo đạc vào website. Công cụ ghi thời gian trung bình, trung vị và số ứng viên trung bình.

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

Chạy kiểm thử Python (thư viện chuẩn, cổng 8000 cần đang trống):

```powershell
python -m unittest discover -v
```

Kiểm thử logic giao diện với Node.js, không cần package ngoài:

```powershell
node --test tests/test_ui.js
```

Test Python chạy `server.py` qua subprocess và kiểm tra API sinh khóa → mã hóa → giải mã.
Test JavaScript dùng DOM/fetch giả lập, không phải kiểm thử thao tác trên trình duyệt.
Để kiểm tra thủ công: chạy demo, sinh khóa, mã hóa “Xin chào Hưng!”, sửa ô nhập rồi giải mã;
kết quả vẫn báo “Khớp với thông điệp ban đầu”. Sinh khóa lần nữa phải xóa kết quả và khóa nút giải mã.

## Giới hạn bảo mật

Đây là bản demo giáo dục. RSA textbook theo từng byte không có padding, không có xác thực và không an toàn cho dữ liệu thực tế. Khóa riêng cùng p, q được trình bày để phục vụ học tập. Không tái sử dụng khóa của demo.
