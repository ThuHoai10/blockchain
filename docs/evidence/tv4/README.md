# Minh chứng thực tế — Dương Văn Hưng (TV4)

Các ảnh được chụp từ Chrome headless bằng Playwright, chạy website thật tại
`http://127.0.0.1:8000` qua entry point `python server.py`. Không giả lập kết quả API.
Chỉ dùng khóa ngẫu nhiên sinh riêng cho demo và văn bản mẫu, không dùng khóa bảo mật thực tế.
Thời điểm, phiên bản trình duyệt, kết quả từng cỡ khóa và metrics ghi trong `evidence_results.json`.

| File | Nội dung |
|---|---|
| `01_initial.png` | Giao diện ban đầu, nút mã hóa và giải mã bị khóa |
| `02_keygen_512.png` | p/q 256 bit, n 512 bit |
| `02_keygen_768.png` | p/q 384 bit, n 768 bit |
| `02_keygen_1024.png` | p/q 512 bit, n 1024 bit |
| `02_keygen_2048.png` | p/q 1024 bit, n 2048 bit |
| `03_encrypt_vietnamese.png` | Mã hóa tiếng Việt, emoji, chữ số, ký tự đặc biệt và xuống dòng |
| `04_decrypt_match.png` | Giải mã khớp dù ô nhập đã bị sửa sau khi mã hóa |
| `05_metrics_and_timing_chart.png` | Bảng metrics backend và biểu đồ thời gian lần hiện tại |
| `06_invalid_message.png` | Thông điệp rỗng bị từ chối, kết quả và metrics cũ đã xóa |
| `07_mobile.png` | Màn hình 390 px, không tràn ngang |
| `08_test_results.png` | Ảnh trình duyệt hiển thị log hai lệnh test thật, không phải ảnh terminal |
| `09_primality_regression.png` | Kiểm tra hồi quy giao diện TV2 với hợp số 561 |
| `python_tests.txt` | Log `python -m unittest discover -v`: 56 test đạt, không lỗi/bỏ qua |
| `javascript_tests.txt` | Log Node: 10 test đạt, không lỗi/bỏ qua, gồm cả TV2 |
| `evidence_results.json` | Báo cáo máy đọc được của lần kiểm tra, không lưu khóa riêng |

Trong lượt chụp, yêu cầu tải Google Fonts đã bị chặn có chủ đích để xác minh website
vẫn chạy với font dự phòng. Đây là import font có sẵn trên main, không thêm dependency mạng mới.
Ảnh và biểu đồ benchmark là hai lần thực nghiệm khác nhau nên thời gian không cần giống nhau.

Tái tạo ảnh (cổng 8000 phải trống):

```powershell
$env:PYTHONUTF8='1'
python -m pip install -r docs/tools/requirements_tv4.txt
python docs/tools/capture_tv4_evidence.py
```

Mặc định dùng Chrome Windows tại `C:\Program Files\Google\Chrome\Application\chrome.exe`.
Truyền `--browser <đường-dẫn-executable>` nếu dùng cài đặt khác. Script tự chạy lại test,
khởi động/dừng server do chính nó tạo và chụp ảnh mới; không dừng server có sẵn của người dùng.
Ảnh và log sẽ được cập nhật bằng kết quả của lần chạy mới.
