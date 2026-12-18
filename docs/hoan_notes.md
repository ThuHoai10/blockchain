# Ghi chú bàn giao — Thành viên 2 (Đặng Huy Hoán, Nhóm 5 - 65KTPM)

Nhánh Git: `feat/hoan-primality-test` (tạo từ `main` mới nhất tại `89ab692`).

## 1. Danh sách tệp đã thêm mới
- `modules/math_utils.py`: Cài đặt `gcd`, `extended_gcd` (dạng lặp, hỗ trợ ≥ 2048 bit), `mod_inverse` (kèm bí danh `modular_inverse`). Không dùng `math.gcd` hay `pow`.
- `modules/primality_test.py`: Cài đặt `decompose_n_minus_1`, `choose_random_base`, `miller_rabin_single_round`, `is_probable_prime(n, k=40, ...)`, `miller_rabin_detailed(n, k=40, ...)`. Dùng chung `mod_pow` từ `modules/modular_arithmetic.py`.
- `primality.html`, `static/primality.js`, `static/primality.css`: Trang giao diện **Primality Test (FR-02)** đồng bộ giao diện với RSA Lab.
- `tests/test_math_utils.py`, `tests/test_primality.py`, `tests/test_primality_ui.js`: Bộ kiểm thử đơn vị Python (`unittest`), API `/api/primality` và kiểm thử logic giao diện Node.js.
- `benchmarks/benchmark_primality.py`: Kịch bản đo hiệu năng 31 lượt/cấu hình bằng `time.perf_counter_ns()`, xuất CSV/JSON/Markdown vào `docs/benchmarks/`.
- `docs/benchmarks/*`: Các tệp CSV (`exp1..exp4`), `benchmark_results.json`, `benchmark_summary.md`, 4 biểu đồ PNG và lưu đồ `flowchart_miller_rabin.png`.
- `docs/tools/draw_flowchart.py`, `docs/tools/plot_benchmarks.py`, `docs/tools/build_report_tv2.py`: Script phụ trợ vẽ biểu đồ và sinh/kiểm chứng báo cáo (chỉ dùng `matplotlib` / `python-docx` ở đây, không import trong mã sản phẩm).
- `docs/BaoCao_TV2_DangHuyHoan.docx`: Báo cáo học thuật riêng của Thành viên 2 sẵn sàng ghép vào báo cáo chung của nhóm.
- `docs/hoan_notes.md`: Tệp ghi chú này.

## 2. Danh sách tệp hiện có được sửa tối thiểu
- `rsa_core.py`: Thay các định nghĩa nội bộ `gcd`, `extended_gcd`, `modular_inverse`, `is_probable_prime` bằng lệnh chuyển tiếp sang `modules/math_utils.py` và `modules/primality_test.py` (giữ nguyên mặc định `rounds=32`, bí danh `modular_inverse` và `pow_function=mod_pow` để tương thích 100% với TV1, TV3, TV4).
- `server.py`: Bổ sung API `POST /api/primality` cùng hàm kiểm tra đầu vào `_parse_primality_request` và chuẩn hóa chuỗi số lớn `_serialize_primality_result`.
- `index.html`: Gắn liên kết CSS `static/primality.css` và thanh điều hướng 2 mục (`RSA Demo` / `Primality Test`) trên `topbar`. Không chỉnh sửa `static/app.js`, `static/style.css` hay `modules/prime_generation.py`.

## 3. Hướng dẫn chạy code, kiểm thử và benchmark

### Chạy giao diện web demo
```powershell
$env:PYTHONUTF8='1'
python server.py
```
Mở trình duyệt tại:
- Trang chính RSA Lab: `http://127.0.0.1:8000/index.html`
- Trang kiểm tra nguyên tố (FR-02): `http://127.0.0.1:8000/primality.html`

### Chạy toàn bộ bộ kiểm thử (cổng 8000 cần đang trống)
```powershell
python -m unittest discover -s tests -v
node --test tests/test_ui.js tests/test_primality_ui.js
```

### Chạy lại Benchmark Giai đoạn 2 và vẽ biểu đồ (tùy chọn)
```powershell
$env:PYTHONUTF8='1'
python benchmarks/benchmark_primality.py
python docs/tools/plot_benchmarks.py
```

### Tạo lại và kiểm tra báo cáo Word (.docx)
```powershell
$env:PYTHONUTF8='1'
python docs/tools/build_report_tv2.py
```
