# Bàn giao TV4 — Dương Văn Hưng

Các mục 1–18 ghi nhận đợt hoàn thiện module/API/benchmark. **Mục 19** ghi nhận
giao diện Light Dashboard mới nhất, thay cho giao diện tối trong ảnh đợt trước.

## 1. Thành viên và mốc mã nguồn

- Nhóm 5, đề tài: Viết chương trình sinh số nguyên tố lớn và tạo cặp khóa RSA.
- Thành viên: Dương Văn Hưng; tài khoản GitHub: HungDuong.
- Nhánh: `feature/hung-chapter3-completion`, tạo từ `origin/main` tại `a9f40ca`.
- Commit cũ `ba625e0` đã thuộc main qua PR #1. Đối chiếu với main mới: module TV4 và luồng so sánh ban đầu vẫn có; main đã thêm bộ sinh số nguyên tố TV1, module số học/Miller–Rabin và trang Primality Test của TV2, bộ sinh/kiểm định khóa của TV3.
- Baseline chạy trước khi sửa: **40 Python test và 5 JavaScript test đạt**.
- Tất cả thay đổi lần này được commit bằng danh tính Git `HungDuong <hungduong18bn@gmail.com>`.

## 2. Phạm vi Chương III và mức đáp ứng

| Mục | Phần triển khai để viết báo cáo | Mức đáp ứng |
|---|---|---|
| 3.3.4 | `modules/rsa_crypto.py`: chuyển UTF-8, RSA từng byte, kiểm tra bản mã và khôi phục văn bản | Đã triển khai và kiểm thử đơn vị, tích hợp 4 cỡ khóa |
| 3.4.1 | `server.py`: POST API, kiểm tra JSON/kiểu/trường, đo thời gian, JSON UTF-8 và HTTP 200/400/404/500 | Đã kiểm thử HTTP thật; bảo toàn hợp đồng API TV2 |
| 3.4.2 | `index.html`, `static/app.js`, `static/style.css`: luồng thao tác, BigInt, bảng metrics, biểu đồ, sao chép, xử lý lỗi | Đã kiểm thử logic và Chrome thật, desktop/mobile |

Không thay đổi thuật toán của TV1–TV3. `rsa_core.py`, `modules/modular_arithmetic.py`,
`modules/prime_generation.py`, `modules/primality_test.py`, `modules/math_utils.py`,
`modules/rsa_keygen.py`, `primality.html`, `static/primality.js`, `static/primality.css`
và các benchmark/tài liệu/test của thành viên khác đều giữ nguyên trong nhánh này.
File tích hợp dùng chung `server.py` chỉ bổ sung kiểm tra body, các nhánh RSA, metrics và xử lý lỗi;
không thay logic/serializer của `/api/primality`. CSS bổ sung cho khu vực RSA; chỉnh mobile mới được giới hạn bằng `.rsa-demo`.

## 3. Danh sách file thay đổi

File chỉnh sửa:

- `.gitignore`: bỏ qua `.tools/` dùng tạm cho dependency/cache công cụ.
- `modules/rsa_crypto.py`: thông báo lỗi UTF-8 đầu vào và docstring kiểm tra khóa.
- `server.py`: kiểm tra request và đo mã hóa/giải mã.
- `index.html`, `static/app.js`, `static/style.css`: bit chính xác, số liệu thật, biểu đồ CSS, clipboard và quản lý trạng thái.
- `tests/test_crypto.py`, `tests/test_server.py`, `tests/test_ui.js`: mở rộng, giữ lại các test cũ.
- `README.md`: cập nhật nhỏ trong phần TV4, lệnh test, benchmark và minh chứng.

File mã nguồn/cấu hình tạo mới:

- `benchmarks/benchmark_rsa_crypto.py`.
- `tests/test_benchmark_rsa_crypto.py`.
- `docs/tools/plot_rsa_crypto.py`.
- `docs/tools/draw_rsa_diagrams.py`.
- `docs/tools/capture_tv4_evidence.py`.
- `docs/tools/requirements_tv4.txt` (dependency tùy chọn, không dùng trong website).
- `docs/hung_tv4_notes.md`, `docs/evidence/tv4/README.md`.

File dữ liệu tạo mới được phân loại ở mục 15–16: 3 CSV, 1 JSON benchmark, 1 bản tổng hợp Markdown,
5 biểu đồ PNG, 4 sơ đồ với mỗi sơ đồ có PNG/SVG/Mermaid; 12 ảnh minh chứng,
2 log text và 1 JSON kiểm tra trình duyệt. Không commit môi trường ảo, package, cache hay thông tin xác thực.

## 4. Chức năng hoàn thiện

- Dùng nguyên RSA textbook từng byte và `mod_pow` tự cài; giữ chữ ký hàm và import từ `rsa_core`.
- Nhận văn bản ASCII, tiếng Việt, chữ số, ký tự đặc biệt, emoji, nhiều dòng, khoảng trắng; từ chối chuỗi rỗng theo quy ước cũ.
- Kiểm tra cấu trúc khóa, số nguyên, miền bản mã, miền byte và tính hợp lệ UTF-8.
- Hiển thị bit p/q/n từ chuỗi thập phân qua BigInt; không đưa số nguyên lớn qua Number.
- API bổ sung metrics nhưng giữ nguyên trường `ciphertext` và `message`.
- Bảng thực nghiệm và biểu đồ thời gian tự cập nhật từ backend.
- Sao chép khóa, bản mã, văn bản giải mã; xử lý trường hợp trình duyệt từ chối clipboard.
- Benchmark độc lập, chế độ full/quick, dữ liệu thống kê và công cụ vẽ/chụp có thể tái chạy.

## 5. Những lỗi đã phát hiện và sửa

| Lỗi trước đây | Cách sửa và kiểm chứng |
|---|---|
| `p.length * 4`, `q.length * 4` nhầm thập phân với hex | BigInt rồi đổi nhị phân, test cả 4 cỡ khóa và ảnh thật |
| JSON null/list/number/string/boolean gây gọi `.get()` trên kiểu không đúng | Chặn body không phải object, trả 400 JSON trên cả 4 route |
| `int(512.5)` âm thầm thành 512 | Chỉ nhận int hợp lệ hoặc chuỗi chữ số; loại cả boolean và float 512.0 |
| Thiếu trường request chưa có thông báo nhất quán | Kiểm tra tên trường trước khi gọi module |
| Unicode surrogate lẻ không thể mã hóa UTF-8 | Đổi `UnicodeEncodeError` thành `ValueError` rõ nghĩa |
| Lỗi nội bộ có thể làm mất phản hồi JSON | HTTP 500 thông báo chung, traceback chỉ ở terminal; kiểm thử bằng fault injection |
| Sinh khóa mới thất bại còn hiển thị khóa cũ | Xóa khóa, bản mã, văn bản và metrics ngay khi bắt đầu sinh khóa |
| Lỗi lần giải mã mới có thể khiến người dùng nhìn metrics cũ | Xóa metrics giải mã/tổng và văn bản cũ trước yêu cầu |
| Clipboard từ chối tạo promise lỗi chưa được xử lý | Bắt lỗi và hiện hướng dẫn sao chép thủ công |
| API test chiếm cổng 8000 | Dùng ThreadingHTTPServer với cổng 0 do hệ điều hành cấp |

## 6. Hoạt động của module mã hóa — mục 3.3.4

`encrypt_text(message, public_key)` nhận chuỗi và dictionary có `n`, `e`.
Khóa API dùng chuỗi thập phân để JavaScript không mất chính xác; module cũng nhận số nguyên Python.
`_integer` loại boolean, float, chuỗi không phải chữ số ASCII. `_read_key` yêu cầu n > 255 và e > 0.
Đây là kiểm tra cấu trúc/miền, không chứng minh một khóa tùy ý là khóa RSA hợp lệ.

Văn bản được mã hóa thành UTF-8. Mỗi byte m nằm trong 0..255; do n > 255 nên m < n.
Hàm tính `c = mod_pow(m, e, n)` và chuyển kết quả sang chuỗi thập phân. Kết quả là một danh sách
có số phần tử đúng bằng số byte UTF-8. Không dùng thư viện RSA, padding hoặc Python pow trong mã sản phẩm.

Ví dụ khóa mẫu n=3233, e=17: byte 65 của chữ A cho bản mã `['2790']`.
Số phép nhân modulo của mỗi byte tỷ lệ với log e; chi phí mỗi phép nhân phụ thuộc kích thước số nguyên.

## 7. Hoạt động của module giải mã — mục 3.3.4

`decrypt_text(ciphertext, private_key)` nhận danh sách không rỗng và dictionary có n, d.
Mỗi phần tử phải là số nguyên/chuỗi thập phân, nằm trong `0 <= c < n`.
Hàm tính `m = mod_pow(c, d, n)`, yêu cầu m <= 255 rồi ghép vào bytearray.
Toàn bộ bytearray được decode UTF-8 nghiêm ngặt; byte không hợp lệ hoặc UTF-8 hỏng đều báo ValueError.
Khóa mẫu d=2753 khôi phục 2790 về 65, tức chữ A.

Không giả định dùng sai khóa luôn lỗi UTF-8: đôi khi vẫn có văn bản hợp lệ nhưng sai nội dung.
Vì vậy giao diện còn đối chiếu chính xác với thông điệp đã lưu lúc mã hóa.
Khoảng trắng và xuống dòng được giữ nguyên, không trim hay chuẩn hóa Unicode.

Vị trí đọc để bảo vệ: `modules/modular_arithmetic.py:4` (`mod_pow`),
`modules/rsa_crypto.py:28` (`encrypt_text`), `modules/rsa_crypto.py:43` (`decrypt_text`).

## 8. Tổ chức REST API — mục 3.4.1

| Route POST | Request | Response thành công |
|---|---|---|
| `/api/keygen` | `bits`: 512/768/1024/2048 hoặc chuỗi chữ số tương ứng; bỏ qua dùng 512 | public_key, private_key, details của TV3, gồm generation_time_ms |
| `/api/encrypt` | message, public_key với n/e | ciphertext và metrics |
| `/api/decrypt` | ciphertext, private_key với n/d | message và metrics |
| `/api/primality` | number, k, use_small_primes theo TV2 | Giữ nguyên định dạng của TV2 |

Body phải là object JSON. Trường thiếu, giá trị/kiểu sai, JSON hỏng trả 400.
POST tới route không tồn tại trả 404 JSON. Lỗi ngoài dự kiến trả 500 JSON thông báo chung;
chi tiết chỉ ghi log terminal. Thành công trả 200. Header API là `application/json; charset=utf-8`.
Máy chủ vẫn dùng thư viện chuẩn, HOST=127.0.0.1, PORT=8000; không thêm framework hoặc CSDL.

Các trường cũ không bị đổi tên. Ví dụ response mã hóa có hình thức
`{"ciphertext": ["2790"], "metrics": {...}}`. Dấu `...` chỉ minh họa cấu trúc, không phải dữ liệu thực nghiệm.

## 9. Tích hợp giao diện — mục 3.4.2

Giữ giao diện HTML/CSS/JavaScript đang được nhóm tích hợp. Luồng sinh khóa → mã hóa → giải mã
được điều khiển bởi currentKeys/currentCipher và cờ operationBusy. Trong lúc chờ, khóa các thao tác
không tương thích để không trộn kết quả của hai yêu cầu. Mỗi lần mã hóa chụp message trước khi await,
lưu lại để so sánh; sửa textarea sau đó không làm đổi thông điệp đối chiếu.

Sinh khóa mới xóa khóa và mọi kết quả cũ. Mã hóa mới xóa bản mã/văn bản/metrics cũ nhưng giữ khóa.
Giải mã mới xóa phần giải mã/tổng; dữ liệu lần mã hóa tương ứng vẫn giữ.
Lỗi mạng, HTTP, JSON phản hồi hoặc clipboard đều được thông báo; các nút được mở lại trong finally.

BigInt tính bit p/q/n từ chuỗi thập phân; 0 có 0 bit, đầu vào không hợp lệ bị từ chối.
Các số lớn vẫn hiển thị dưới dạng chuỗi. Bảng metrics và biểu đồ CSS cập nhật từ cùng phép đo backend,
có nhãn ms; dấu — thể hiện chưa có dữ liệu. Khu vực kết quả giữ xuống dòng và cuộn số dài để không tràn bố cục.

## 10. Định nghĩa các thông số thực nghiệm

| Thông số | Ý nghĩa |
|---|---|
| key_bits | bit_length của n, không phải số chữ số thập phân |
| character_count | len(message) của Python: số Unicode code point, khác JS string.length và khác grapheme |
| utf8_byte_count | len(message.encode('utf-8')) |
| ciphertext_count | Số phần tử danh sách bản mã, bằng utf8_byte_count trong mô hình này |
| generation_time_ms | Thời gian sinh khóa do module TV3 trả sẵn |
| encryption_time_ms | Thời gian gọi encrypt_text, gồm kiểm tra/chuyển UTF-8/mod_pow/chuyển chuỗi |
| decryption_time_ms | Thời gian gọi decrypt_text, gồm kiểm tra/mod_pow/ghép byte/decode UTF-8 |
| Tổng mã hóa + giải mã | Tổng hai thời gian module, không gồm sinh khóa |
| ciphertext_json_bytes | Trong benchmark: byte của JSON mảng chuỗi, separators=(',', ':'), không vỏ HTTP |

Đồng hồ là time.perf_counter; không đo thời gian HTTP, serialize metrics hoặc render trang.
Đây là thời gian toàn bộ lời gọi module, không phải chỉ riêng phép mod_pow.
Thời gian giao diện làm tròn 3 chữ số sau dấu phẩy; tổng tính trước khi làm tròn nên có thể lệch 0.001 ms
so với cộng hai số đã hiển thị. Dữ liệu JSON benchmark giữ độ chính xác của mẫu đo.

## 11. Chạy website

```powershell
$env:PYTHONUTF8='1'
python server.py
```

Mở `http://127.0.0.1:8000`. Chọn cỡ khóa, sinh khóa, nhập thông điệp rồi mã hóa/giải mã.
Website không cần package ngoài. Google Fonts là import tùy chọn có từ main; khi không tải được,
trình duyệt dùng font dự phòng. Không thêm CDN hoặc thư viện frontend.

Trong môi trường thực hiện, alias `python` của Windows chưa chạy được nên đã dùng executable thật:
`C:\Users\Admin\AppData\Roaming\uv\python\cpython-3.14.6-windows-x86_64-none\python.exe`.
Đó là vấn đề PATH của máy, không phải dependency website.

## 12. Chạy kiểm thử

```powershell
python -m unittest discover -v
node --test tests/test_ui.js tests/test_primality_ui.js
```

Test API Python dùng HTTP thật trên cổng động, không cần dừng server đang chạy cổng 8000.
Test sinh khóa 2048 bit là kiểm thử tích hợp thực, nằm trong suite mặc định; không có ngưỡng thời gian cứng.
Test JavaScript dùng DOM/fetch fixtures để kiểm tra logic, tách biệt với bộ ảnh Chrome thật.

## 13. Chạy benchmark, vẽ biểu đồ và tái tạo minh chứng

```powershell
python -m benchmarks.benchmark_rsa_crypto
python -m benchmarks.benchmark_rsa_crypto --runs 7 --message-key-bits 1024
python -m benchmarks.benchmark_rsa_crypto --quick --output .tools/quick_rsa_crypto
```

Full mặc định 5 lượt/cấu hình; quick mặc định 2 lượt, khóa 512/1024, độ dài 16/32 byte.
`--runs` ghi đè số lượt; luôn warm-up 1 vòng/cấu hình. Chế độ quick đã chạy thử thành công,
ghi riêng trong .tools để không ghi đè kết quả full dùng báo cáo. Sinh khóa chỉ là bước chuẩn bị,
mỗi cỡ khóa tái sử dụng một cặp trong toàn bộ các phép đo.

Dependency báo cáo tùy chọn:

```powershell
python -m pip install -r docs/tools/requirements_tv4.txt
python docs/tools/plot_rsa_crypto.py
python docs/tools/draw_rsa_diagrams.py
python docs/tools/capture_tv4_evidence.py
```

Đã dùng matplotlib 3.11.2 và Playwright 1.66.0, cài cục bộ trong `.tools/deps` bị Git bỏ qua.
Trên môi trường bị hạn chế ghi thư mục người dùng, đặt PYTHONPATH đến `.tools/deps` và
MPLCONFIGDIR đến `.tools/matplotlib`. Công cụ chụp mặc định dùng Chrome Windows, cho phép --browser.
Nó chạy entry point `server.py`, cần cổng 8000 trống, tự dừng đúng subprocess do nó tạo.

## 14. Kết quả kiểm thử và kiểm tra tích hợp thực tế

| Nhóm | Baseline | Sau hoàn thiện | Thất bại/bỏ qua |
|---|---:|---:|---:|
| unittest Python | 40 đạt | 56 đạt | 0/0 |
| Node.js (RSA + Primality UI) | 5 đạt | 10 đạt | 0/0 |

Python bao phủ mod_pow, khóa mẫu, nhiều loại văn bản, surrogate lẻ, dữ liệu sai,
khóa/bản mã sai, miền byte, UTF-8 hỏng, round-trip 4 cỡ khóa, API 200/400/404/500,
metrics và công cụ benchmark. Các suite math_utils, primality và keygen hiện có đều đạt.
Không xóa test cũ; test lỗi sinh khóa trong UI được khởi tạo lại khóa cho từng trường hợp độc lập,
vì quy tắc mới là xóa khóa cũ ngay khi bắt đầu lần sinh mới.

Chrome 158.0.8127.109 headless đã kiểm tra cả 4 cỡ khóa với thông điệp
“Xin chào Hưng! 😀” kèm dòng “RSA 0123 @#”. Đã kiểm tra bit p/q/n, số code point/byte,
giải mã khớp dù textarea thay đổi, lỗi thông điệp rỗng và xóa metrics cũ.
Màn hình 390 px không tràn ngang; không có JavaScript pageerror.
Trang TV2 kiểm tra 1009 là số nguyên tố xác suất và 561 là hợp số.
Việc sinh p/q được kiểm tra gián tiếp qua sinh khóa thật; không có trang sinh prime riêng trên main hiện tại.

Log và ảnh ở `docs/evidence/tv4/`; `git diff --check` không có lỗi whitespace.

## 15. Kết quả benchmark thực tế

Môi trường: Windows 11 build 26300, Python 3.14.6, Intel64 Family 6 Model 186 Stepping 3,
12 CPU logic. Full: 15 cấu hình × 5 lượt = **75 vòng đo**, cộng 15 vòng warm-up;
toàn bộ khôi phục đúng thông điệp. Đo theo byte UTF-8, không tính sinh khóa.

Cùng thông điệp “Xin chào Hưng!” (14 code point, 16 byte):

| Bit khóa | Mã hóa TB (ms) | Giải mã TB (ms) | Tổng TB (ms) |
|---:|---:|---:|---:|
| 512 | 0.2110 | 11.8212 | 12.0322 |
| 768 | 0.4621 | 34.0866 | 34.5487 |
| 1024 | 0.4401 | 59.6410 | 60.0810 |
| 2048 | 1.0898 | 368.3153 | 369.4050 |

Khóa 1024 bit, thông điệp ASCII có số byte chính xác:

| Byte | Phần tử bản mã | JSON mã (byte) | Mã hóa TB (ms) | Giải mã TB (ms) |
|---:|---:|---:|---:|---:|
| 16 | 16 | 4977 | 0.3595 | 51.8175 |
| 32 | 32 | 9953 | 0.6853 | 103.8735 |
| 64 | 64 | 19905 | 1.3842 | 208.4985 |
| 128 | 128 | 39808 | 2.7679 | 420.3514 |
| 256 | 256 | 79617 | 5.3286 | 851.2694 |

Cả 6 loại văn bản đều khớp. Emoji mẫu có 3 code point nhưng 12 byte và 12 phần tử mã.
Giải mã tốn thời gian hơn mã hóa trong lần đo này. Khối lượng xử lý tăng theo số byte;
không kết luận thời gian tăng đơn điệu với mọi cỡ khóa: riêng mã hóa 768 bit đo cao hơn 1024 bit,
phản ánh nhiễu chạy và đặc điểm khóa. Chỉ đo một cặp khóa mỗi kích thước, không suy rộng sang mọi máy.

Toàn bộ CSV chứa mean/min/max/median/stdev, JSON giữ từng mẫu, môi trường, cấu hình và hash nguồn:

- `docs/benchmarks/tv4_rsa_crypto/key_size_results.csv`.
- `docs/benchmarks/tv4_rsa_crypto/message_length_results.csv`.
- `docs/benchmarks/tv4_rsa_crypto/text_type_results.csv`.
- `docs/benchmarks/tv4_rsa_crypto/benchmark_results.json`.
- `docs/benchmarks/tv4_rsa_crypto/benchmark_summary.md`.

## 16. Biểu đồ, sơ đồ và ảnh minh chứng

Trong `docs/benchmarks/tv4_rsa_crypto/`:

- `chart_encryption_by_key_size.png`.
- `chart_decryption_by_key_size.png`.
- `chart_encryption_decryption_comparison.png`.
- `chart_message_length.png`.
- `chart_ciphertext_size.png`.
- `flowchart_encryption.mmd/.png/.svg`.
- `flowchart_decryption.mmd/.png/.svg`.
- `flowchart_api_validation.mmd/.png/.svg`.
- `sequence_web_api_rsa.mmd/.png/.svg`.

Biểu đồ dùng số liệu JSON thật, font DejaVu Sans hỗ trợ tiếng Việt, 240 dpi.
Sơ đồ dùng công cụ vẽ xác định matplotlib ở 220 dpi, có nguồn Mermaid để chỉnh sửa; không dùng ảnh AI.
Danh mục 12 ảnh trình duyệt và 2 log thực nằm ở `docs/evidence/tv4/README.md`.
Ảnh `08_test_results.png` là trình duyệt hiển thị log thật của hai lệnh test, không phải ảnh terminal.

## 17. Hạn chế và việc còn lại

- RSA textbook từng byte không padding, không xác thực; lộ cấu trúc dữ liệu, không dùng bảo vệ dữ liệu thật.
- Kiểm tra khóa nhập chỉ xác nhận kiểu và miền; không chứng minh cặp khóa toán học bất kỳ là đúng.
- Sai khóa đôi khi vẫn cho UTF-8 hợp lệ; đối chiếu thông điệp giúp minh họa tính đúng đắn, không phải cơ chế xác thực.
- Số ký tự là code point, không phải số ký tự nhìn thấy khi dùng emoji ghép hoặc dấu tổ hợp.
- Benchmark một máy, một khóa/cỡ, 5 lượt; nhiễu tác vụ nền và randomness ảnh hưởng số liệu.
- UI giới hạn textarea 160 UTF-16 code unit theo thuộc tính HTML có sẵn. Benchmark chạy độc lập đến 256 byte nên không bị giới hạn này.
- Trình duyệt đã kiểm tra Chrome headless; chưa kiểm tra thủ công Firefox/Safari hay người dùng thao tác trực tiếp.
- Google Fonts tùy chọn có từ main; khi offline dùng font dự phòng, các phép mật mã không gọi API bên ngoài.
- Website vẫn là demo localhost dùng http.server và không phải dịch vụ triển khai công khai.
- Không có hạng mục code/minh chứng bắt buộc nào còn thiếu trong phạm vi TV4. Nhóm trưởng cần review và quyết định merge PR; TV4 không tự merge.

## 18. Commit và gợi ý nội dung báo cáo

- `f571e23` — `fix(tv4): validate RSA requests and complete demo metrics`.
- `0ebfe9c` — `test(tv4): expand crypto API and UI regression coverage`.
- `b22f92a` — `perf(tv4): add reproducible RSA crypto benchmarks`.
- `0252254` — `docs(tv4): add measured results diagrams and browser evidence`.

Mục 3.3.4 nên trình bày hợp đồng hai hàm, chuyển UTF-8, công thức RSA từng byte, kiểm tra lỗi,
ví dụ 65 ↔ 2790 và sơ đồ mã hóa/giải mã; tham chiếu test_crypto.

Mục 3.4.1 nên trình bày cấu trúc handler, bảng POST API, kiểm tra object JSON/kiểu/trường,
quy tắc HTTP/UTF-8, thời điểm đo perf_counter và sơ đồ xử lý đầu vào; tham chiếu test_server.

Mục 3.4.2 nên trình bày bố cục được tích hợp từ demo nhóm, quản lý trạng thái và dữ liệu ban đầu,
BigInt, bảng số liệu, biểu đồ CSS, xử lý lỗi/sao chép và sơ đồ tuần tự; chèn ảnh sinh khóa,
ảnh round-trip và bảng metrics. Các số liệu benchmark ở mục 15 có thể dùng làm dữ liệu dẫn chứng,
đồng thời ghi phương pháp đo và hạn chế khi ghép sang chương đánh giá thực nghiệm của nhóm.

## 19. Cải tiến UI/UX: RSA Light Dashboard

### Phạm vi và hướng thiết kế

Thực hiện tiếp trên `feature/hung-chapter3-completion` vì PR #4 vẫn đang chờ review.
Giữ nguyên toàn bộ commit đợt trước; không tạo PR trùng lặp.
Thiết kế sáng phục vụ demo và trình chiếu: nền #F4F7FB, panel trắng, xanh dương #2563EB,
chữ chính #172033, thành công xanh lá và lỗi/cảnh báo có màu riêng.
Các màu được khai báo bằng CSS variables; font hệ thống Segoe UI/sans-serif hỗ trợ tiếng Việt.
Không thêm framework, font ngoài hoặc dependency mạng cho trang RSA.

Tham khảo ngày 18/12/2026:

- [Tabler repository](https://github.com/tabler/tabler) và [dashboard demo](https://preview.tabler.io/): tham khảo phân cấp nội dung, spacing, khối số liệu và bảng.
- [Bootstrap repository](https://github.com/twbs/bootstrap) và [Dashboard example](https://getbootstrap.com/docs/5.3/examples/dashboard/): tham khảo điều hướng gọn, bố cục responsive.
- [Bootstrap Forms](https://getbootstrap.com/docs/5.3/forms/overview/): tham khảo nhãn, hướng dẫn nhập, trạng thái disabled và khả năng tiếp cận điều khiển.

Chỉ tham khảo nguyên tắc bố cục; HTML/CSS là thiết kế riêng cho luồng RSA của nhóm,
không sao chép template hay đưa Bootstrap/Tabler vào ứng dụng.

### Bố cục và trải nghiệm sử dụng

1. Thanh điều hướng trắng, tên RSA Lab và đường dẫn RSA/Primality Test giữ nguyên đích.
2. Tiêu đề gọn và các liên kết bước: sinh khóa → mã hóa/giải mã → quan sát kết quả.
3. Sinh khóa ở vị trí đầu; chọn bit, nút sinh, thời gian và bit p/q/n nằm cùng khu vực.
4. Khóa công khai và khóa riêng cân đối; khóa riêng được thu gọn mặc định, có nút hiện/ẩn với aria-expanded. Đây chỉ là thao tác hiển thị, không phải bảo vệ khóa trong trình duyệt.
5. Vùng nhập và vùng bản mã/văn bản khôi phục đặt cạnh nhau trên desktop, xếp dọc trên mobile.
6. Bộ đếm trực tiếp dùng Array.from để đếm code point và TextEncoder để đếm byte UTF-8. Đây là số liệu ô nhập hiện tại; bảng thực nghiệm tiếp tục dùng metrics backend của thông điệp đã mã hóa.
7. Bản mã có vùng cuộn và nút mở rộng/thu gọn, không cắt số hoặc làm tròn. Sao chép lấy đầy đủ danh sách chuỗi gốc.
8. Đối chiếu có dấu tích và thông báo “Thông điệp khôi phục khớp với thông điệp ban đầu.”; không khớp có dấu !, nền cảnh báo và không báo thành công.
9. Thẻ số liệu lớn hiển thị bit khóa, thời gian mã hóa/giải mã; bảng chứa byte, code point, phần tử bản mã, sinh khóa, tổng và đối chiếu.
10. Biểu đồ CSS dùng xanh dương cho mã hóa, xanh lá cho giải mã; cùng thang đo, tỷ lệ không áp mức tối thiểu giả cho thanh nhỏ.
11. Thông báo trạng thái dễ thấy khi cuộn, xử lý lỗi API/mạng/clipboard; khóa các thao tác không tương thích khi bận. Các nút có aria-busy, focus rõ và nhãn tiếng Việt.
12. Có liên kết bỏ qua điều hướng, cấu trúc heading/label/region cho bàn phím và công nghệ hỗ trợ. Giữ cảnh báo RSA textbook học tập.

### File thay đổi

| File | Thay đổi |
|---|---|
| `index.html` | Tổ chức lại dashboard sáng, giữ ID và luồng API, thêm nhãn/điều khiển UX |
| `static/rsa-light.css` (mới) | CSS chỉ dành cho `.rsa-demo`, không import tài nguyên ngoài |
| `static/app.js` | Đếm văn bản, ẩn/hiện khóa, mở rộng bản mã, đối chiếu rõ ràng, trạng thái và aria |
| `tests/test_ui.js` | Giữ mục tiêu test cũ, cập nhật thông báo mới; bổ sung 4 test UX |
| `docs/tools/capture_rsa_light_ui.py` (mới) | Kiểm tra Chrome và tạo 9 ảnh trong thư mục riêng |
| `docs/tools/capture_tv4_evidence.py` | Điều chỉnh selector/thông báo để công cụ cũ vẫn tương thích giao diện mới |
| `docs/evidence/tv4/light_ui/` (mới) | 9 ảnh, README, JSON trình duyệt và 2 log kiểm thử |
| `docs/hung_tv4_notes.md` | Mục bàn giao UI/UX này |

`static/style.css` và toàn bộ stylesheet/HTML/JavaScript Primality Test được giữ nguyên.
RSA chỉ nạp stylesheet mới; không có xung đột cascade với TV2. Computed styles của mọi phần tử
trang TV2 trước/sau được đối chiếu trên Chrome ở 1440×900 và không thay đổi.
Không sửa `server.py`, `rsa_core.py`, các module mật mã, thuật toán, định dạng API hoặc bộ benchmark.
Giá trị n/p/q/d và bản mã tiếp tục ở dạng chuỗi/BigInt, không đổi sang JavaScript Number.

### Kiểm thử thực tế

- Baseline trước cải tiến UI: 56 Python và 10 JavaScript test đạt.
- Sau cải tiến: **56 Python, 14 JavaScript test đạt; 0 lỗi, 0 bỏ qua**.
- Trong quá trình chạy có một lần lỗi kết nối Windows WinError 10053 ở test API 404 vốn có. Test riêng và toàn bộ suite chạy lại đều đạt; không sửa backend hoặc bỏ test để che lỗi.
- Chrome headless: round-trip thật cả 512/768/1024/2048 bit với tiếng Việt, emoji và nhiều dòng; bit p/q/n và các bộ đếm đúng.
- Sao chép khóa công khai/riêng, bản mã và văn bản được đọc lại từ clipboard thật. Windows có thể đổi LF thành CRLF; chỉ test clipboard chuẩn hóa khác biệt xuống dòng này.
- Đã kiểm tra nút ẩn/hiện, mở rộng/thu gọn, thông điệp sau giải mã khớp dù ô nhập đã sửa, lỗi chuỗi rỗng xóa dữ liệu cũ, nhánh lỗi clipboard bị từ chối.
- Không có request bên ngoài localhost ở RSA. Không có pageerror; console HTTP 400 của case nhập rỗng là có chủ đích, không phải lỗi JavaScript.
- Responsive: 1920×1080, 1440×900, 1366×768, 768×1024, 390×844 và 375×812; không tràn ngang ngay cả khi hiện khóa riêng 2048 bit.
- Điều hướng TV2 đúng, 1009/561 cho kết quả nguyên tố xác suất/hợp số. Kiểu hiển thị TV2 không đổi.
- Đã quan sát ảnh desktop, mobile, lỗi và kết quả khớp; ảnh gốc có độ phân giải đủ đưa vào báo cáo.

### Ảnh và cách tái tạo

Tất cả ảnh mới nằm ở `docs/evidence/tv4/light_ui/`:

- `01_initial_dashboard.png`.
- `02_key_generation.png`.
- `03_encryption.png`.
- `04_decryption_success.png`.
- `05_experiment_metrics.png`.
- `06_timing_chart.png`.
- `07_error_handling.png`.
- `08_mobile_layout.png`.
- `09_full_dashboard.png`.

Chi tiết hình, phiên bản Chrome, timestamp, kết quả và log được lưu trong README/JSON/text cùng thư mục.
Ảnh cũ trong `docs/evidence/tv4/` và toàn bộ biểu đồ benchmark không bị ghi đè.

```powershell
$env:PYTHONUTF8='1'
python server.py
# Mở http://127.0.0.1:8000/ ; Ctrl+F5 nếu trình duyệt còn giữ giao diện cũ.
```

```powershell
python -m unittest discover -v
node --test tests/test_ui.js tests/test_primality_ui.js
python docs/tools/capture_rsa_light_ui.py
```

Công cụ chụp dùng dependency Playwright tùy chọn trong requirements_tv4.txt đã có;
cần Chrome hoặc truyền --browser. Nó dùng lại server cổng 8000 nếu repo đang chạy,
hoặc tự khởi động entry point rồi chỉ dừng server do nó tạo. Ưu tiên công cụ mới để giữ bộ ảnh cũ.

Giới hạn: mới kiểm tra Chrome headless; chưa kiểm tra Safari/Firefox và trình đọc màn hình chuyên dụng.
Thời gian, khóa và bản mã trong ảnh là dữ liệu từng lần chạy, không phải số liệu chuẩn hiệu năng.
HTML vẫn giới hạn nhập 160 đơn vị UTF-16 như trước; đây không phải giới hạn thuật toán.

Các commit UI có thể tra bằng `git log --oneline 0252254..HEAD`.
PR #4 được cập nhật qua push nhánh đang mở; chờ nhóm trưởng review và quyết định merge.
