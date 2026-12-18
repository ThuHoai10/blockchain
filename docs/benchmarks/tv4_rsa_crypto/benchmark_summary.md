# Benchmark mã hóa và giải mã RSA — TV4

## Mục tiêu và phương pháp

Đánh giá ảnh hưởng của độ dài khóa, độ dài byte UTF-8 và loại văn bản. Tái sử dụng một cặp khóa cho mỗi cỡ khóa; warm-up một vòng trước từng cấu hình. Đo riêng lời gọi encrypt_text/decrypt_text bằng perf_counter; không tính sinh khóa, HTTP, JSON hoặc kiểm tra kết quả. Kiểm tra round-trip trong warm-up và sau mỗi lượt đo.

CSV chứa trung bình, min, max, trung vị và độ lệch chuẩn mẫu (đơn vị ms). JSON giữ toàn bộ mẫu đo. Dung lượng bản mã là số byte JSON UTF-8 dạng mảng chuỗi, không khoảng trắng, không gồm vỏ HTTP.

## Môi trường và cấu hình

```json
{
  "os": "Windows-11-10.0.26300-SP0",
  "python": "3.14.6 (main, Jul 18 2026, 17:08:46) [MSC v.1944 64 bit (AMD64)]",
  "cpu": "Intel64 Family 6 Model 186 Stepping 3, GenuineIntel",
  "logical_cpu_count": 12,
  "timer": "time.perf_counter"
}
```

Thời điểm: 2026-12-18T22:19:31.408253+07:00. Lượt đo/cấu hình: 5; chế độ: full.

## Ảnh hưởng độ dài khóa

| Cấu hình | Bit khóa | Ký tự | Byte UTF-8 | Phần tử mã | JSON mã (byte) | Mã hóa TB (ms) | Giải mã TB (ms) | Tổng TB (ms) | Khớp |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 512 bit | 512 | 14 | 16 | 16 | 2510 | 0.2110 | 11.8212 | 12.0322 | Có |
| 768 bit | 768 | 14 | 16 | 16 | 3744 | 0.4621 | 34.0866 | 34.5487 | Có |
| 1024 bit | 1024 | 14 | 16 | 16 | 4979 | 0.4401 | 59.6410 | 60.0810 | Có |
| 2048 bit | 2048 | 14 | 16 | 16 | 9916 | 1.0898 | 368.3153 | 369.4050 | Có |

## Ảnh hưởng độ dài thông điệp

| Cấu hình | Bit khóa | Ký tự | Byte UTF-8 | Phần tử mã | JSON mã (byte) | Mã hóa TB (ms) | Giải mã TB (ms) | Tổng TB (ms) | Khớp |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 16 byte | 1024 | 16 | 16 | 16 | 4977 | 0.3595 | 51.8175 | 52.1771 | Có |
| 32 byte | 1024 | 32 | 32 | 32 | 9953 | 0.6853 | 103.8735 | 104.5587 | Có |
| 64 byte | 1024 | 64 | 64 | 64 | 19905 | 1.3842 | 208.4985 | 209.8827 | Có |
| 128 byte | 1024 | 128 | 128 | 128 | 39808 | 2.7679 | 420.3514 | 423.1193 | Có |
| 256 byte | 1024 | 256 | 256 | 256 | 79617 | 5.3286 | 851.2694 | 856.5980 | Có |

## Các loại văn bản

| Cấu hình | Bit khóa | Ký tự | Byte UTF-8 | Phần tử mã | JSON mã (byte) | Mã hóa TB (ms) | Giải mã TB (ms) | Tổng TB (ms) | Khớp |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Tiếng Anh | 1024 | 11 | 11 | 11 | 3424 | 0.2677 | 38.5600 | 38.8277 | Có |
| Tiếng Việt | 1024 | 14 | 16 | 16 | 4979 | 0.3807 | 54.5328 | 54.9136 | Có |
| Chuỗi số | 1024 | 10 | 10 | 10 | 3112 | 0.2238 | 33.2044 | 33.4282 | Có |
| Ký tự đặc biệt | 1024 | 14 | 14 | 14 | 4352 | 0.3280 | 46.4849 | 46.8129 | Có |
| Emoji | 1024 | 3 | 12 | 12 | 3738 | 0.2851 | 40.2131 | 40.4983 | Có |
| Nhiều dòng | 1024 | 14 | 16 | 16 | 4981 | 0.3715 | 54.3463 | 54.7178 | Có |

## Nhận xét từ lần chạy này

- Giải mã trung bình ở khóa 512 bit: 11.8212 ms; ở khóa 2048 bit: 368.3153 ms.
- Mỗi byte tạo một phần tử bản mã; tiếng Việt và emoji thường có số byte lớn hơn số code point.
- Số mũ công khai 65537 nhỏ hơn nhiều so với số mũ bí mật; đối chiếu thời gian thực đo trong các bảng để đánh giá chênh lệch.
- Tất cả lượt đo đã khôi phục chính xác thông điệp. Không suy rộng tốc độ từ một máy sang mọi hệ thống.

## Hạn chế

Chỉ một cặp khóa ngẫu nhiên cho mỗi kích thước, không đại diện mọi khóa. Nhiễu CPU, tác vụ nền, trạng thái bộ nhớ và số lượt hữu hạn ảnh hưởng thời gian. Không đặt ngưỡng hiệu năng; đây là RSA textbook theo byte không padding, không dùng bảo vệ dữ liệu thực tế. Character count là Unicode code point của Python, không phải grapheme nhìn thấy. Quick giảm số cấu hình/lượt, không dùng thay cho số liệu báo cáo đầy đủ.
