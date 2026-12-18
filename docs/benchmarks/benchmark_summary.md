# Kết quả Benchmark Miller-Rabin (Giai đoạn 2 — Thành viên 2)

## Môi trường đo thực tế
- Hệ điều hành: `Windows-10-10.0.19045-SP0`
- Kiến trúc / Bộ xử lý: `Intel64 Family 6 Model 94 Stepping 3, GenuineIntel` (8 luồng logic)
- Phiên bản Python: `3.13.14`
- Phương pháp đo: `31` lượt mỗi cấu hình bằng `time.perf_counter_ns()`, lấy **trung vị** (đổi sang ms).

## Thí nghiệm 1: Thống kê số vòng Miller-Rabin thực tế (k = 40)

| Nhóm mẫu | Số mẫu | k yêu cầu | Trung vị (vòng) | Trung bình (vòng) | Min | Max | Dừng ở vòng 1 (%) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Số nguyên tố 256-bit (có sàng ≤ 97) | 31 | 40 | 40 | 40 | 40 | 40 | 0.0% |
| Hợp số lẻ ngẫu nhiên 256-bit (không sàng) | 200 | 40 | 1.0 | 1 | 1 | 1 | 100.0% |
| Số Carmichael (561..6601, không sàng) | 155 | 40 | 1 | 1.05 | 1 | 3 | 96.13% |
| Giả nguyên tố mạnh cơ sở 2 (2047, 3277, 4033, không sàng) | 93 | 40 | 1 | 1.08 | 1 | 3 | 93.55% |

## Thí nghiệm 2: Thời gian kiểm tra theo kích thước bit (k = 40, 31 lượt)

| Kích thước (bit) | Trung vị NT (ms) | Trung bình NT (ms) | Min NT (ms) | Max NT (ms) | Trung vị hợp số p·q (ms) |
|---:|---:|---:|---:|---:|---:|
| 64 | 1.7514 | 1.8886 | 1.6719 | 2.7173 | 0.0489 |
| 128 | 4.3063 | 4.4109 | 2.9555 | 6.0105 | 0.1299 |
| 256 | 11.9573 | 12.9006 | 9.0682 | 23.0699 | 0.5621 |
| 512 | 50.8478 | 52.7668 | 45.4423 | 75.2256 | 1.2496 |
| 1024 | 252.0808 | 254.8329 | 229.3054 | 284.6807 | 6.3285 |
| 2048 | 1670.1680 | 1711.8222 | 1550.5739 | 2012.0537 | 37.9288 |

## Thí nghiệm 3: Ảnh hưởng của số vòng k đến thời gian và xác suất sai (31 lượt)

| Kích thước (bit) | Số vòng k | Trung vị (ms) | Trung bình (ms) | Cận trên xác suất sai | Giá trị khoa học |
|---:|---:|---:|---:|---|---:|
| 512 | 1 | 1.1512 | 1.2578 | `4^(-1)` | `2.50e-01` |
| 512 | 5 | 7.0910 | 7.0756 | `4^(-5)` | `9.77e-04` |
| 512 | 10 | 12.4632 | 12.8194 | `4^(-10)` | `9.54e-07` |
| 512 | 20 | 24.1197 | 25.9854 | `4^(-20)` | `9.09e-13` |
| 512 | 40 | 54.9810 | 54.8810 | `4^(-40)` | `8.27e-25` |
| 1024 | 1 | 7.3067 | 7.1480 | `4^(-1)` | `2.50e-01` |
| 1024 | 5 | 29.9326 | 33.4037 | `4^(-5)` | `9.77e-04` |
| 1024 | 10 | 60.8362 | 65.8684 | `4^(-10)` | `9.54e-07` |
| 1024 | 20 | 119.7608 | 124.8261 | `4^(-20)` | `9.09e-13` |
| 1024 | 40 | 257.6223 | 257.4274 | `4^(-40)` | `8.27e-25` |

## Thí nghiệm 4: So sánh có / không có sàng số nguyên tố nhỏ ≤ 97 (100 ứng viên lẻ × 31 lượt)

| Kích thước (bit) | Số ứng viên | Loại bởi sàng | Tỷ lệ loại (%) | Không sàng — Trung vị (ms) | Có sàng — Trung vị (ms) | Hệ số tăng tốc |
|---:|---:|---:|---:|---:|---:|---:|
| 256 | 100 | 68 | 68.0% | 88.8498 | 65.9695 | 1.35x |
| 512 | 100 | 75 | 75.0% | 168.1590 | 76.5227 | 2.2x |
| 1024 | 100 | 78 | 78.0% | 899.9521 | 404.1989 | 2.23x |
