# RSA Lab — Sinh số nguyên tố và tạo cặp khóa RSA

Dự án minh họa cách sinh số nguyên tố xác suất và xây dựng khóa RSA. Giao diện web chạy cục bộ, không cần cài package bên ngoài.

## Chạy demo

Yêu cầu Python 3.9 trở lên. Từ thư mục dự án, chạy:

```powershell
python server.py
```

Mở http://127.0.0.1:8000 trên trình duyệt. Dừng bằng `Ctrl+C`.

## Thuật toán tự cài đặt

- Miller–Rabin 32 vòng và lọc chia thử với các số nguyên tố nhỏ.
- Lũy thừa modulo bằng bình phương và nhân.
- Euclid và Euclid mở rộng; nghịch đảo modulo.
- Sinh hai số nguyên tố p, q, rồi tính n = pq, φ(n) = (p−1)(q−1), e = 65537 và d = e⁻¹ mod φ(n).
- Mã hóa/giải mã textbook RSA theo từng byte UTF-8 để dễ quan sát phép toán.

`secrets` chỉ cung cấp bit ngẫu nhiên; chương trình không dùng thư viện mật mã hay thư viện RSA có sẵn. HTTP server, JSON và giao diện dùng thư viện chuẩn/trình duyệt.

## Lưu ý

Đây là bản demo giáo dục. RSA textbook theo từng byte không có padding, không có xác thực và không an toàn cho dữ liệu thực tế. Khóa riêng cùng p, q được trình bày để phục vụ học tập. Không tái sử dụng khóa của demo.
