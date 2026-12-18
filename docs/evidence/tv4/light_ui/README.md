# Minh chứng giao diện RSA Light Dashboard

Ảnh được chụp trực tiếp từ Chrome headless bằng Playwright, với website Python
chạy thật tại `http://127.0.0.1:8000/`. Không tạo ảnh bằng AI, không dùng API fixture
để sinh số liệu hoặc bản mã trong ảnh. Các khóa chỉ được sinh cho mục đích demo.
Ảnh cũ ở thư mục cha được giữ nguyên để đối chiếu.

| File | Nội dung |
|---|---|
| `01_initial_dashboard.png` | Toàn trang ban đầu, nền sáng; thao tác chưa đủ điều kiện bị khóa |
| `02_key_generation.png` | Khu vực sinh khóa 1024 bit, p/q 512 bit, hiện khóa riêng |
| `03_encryption.png` | Mã hóa thông điệp tiếng Việt, emoji, chữ số và nhiều dòng |
| `04_decryption_success.png` | Giải mã khớp dù ô nhập đã sửa; thông báo chữ + dấu tích + nền xanh |
| `05_experiment_metrics.png` | Thẻ thống kê, bảng chi tiết và kết quả đối chiếu của lần chạy thật |
| `06_timing_chart.png` | Hai thanh xanh dương/xanh lá trên cùng thang đo, đơn vị ms |
| `07_error_handling.png` | Lỗi thông điệp rỗng; kết quả và phép đo cũ đã xóa |
| `08_mobile_layout.png` | Màn hình 390 px với khóa 2048 bit và nội dung dài, không tràn ngang |
| `09_full_dashboard.png` | Toàn trang desktop 1440 px sau round-trip bằng khóa 2048 bit |

`browser_results.json` ghi phiên bản Chrome, thời điểm kiểm tra, 4 cỡ khóa,
6 viewport, kiểm tra clipboard, CSS trang TV2, request bên ngoài và lỗi console.
`python_tests.txt` và `javascript_tests.txt` là log thực của lần kiểm thử cuối:
56 Python test và 14 JavaScript test đạt, không thất bại hoặc bỏ qua.

Kiểm tra trình duyệt gồm: bit p/q/n, UTF-8, đếm Unicode, giữ bản mã dạng chuỗi,
ẩn/hiện khóa, mở rộng/thu gọn bản mã, sao chép khóa/bản mã/văn bản thật,
đối chiếu sau khi sửa ô nhập, lỗi đầu vào, bàn phím/focus, CSS TV2 không đổi,
kiểm tra 1009/561 trên trang Primality Test. Nhánh clipboard bị từ chối được
kiểm tra riêng bằng giả lập lỗi quyền, không tạo dữ liệu thực nghiệm.

Không có request ngoài localhost ở trang RSA, không có lỗi JavaScript hoặc console
ngoài dự kiến. Console có một HTTP 400 từ case nhập rỗng có chủ đích;
đây là phản hồi kiểm tra dữ liệu hợp lệ của hệ thống, không phải lỗi script.
Clipboard Windows có thể chuyển xuống dòng LF thành CRLF; kiểm tra nội dung sao chép
chuẩn hóa riêng khác biệt xuống dòng này, không thay đổi văn bản trong ứng dụng.

Tái tạo ảnh từ thư mục dự án:

```powershell
$env:PYTHONUTF8='1'
python -m pip install -r docs/tools/requirements_tv4.txt
python docs/tools/capture_rsa_light_ui.py
```

Công cụ dùng Chrome Windows mặc định, có thể truyền `--browser <đường-dẫn>`.
Nếu server đang chạy ở cổng 8000, công cụ dùng lại; nếu chưa có, nó khởi động
`python server.py` và chỉ dừng subprocess do chính nó tạo. Cần dành cổng 8000 cho repo này.
Chỉ ảnh và log trong `light_ui/` được cập nhật khi chạy lại công cụ.
Các ảnh cắt khu vực dùng 1024 bit; ảnh toàn trang/mobile dùng 2048 bit,
vì vậy thời gian hiển thị giữa các ảnh có thể khác nhau.
