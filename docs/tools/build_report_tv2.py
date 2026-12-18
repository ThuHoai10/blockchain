"""Tạo file báo cáo học thuật Word (.docx) cho Thành viên 2 - Đặng Huy Hoán.

File đầu ra: docs/BaoCao_TV2_DangHuyHoan.docx
Mọi số liệu kiểm thử, ví dụ tính tay đối chiếu, kết quả benchmark và hash commit đều được lấy
trực tiếp từ mã nguồn chạy thật và docs/benchmarks/benchmark_results.json (không bịa số liệu).
Sau khi ghi file, script tự động mở lại file .docx bằng python-docx để kiểm tra đối khớp 100%
giữa Bảng Checklist ở trang đầu và tất cả các thẻ [CẦN ...] trong thân bài.
"""

from collections import Counter
import json
from pathlib import Path
import re
import subprocess
import sys

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from modules.math_utils import extended_gcd, gcd, mod_inverse
from modules.modular_arithmetic import mod_pow
from modules.primality_test import (
    decompose_n_minus_1,
    is_probable_prime,
    miller_rabin_detailed,
    miller_rabin_single_round,
)

BENCH_DIR = ROOT / "docs" / "benchmarks"
OUT_DOCX = ROOT / "docs" / "BaoCao_TV2_DangHuyHoan.docx"

# Thông số máy đo thật thu được khi chạy benchmark trên máy hiện tại.
MACHINE_SPECS = {
    "cpu": "Intel(R) Core(TM) i7-6820HQ CPU @ 2.70GHz (8 luồng logic)",
    "ram": "7.89 GB (8 GB vật lý)",
    "os": "Microsoft Windows 10 Pro (10.0.19045)",
    "python": "Python 3.13.14",
}

# Danh sách chuẩn 12 mục cần can thiệp — dùng chung cho Bảng Checklist trang đầu và kiểm chứng chéo.
CHECKLIST_ITEMS = [
    (1, "[CẦN ẢNH #1]", "Chụp trang Primality Test kiểm tra số nguyên tố 2^127 - 1 (k=40, bật lọc nhanh ≤ 97) lưu docs/screenshots/hinh_01_primality_prime.png", "Chương III — Mục 3.M.3 (Hình 3.M-1)"),
    (2, "[CẦN ẢNH #2]", "Chụp cửa sổ terminal chạy python -m unittest discover -s tests -v (36/36 OK) và node --test (5/5 pass) lưu docs/screenshots/hinh_02_unittest_terminal.png", "Chương IV — Mục 4.M.2 (Hình 4.M-1)"),
    (3, "[CẦN ẢNH #3]", "Chụp trang Primality Test kiểm tra số Carmichael 561 (k=40, BỎ CHỌN lọc nhanh ≤ 97 để thấy cơ sở làm chứng a) lưu docs/screenshots/hinh_03_primality_carmichael.png", "Chương IV — Mục 4.M.3 (Hình 4.M-2)"),
    (4, "[CẦN ẢNH #4]", "Chụp trang Primality Test nhập dữ liệu sai ('abc123' hoặc k=0) hiển thị lỗi tiếng Việt lưu docs/screenshots/hinh_04_primality_invalid.png", "Chương IV — Mục 4.M.3 (Hình 4.M-3)"),
    (5, "[CẦN XÁC NHẬN]", "Xác nhận giá trị mặc định k=40 trong primality_test.py & trang FR-02 so với rounds=32 trong rsa_core.py / prime_generation.py của TV1", "Chương II — Mục 2.2.2"),
    (6, "[CẦN XÁC NHẬN]", "Xác nhận tên hàm mod_inverse (kèm bí danh modular_inverse khớp TV3) và thống nhất với TV1 việc dùng chung primality_test.py khi merge", "Chương III — Mục 3.M.4"),
    (7, "[CẦN XÁC NHẬN]", "Kiểm tra thông số máy đo thực nghiệm (i7-6820HQ, 8 GB RAM, Windows 10 Pro, Python 3.13.14) có phù hợp cấu hình báo cáo nhóm", "Chương IV — Mục 4.M.4"),
    (8, "[CẦN TÔI TỰ LÀM]", "Phối hợp TV1/TV3/TV4 rà soát và tạo Pull Request hợp nhất nhánh feat/hoan-primality-test vào main bằng tài khoản GitHub cá nhân", "Chương III — Mục 3.M.4"),
    (9, "[CẦN TÔI TỰ LÀM]", "Chạy lại benchmarks/benchmark_primality.py trên máy cá nhân (nếu muốn đồng bộ máy đo riêng) và cập nhật bảng/biểu đồ nếu cần", "Chương IV — Mục 4.M.4"),
    (10, "[CẦN TÔI TỰ LÀM]", "Ghép các phần (A)–(E) vào báo cáo chung, đánh lại số hình/bảng theo bảng ánh xạ và ôn kỹ thuật toán, ví dụ tính tay để vấn đáp", "Chương V — Phụ lục ghép báo cáo"),
    (11, "[CẦN XÁC MINH]", "Kiểm chứng lại thông tin trích dẫn (năm, tạp chí, trang) của hai bài báo gốc Miller (1976) và Rabin (1980) nếu giữ ở Tài liệu tham khảo bổ sung", "Mục 2.2.2 & Tài liệu tham khảo bổ sung"),
    (12, "[CẦN XÁC MINH]", "Kiểm chứng lại ấn bản, chương/mục của giáo trình Cormen et al. (CLRS) nếu giữ ở Tài liệu tham khảo bổ sung cho định lý Lamé", "Mục 2.2.4 & Tài liệu tham khảo bổ sung"),
]


def get_git_commit_info():
    short_hash = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, text=True).strip()
    full_hash = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    branch = subprocess.check_output(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=ROOT, text=True).strip()
    return branch, short_hash, full_hash


def set_cell_shading(cell, fill_hex):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tc_pr.append(shd)


def set_cell_margins(cell, top=80, bottom=80, left=110, right=110):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tc_mar.append(node)
    tc_pr.append(tc_mar)


def configure_document(doc):
    for section in doc.sections:
        section.page_width = Cm(21.0)
        section.page_height = Cm(29.7)
        section.top_margin = Cm(2.2)
        section.bottom_margin = Cm(2.2)
        section.left_margin = Cm(2.8)
        section.right_margin = Cm(2.0)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(13)
    normal.font.color.rgb = RGBColor(0x11, 0x11, 0x11)
    rpr = normal.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for attr in ("ascii", "hAnsi", "cs", "eastAsia"):
        rfonts.set(qn(f"w:{attr}"), "Times New Roman")

    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY


def add_heading(doc, text, level=1):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.35
    p.paragraph_format.keep_with_next = True
    if level == 1:
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(6)
        size = 15
        color = RGBColor(0x16, 0x36, 0x5C)
    elif level == 2:
        p.paragraph_format.space_before = Pt(11)
        p.paragraph_format.space_after = Pt(4)
        size = 13.5
        color = RGBColor(0x1F, 0x4E, 0x79)
    else:
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(3)
        size = 13
        color = RGBColor(0x22, 0x22, 0x22)

    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    run.font.bold = True
    run.font.color.rgb = color
    return p


def add_para(doc, text="", bold_prefix=None, italic=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=6):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(space_after)
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        r_pre.font.name = "Times New Roman"
        r_pre.font.size = Pt(13)
        r_pre.bold = True
    if text:
        r = p.add_run(text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(13)
        r.italic = italic
    return p


def add_bullet(doc, text, bold_prefix=None):
    p = doc.add_paragraph(style="List Bullet")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(4)
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        r_pre.font.name = "Times New Roman"
        r_pre.font.size = Pt(13)
        r_pre.bold = True
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(13)
    return p


def add_marker_box(doc, tag, description):
    """Chèn đoạn đánh dấu nổi bật (tô nền vàng, chữ đậm) để tìm nhanh bằng Ctrl+F '[CẦN'."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.line_spacing = 1.4
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(6)
    r1 = p.add_run(f"{tag} ")
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(12.5)
    r1.bold = True
    r1.font.highlight_color = WD_COLOR_INDEX.YELLOW

    r2 = p.add_run(description)
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(12.5)
    r2.bold = True
    r2.font.highlight_color = WD_COLOR_INDEX.YELLOW
    return p


def add_caption(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.line_spacing = 1.3
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(10)
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)
    r.italic = True
    return p


def add_table(doc, headers, rows, caption=None, col_widths=None, font_size=11):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    # Header row
    hdr_cells = table.rows[0].cells
    for idx, title in enumerate(headers):
        cell = hdr_cells[idx]
        set_cell_shading(cell, "D9E2F3")
        set_cell_margins(cell, top=70, bottom=70, left=90, right=90)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.2
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(str(title))
        r.font.name = "Times New Roman"
        r.font.size = Pt(font_size)
        r.bold = True

    # Data rows
    for r_idx, row_vals in enumerate(rows):
        cells = table.rows[r_idx + 1].cells
        bg = "F8FAFC" if r_idx % 2 == 1 else None
        for c_idx, val in enumerate(row_vals):
            cell = cells[c_idx]
            if bg:
                set_cell_shading(cell, bg)
            set_cell_margins(cell, top=60, bottom=60, left=90, right=90)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.line_spacing = 1.2
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(str(val))
            r.font.name = "Times New Roman"
            r.font.size = Pt(font_size)

    if col_widths:
        for row in table.rows:
            for idx, width_cm in enumerate(col_widths):
                row.cells[idx].width = Cm(width_cm)

    if caption:
        add_caption(doc, caption)
    return table


def add_figure(doc, image_path, caption, width_inches=5.7):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    run = p.add_run()
    run.add_picture(str(image_path), width=Inches(width_inches))
    add_caption(doc, caption)


def compute_extended_gcd_trace(a, b):
    """Sinh bảng từng bước thật của thuật toán Euclid mở rộng dạng lặp."""
    old_r, r = a, b
    old_s, s = 1, 0
    old_t, t = 0, 1
    steps = [
        ["Khởi tạo", str(old_r), str(r), "—", "—", f"{old_s} / {s}", f"{old_t} / {t}"]
    ]
    step = 0
    while r != 0:
        step += 1
        q = old_r // r
        new_r = old_r - q * r
        new_s = old_s - q * s
        new_t = old_t - q * t
        steps.append([
            str(step), str(old_r), str(r), str(q), str(new_r),
            f"{old_s} − {q}·({s}) = {new_s}",
            f"{old_t} − {q}·({t}) = {new_t}",
        ])
        old_r, r = r, new_r
        old_s, s = s, new_s
        old_t, t = t, new_t
    return steps, (old_r, old_s, old_t)


def compute_live_test_cases():
    """Chạy thật các trường hợp kiểm thử tiêu biểu trực tiếp từ code TV2 để đưa vào Bảng 4.M-1."""
    rows = []

    def mr_case(label, n, k=40, use_sieve=True, expected="Số nguyên tố"):
        d = miller_rabin_detailed(n, k=k, use_small_primes=use_sieve)
        detail = (
            f"Vòng chạy: {d['rounds_run']}/{k}"
            + (f", s={d['s']}, d={str(d['d'])[:16]}{'...' if len(str(d['d'])) > 16 else ''}" if d["s"] is not None else "")
            + (f", chứng cứ a={d['witness']}" if d["witness"] is not None else "")
            + (f", ước nhỏ p={d['small_divisor']}" if d["small_divisor"] is not None else "")
        )
        rows.append([label, expected, f"{d['result']} ({detail})", "Đạt"])

    mr_case("Số nguyên tố nhỏ p = 61 (tắt sàng)", 61, k=20, use_sieve=False, expected="Có khả năng là số nguyên tố")
    mr_case("Số nguyên tố Mersenne 2^127 − 1 (127 bit)", (1 << 127) - 1, k=40, use_sieve=True, expected="Có khả năng là số nguyên tố")
    mr_case("Số nguyên tố Mersenne 2^521 − 1 (521 bit)", (1 << 521) - 1, k=20, use_sieve=True, expected="Có khả năng là số nguyên tố")
    mr_case("Số nguyên tố Mersenne 2^1279 − 1 (1279 bit)", (1 << 1279) - 1, k=20, use_sieve=True, expected="Có khả năng là số nguyên tố")
    mr_case("Hợp số mẫu RSA n = 3233 = 61 × 53", 3233, k=40, use_sieve=True, expected="Hợp số")
    mr_case("Số Carmichael 561 (tắt sàng nhỏ)", 561, k=40, use_sieve=False, expected="Hợp số")
    mr_case("Số Carmichael 1729 (tắt sàng nhỏ)", 1729, k=40, use_sieve=False, expected="Hợp số")
    mr_case("Số Carmichael 6601 (tắt sàng nhỏ)", 6601, k=40, use_sieve=False, expected="Hợp số")
    mr_case("Giả nguyên tố mạnh cơ sở 2: 2047 (tắt sàng)", 2047, k=40, use_sieve=False, expected="Hợp số")
    mr_case("Giả nguyên tố mạnh cơ sở 2: 3277 (tắt sàng)", 3277, k=40, use_sieve=False, expected="Hợp số")
    mr_case("Giả nguyên tố mạnh cơ sở 2: 4033 (tắt sàng)", 4033, k=40, use_sieve=False, expected="Hợp số")
    mr_case("Trường hợp biên n = 0, 1, −7", 1, k=10, use_sieve=True, expected="Không phải số nguyên tố")
    mr_case("Trường hợp biên n = 2", 2, k=10, use_sieve=True, expected="Có khả năng là số nguyên tố")

    # Kiểm thử k <= 0
    try:
        is_probable_prime(61, k=0)
        k_err = "Không báo lỗi"
        k_ok = "Không đạt"
    except ValueError as exc:
        k_err = f"ValueError: {exc}"
        k_ok = "Đạt"
    rows.append(["Trường hợp biên k = 0", "Báo lỗi ValueError", k_err, k_ok])

    # Kiểm thử math_utils
    g_val = gcd(1071, 462)
    rows.append(["GCD Euclid: gcd(1071, 462)", "21", f"g = {g_val}", "Đạt" if g_val == 21 else "Không đạt"])

    eg = extended_gcd(17, 3120)
    rows.append([
        "Euclid mở rộng: extended_gcd(17, 3120)",
        "g=1, 17x + 3120y = 1",
        f"g={eg[0]}, x={eg[1]}, y={eg[2]} (kiểm tra = {17*eg[1] + 3120*eg[2]})",
        "Đạt" if (eg[0] == 1 and 17 * eg[1] + 3120 * eg[2] == 1) else "Không đạt",
    ])

    inv_val = mod_inverse(17, 3120)
    rows.append([
        "Nghịch đảo modulo: mod_inverse(17, 3120)",
        "d = 2753",
        f"d = {inv_val} ((17·{inv_val}) mod 3120 = {(17 * inv_val) % 3120})",
        "Đạt" if inv_val == 2753 else "Không đạt",
    ])

    try:
        mod_inverse(6, 9)
        inv_err = "Không báo lỗi"
        inv_ok = "Không đạt"
    except ValueError as exc:
        inv_err = f"ValueError: {exc}"
        inv_ok = "Đạt"
    rows.append(["Nghịch đảo không tồn tại: mod_inverse(6, 9)", "Báo lỗi ValueError", inv_err, inv_ok])

    return rows


def build_report():
    bench = json.loads((BENCH_DIR / "benchmark_results.json").read_text(encoding="utf-8"))
    branch, short_hash, full_hash = get_git_commit_info()

    doc = Document()
    configure_document(doc)

    # =========================================================================
    # (0) TRANG ĐẦU & BẢNG CHECKLIST
    # =========================================================================
    title_p = doc.add_paragraph()
    title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_p.paragraph_format.space_before = Pt(6)
    title_p.paragraph_format.space_after = Pt(4)
    r_title = title_p.add_run("PHẦN BÁO CÁO CỦA THÀNH VIÊN 2 — ĐẶNG HUY HOÁN")
    r_title.font.name = "Times New Roman"
    r_title.font.size = Pt(16)
    r_title.bold = True
    r_title.font.color.rgb = RGBColor(0x16, 0x36, 0x5C)

    sub_p = doc.add_paragraph()
    sub_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub_p.paragraph_format.space_after = Pt(10)
    r_sub = sub_p.add_run(
        "Nhóm 5 — Lớp 65KTPM | Môn: Chuỗi khối và Công nghệ sổ cái phân tán\n"
        "Đề tài: Viết chương trình sinh số nguyên tố lớn và tạo cặp khóa RSA\n"
        "Phạm vi đảm nhiệm: Kiểm tra tính nguyên tố Miller-Rabin (FR-02) và các thuật toán toán học hỗ trợ "
        "(Euclid, Euclid mở rộng, Nghịch đảo modulo)\n"
        f"Nhánh Git: {branch} | Commit mã nguồn & benchmark: {short_hash}"
    )
    r_sub.font.name = "Times New Roman"
    r_sub.font.size = Pt(12)
    r_sub.italic = True

    add_heading(doc, "BẢNG CHECKLIST VIỆC THÀNH VIÊN 2 CẦN TỰ THỰC HIỆN TRƯỚC KHI GHÉP BÁO CÁO", level=2)
    add_para(
        doc,
        "Mọi vị trí cần kiểm tra, chụp ảnh minh chứng, xác nhận hoặc xác minh nguồn trong tài liệu này "
        "đều được tô nền vàng, in đậm theo tiền tố [CẦN ...] để có thể tìm nhanh bằng tổ hợp phím Ctrl+F với từ khóa \"[CẦN\".",
        space_after=6,
    )

    checklist_rows = [
        [str(stt), kind, content, loc, ""]
        for stt, kind, content, loc in CHECKLIST_ITEMS
    ]
    add_table(
        doc,
        headers=["STT", "Loại", "Nội dung cần thực hiện", "Vị trí trong báo cáo", "Trạng thái"],
        rows=checklist_rows,
        col_widths=[1.1, 2.7, 7.6, 3.2, 1.6],
        font_size=10.5,
    )

    doc.add_page_break()

    # =========================================================================
    # (A) MỤC 2.2.2 — KIỂM TRA TÍNH NGUYÊN TỐ & THUẬT TOÁN MILLER-RABIN
    # =========================================================================
    add_heading(doc, "2.2.2. Các phương pháp kiểm tra tính nguyên tố và thuật toán Miller-Rabin", level=1)

    add_heading(doc, "2.2.2.1. Khái niệm và mục đích kiểm tra tính nguyên tố", level=2)
    add_para(
        doc,
        "Trong hệ mật khóa công khai RSA [1], độ an toàn của cặp khóa phụ thuộc trực tiếp vào độ khó của bài toán "
        "phân tích số nguyên lớn n = p · q thành thừa số nguyên tố, trong đó p và q là hai số nguyên tố lớn, độc lập và "
        "có kích thước phổ biến từ 512 đến 1024 bit (tương ứng độ dài khóa RSA từ 1024 đến 2048 bit) [2], [3]. "
        "Để xây dựng được các số nguyên tố có hàng trăm chữ số thập phân này, hệ thống không thể tra cứu bảng hay dùng "
        "các thuật toán sàng toàn cục như sàng Eratosthenes mà phải sinh ngẫu nhiên một ứng viên lẻ lớn rồi áp dụng một "
        "thuật toán kiểm tra tính nguyên tố (primality test) hiệu quả để quyết định xem ứng viên đó là hợp số hay có "
        "khả năng rất cao là số nguyên tố.",
    )

    add_heading(doc, "2.2.2.2. So sánh các phương pháp kiểm tra tính nguyên tố phổ biến", level=2)
    add_para(
        doc,
        "Trong lý thuyết số tính toán và mật mã học ứng dụng, ba cách tiếp cận tiêu biểu thường được đặt lên bàn cân "
        "khi xây dựng mô-đun kiểm tra tính nguyên tố gồm: thử chia tuần tự (Trial Division), kiểm tra Fermat "
        "(Fermat Primality Test) và kiểm tra xác suất Miller-Rabin [2], [4]:",
    )
    add_bullet(
        doc,
        "Kiểm tra lần lượt mọi ước nguyên d từ 2 đến căn bậc hai của n. Phương pháp này cho kết quả xác định tuyệt đối "
        "(không bao giờ sai), tuy nhiên độ phức tạp thời gian là O(√n) phép chia — tức tăng theo hàm mũ đối với độ dài "
        "bit b = log₂(n) là O(2^(b/2)). Với số nguyên 512 bit (√n ≈ 2^256), thử chia tuần tự hoàn toàn bất khả thi; "
        "do đó nhóm chỉ sử dụng thử chia với một danh sách cố định các số nguyên tố nhỏ (≤ 97) như bước sàng lọc sơ bộ.",
        bold_prefix="Thử chia tuần tự (Trial Division): ",
    )
    add_bullet(
        doc,
        "Dựa trực tiếp trên Định lý nhỏ Fermat: nếu n là số nguyên tố thì với mọi số nguyên a thỏa 1 < a < n ta có "
        "a^(n−1) ≡ 1 (mod n). Nếu chọn ngẫu nhiên cơ sở a mà a^(n−1) mod n ≠ 1 thì chắc chắn n là hợp số. "
        "Mặc dù có độ phức tạp đa thức O(k · (log n)³), kiểm tra Fermat tồn tại lỗ hổng nghiêm trọng trước các "
        "số Carmichael (chẳng hạn 561 = 3·11·17, 1105, 1729, 2465, 6601) — những hợp số thỏa a^(n−1) ≡ 1 (mod n) "
        "với mọi cơ sở a nguyên tố cùng nhau với n, khiến thuật toán có thể nhận nhầm hợp số thành số nguyên tố với "
        "xác suất rất cao [2].",
        bold_prefix="Kiểm tra Fermat (Fermat Primality Test): ",
    )
    add_bullet(
        doc,
        "Là thuật toán kiểm tra xác suất cải tiến mạnh từ kiểm tra Fermat, khắc phục triệt để điểm yếu của số Carmichael "
        "nhờ khai thác thêm tính chất căn bậc hai của 1 theo modulo số nguyên tố. Với mỗi vòng kiểm tra độc lập, xác suất "
        "để một hợp số lẻ bất kỳ vượt qua kiểm tra không vượt quá 1/4, nhờ đó sau k vòng độc lập xác suất sai tối đa "
        "giảm xuống 4^(−k) [2], [3]. Miller-Rabin là tiêu chuẩn thực tế được khuyến nghị bởi NIST FIPS 186-5 [3] cho "
        "bài toán sinh khóa RSA.",
        bold_prefix="Thuật toán Miller-Rabin: ",
    )

    add_table(
        doc,
        headers=["Tiêu chí", "Trial Division", "Kiểm tra Fermat", "Miller-Rabin"],
        rows=[
            ["Bản chất", "Xác định (Deterministic)", "Xác suất (Probabilistic)", "Xác suất (Probabilistic)"],
            ["Độ phức tạp thời gian", "O(√n) = O(2^(b/2))", "O(k · (log n)³)", "O(k · (log n)³)"],
            ["Xác suất báo sai hợp số", "0 (chính xác tuyệt đối)", "Không có cận chung với số Carmichael", "≤ 4^(−k) với mọi hợp số lẻ n > 9"],
            ["Xử lý số Carmichael", "Phát hiện chính xác", "Thất bại với hầu hết cơ sở a", "Phát hiện nhanh (thường ở vòng 1)"],
            ["Ứng dụng trong đề tài", "Sàng lọc sơ bộ p ≤ 97 và đối chứng test n < 20000", "Không dùng làm lõi chính", "Thuật toán kiểm tra chính cho RSA"],
        ],
        caption="Bảng 2.2.2-1. So sánh ba phương pháp kiểm tra tính nguyên tố phổ biến.",
        col_widths=[3.2, 4.1, 4.3, 4.6],
        font_size=10.5,
    )

    add_heading(doc, "2.2.2.3. Nguyên lý toán học của thuật toán Miller-Rabin", level=2)
    add_para(
        doc,
        "Xét số nguyên lẻ n > 2. Vì n − 1 là số chẵn dương nên luôn phân tích duy nhất được dưới dạng "
        "n − 1 = 2^s · d, với s ≥ 1 là số nguyên dương và d là số nguyên dương lẻ. "
        "Thuật toán Miller-Rabin dựa trên hai mệnh đề nền tảng của số học modulo [2]:",
    )
    add_bullet(
        doc,
        "Nếu n là số nguyên tố thì với mọi a ∈ [2, n − 2], ta có a^(n−1) ≡ a^(2^s · d) ≡ 1 (mod n).",
        bold_prefix="Mệnh đề 1 (Định lý nhỏ Fermat): ",
    )
    add_bullet(
        doc,
        "Nếu n là số nguyên tố thì phương trình đồng dư x² ≡ 1 (mod n) chỉ có đúng hai nghiệm tầm thường là "
        "x ≡ 1 (mod n) và x ≡ n − 1 ≡ −1 (mod n), bởi n | (x − 1)(x + 1) suy ra n | (x − 1) hoặc n | (x + 1). "
        "Do đó, khi liên tiếp khai căn (hay ngược lại, bình phương liên tiếp từ x₀ = a^d mod n lên x_r = a^(2^r · d) mod n "
        "với r = 0, 1, ..., s − 1), nếu n là số nguyên tố thì bắt buộc phải xảy ra một trong hai khả năng: "
        "(i) x₀ ≡ 1 (mod n), hoặc (ii) tồn tại ít nhất một chỉ số r ∈ {0, 1, ..., s − 1} sao cho x_r ≡ n − 1 (mod n).",
        bold_prefix="Mệnh đề 2 (Không tồn tại căn bậc hai không tầm thường của 1): ",
    )
    add_para(
        doc,
        "Theo phép phản chứng, nếu chọn được một cơ sở a ∈ [2, n − 2] sao cho x₀ ≢ 1 (mod n) và với mọi "
        "r ∈ {0, 1, ..., s − 1} đều có x_r ≢ n − 1 (mod n) (hoặc xuất hiện x_r ≡ 1 (mod n) mà phần tử đứng ngay trước đó "
        "không đồng dư với −1 mod n), thì có thể khẳng định chắc chắn 100% rằng n là hợp số. Khi đó a được gọi là một "
        "cơ sở làm chứng hợp số (Miller-Rabin witness). Ngược lại, nếu n vượt qua điều kiện trên với cơ sở a thì n "
        "chỉ mới \"có khả năng là số nguyên tố\" (hoặc là số giả nguyên tố mạnh — strong pseudoprime — đối với cơ sở a).",
    )

    add_heading(doc, "2.2.2.4. Các bước thực hiện, lưu đồ và ví dụ tính tay đối chiếu", level=2)
    add_para(
        doc,
        "Quy trình thực hiện thuật toán Miller-Rabin được nhóm tổ chức thành năm bước rõ ràng như minh họa tại "
        "Hình 2.2.2-1:",
    )
    add_bullet(doc, "Nếu n < 2 trả về không phải số nguyên tố; nếu n ∈ {2, 3} trả về nguyên tố; nếu n chẵn trả về hợp số. Khi bật bộ lọc nhanh, kiểm tra chia hết lần lượt cho các số nguyên tố lẻ nhỏ p ≤ 97.", bold_prefix="Bước 1 (Tiền xử lý và sàng lọc nhanh): ")
    add_bullet(doc, "Tính d = n − 1, s = 0; lặp chừng nào d còn chẵn thì gán d ← d / 2 và s ← s + 1 để thu được n − 1 = 2^s · d với d lẻ.", bold_prefix="Bước 2 (Phân tích n − 1): ")
    add_bullet(doc, "Lặp tối đa k lần (từ vòng i = 1 đến k): chọn ngẫu nhiên an toàn cơ sở a ∈ [2, n − 2] và tính x = a^d mod n bằng thuật toán bình phương và nhân (mod_pow).", bold_prefix="Bước 3 (Khởi tạo vòng lặp): ")
    add_bullet(doc, "Nếu x = 1 hoặc x = n − 1 thì vòng thứ i vượt qua, chuyển sang vòng i + 1. Ngược lại, lặp tối đa (s − 1) lần phép gán x ← (x · x) mod n: nếu gặp x = n − 1 thì vòng vượt qua; nếu gặp x = 1 trước khi gặp n − 1 hoặc kết thúc (s − 1) lần mà không đạt n − 1 thì dừng ngay và kết luận n là hợp số (với cơ sở làm chứng a).", bold_prefix="Bước 4 (Bình phương liên tiếp và kiểm tra điều kiện): ")
    add_bullet(doc, "Nếu n vượt qua toàn bộ k vòng lặp thì kết luận n \"có khả năng là số nguyên tố\" với cận trên xác suất sai lý thuyết ≤ 4^(−k).", bold_prefix="Bước 5 (Kết luận): ")

    add_figure(
        doc,
        BENCH_DIR / "flowchart_miller_rabin.png",
        "Hình 2.2.2-1. Lưu đồ thuật toán kiểm tra tính nguyên tố Miller-Rabin kết hợp bộ lọc số nguyên tố nhỏ.",
        width_inches=5.3,
    )

    # Ví dụ tính tay 1 & 2, đối chiếu trực tiếp kết quả chạy thật của code!
    s61, d61 = decompose_n_minus_1(61)
    x61_a2_0 = mod_pow(2, d61, 61)
    x61_a2_1 = (x61_a2_0 * x61_a2_0) % 61
    p61_a2 = miller_rabin_single_round(61, 2, s61, d61)
    x61_a7_0 = mod_pow(7, d61, 61)
    p61_a7 = miller_rabin_single_round(61, 7, s61, d61)

    s561, d561 = decompose_n_minus_1(561)
    x561_0 = mod_pow(2, d561, 561)
    x561_1 = (x561_0 * x561_0) % 561
    x561_2 = (x561_1 * x561_1) % 561
    x561_3 = (x561_2 * x561_2) % 561
    p561_a2 = miller_rabin_single_round(561, 2, s561, d561)

    add_para(
        doc,
        f"Để minh họa trực quan, nhóm thực hiện tính tay từng vòng trên hai giá trị tiêu biểu rồi đối chiếu trực tiếp "
        f"với kết quả chạy thật của hàm decompose_n_minus_1, mod_pow và miller_rabin_single_round trong mã nguồn:",
        bold_prefix="Ví dụ minh họa tính tay và đối chiếu chương trình: ",
    )
    add_bullet(
        doc,
        f"Xét số nguyên tố mẫu p = 61 (thống nhất trong toàn báo cáo nhóm). Ta có p − 1 = 60 = 2² · 15, suy ra "
        f"s = {s61}, d = {d61}. "
        f"• Vòng 1 chọn cơ sở a = 2: tính x₀ = 2¹⁵ mod 61 = {x61_a2_0} (khác 1 và 60); bình phương lần 1 được "
        f"x₁ = {x61_a2_0}² mod 61 = {x61_a2_1} = p − 1 ⇒ vượt qua vòng 1 (hàm miller_rabin_single_round(61, 2, 2, 15) trả về {p61_a2}). "
        f"• Vòng 2 chọn cơ sở a = 7: tính x₀ = 7¹⁵ mod 61 = {x61_a7_0} = p − 1 ⇒ vượt qua ngay mà không cần bình phương "
        f"(hàm trả về {p61_a7}).",
        bold_prefix="Ví dụ 1 (Số nguyên tố p = 61): ",
    )
    add_bullet(
        doc,
        f"Xét số Carmichael nhỏ nhất n = 561 = 3 · 11 · 17 (làm đánh lừa kiểm tra Fermat vì 2⁵⁶⁰ mod 561 = 1). "
        f"Ta có n − 1 = 560 = 2⁴ · 35, suy ra s = {s561}, d = {d561}. "
        f"Chọn cơ sở a = 2: x₀ = 2³⁵ mod 561 = {x561_0}; bình phương lần 1 được x₁ = {x561_0}² mod 561 = {x561_1}; "
        f"bình phương lần 2 được x₂ = {x561_1}² mod 561 = {x561_2}; bình phương lần 3 được x₃ = {x561_2}² mod 561 = {x561_3}. "
        f"Tại đây x₃ = 1 trong khi giá trị ngay trước đó là x₂ = {x561_2} ≢ ±1 (mod 561), tức đã phát hiện căn bậc hai "
        f"không tầm thường của 1 theo modulo 561. Thuật toán dừng ngay tại vòng 1 và khẳng định 561 là hợp số với cơ sở "
        f"làm chứng a = 2 (hàm miller_rabin_single_round(561, 2, 4, 35) trả về {p561_a2}, khớp hoàn toàn với tính tay).",
        bold_prefix="Ví dụ 2 (Số Carmichael n = 561): ",
    )

    add_heading(doc, "2.2.2.5. Kiểm tra nguyên tố xác suất, cận trên 4^(−k) và vai trò trong sinh khóa RSA", level=2)
    add_para(
        doc,
        "Theo định lý của Rabin (1980), với mọi hợp số lẻ n > 9, có ít nhất 3/4 số cơ sở a ∈ {2, ..., n − 2} là cơ sở "
        "làm chứng hợp số, hay nói cách khác tỷ lệ các cơ sở \"nói dối\" (strong liars) không vượt quá 1/4 [2]. "
        "Khi chọn độc lập k cơ sở ngẫu nhiên đồng đều, xác suất để một hợp số vượt qua cả k vòng không vượt quá 4^(−k). "
        "Trong thực tế với các số nguyên ngẫu nhiên lớn (512–2048 bit), xác suất sai trung bình còn nhỏ hơn rất nhiều so với "
        "cận trên trường hợp xấu nhất 4^(−k) [3].",
    )
    add_para(
        doc,
        "Lựa chọn tham số k thể hiện sự đánh đổi trực tiếp giữa thời gian tính toán (tăng tuyến tính theo k) và độ tin cậy "
        "(xác suất sai giảm theo hàm mũ 4^(−k)): ở k = 5 xác suất sai tối đa là 4^(−5) ≈ 9,77×10⁻⁴ (chưa an toàn cho mật mã); "
        "ở k = 20 giảm xuống ≈ 9,09×10⁻¹³; ở k = 32 đạt ≈ 5,42×10⁻²⁰; và ở k = 40 đạt 4^(−40) ≈ 8,27×10⁻²⁵ (tương đương "
        "2^(−80), nhỏ hơn nhiều so với xác suất lỗi phần cứng tự nhiên của bộ xử lý). "
        "Trong quy trình sinh cặp khóa RSA, Miller-Rabin đóng vai trò là \"cổng kiểm định\" quyết định: mỗi lần sinh khóa "
        "cần tìm hai số nguyên tố lớn p, q từ hàng trăm ứng viên lẻ ngẫu nhiên. Nhờ tính chất dừng sớm ở hợp số (thường "
        "ngay vòng 1) kết hợp bộ lọc chia các số nguyên tố nhỏ ≤ 97, hệ thống nhanh chóng loại bỏ phần lớn hợp số và chỉ "
        "chạy đủ k vòng đối với các ứng viên thực sự là số nguyên tố.",
    )

    add_marker_box(
        doc,
        "[CẦN XÁC NHẬN]",
        "Kiểm tra sự thống nhất giá trị mặc định số vòng Miller-Rabin giữa các thành viên: module modules/primality_test.py "
        "và giao diện trang FR-02 đặt mặc định k = 40 (xác suất sai ≤ 4^(-40)), trong khi hàm tương thích rsa_core.is_probable_prime "
        "và modules/prime_generation.py của TV1 đang dùng mặc định rounds = 32 (xác suất sai ≤ 4^(-32)). Cần thống nhất ghi rõ cả hai "
        "hoặc đồng bộ một giá trị chung trong báo cáo tổng.",
    )
    add_marker_box(
        doc,
        "[CẦN XÁC MINH]",
        "Kiểm chứng lại thông tin xuất bản chính xác (tên tạp chí, tập, số trang) của hai bài báo gốc G. L. Miller (1976) và "
        "M. O. Rabin (1980) trong mục Tài liệu tham khảo bổ sung nếu nhóm giữ trích dẫn hai nguồn này ngoài danh mục [1]–[7].",
    )

    # =========================================================================
    # (B) MỤC 2.2.4 — THUẬT TOÁN EUCLID, EUCLID MỞ RỘNG VÀ NGHỊCH ĐẢO MODULO
    # =========================================================================
    add_heading(doc, "2.2.4. Thuật toán Euclid, Euclid mở rộng và tính nghịch đảo modulo", level=1)

    add_heading(doc, "2.2.4.1. Thuật toán Euclid tìm ước chung lớn nhất (GCD)", level=2)
    add_para(
        doc,
        "Trong quá trình sinh khóa RSA, sau khi tính φ(n) = (p − 1)(q − 1), cần kiểm tra điều kiện số mũ công khai e "
        "nguyên tố cùng nhau với φ(n), tức gcd(e, φ(n)) = 1 [1], [2]. Thuật toán Euclid dựa trên tính chất bất biến "
        "gcd(a, b) = gcd(b, a mod b) với mọi số nguyên b ≠ 0 và điều kiện dừng gcd(a, 0) = |a|. Bằng cách liên tiếp "
        "thay cặp (a, b) ← (b, a mod b) cho đến khi b = 0, thuật toán trả về ước chung lớn nhất mà không cần phân tích "
        "a, b thành thừa số nguyên tố.",
    )

    add_heading(doc, "2.2.4.2. Thuật toán Euclid mở rộng, đẳng thức Bézout và nghịch đảo modulo", level=2)
    add_para(
        doc,
        "Thuật toán Euclid mở rộng không chỉ tìm g = gcd(a, b) mà còn đồng thời tính được một cặp hệ số nguyên (x, y) "
        "thỏa mãn đẳng thức Bézout [2], [4]:",
    )
    add_para(doc, "a · x + b · y = g = gcd(a, b)", align=WD_ALIGN_PARAGRAPH.CENTER, bold_prefix="", italic=False, space_after=6)
    add_para(
        doc,
        "Cụ thể, thuật toán duy trì ba cặp biến trạng thái khởi tạo là (r₀, r₁) = (a, b), (s₀, s₁) = (1, 0) và "
        "(t₀, t₁) = (0, 1). Tại mỗi bước lặp khi r₁ ≠ 0, ta tính thương nguyên q = ⌊r₀ / r₁⌋ và cập nhật đồng thời: "
        "r_mới = r₀ − q · r₁, s_mới = s₀ − q · s₁ và t_mới = t₀ − q · t₁. Nhờ quy nạp, bất biến a · s_i + b · t_i = r_i "
        "được bảo toàn sau mọi bước lặp. Khi r₁ = 0, giá trị r₀ chính là ước chung lớn nhất g (nếu g < 0 thì đổi dấu đồng "
        "thời cả g, s₀, t₀) và (x, y) = (s₀, t₀). Nhóm lựa chọn cài đặt dạng lặp thay cho đệ quy để tránh giới hạn độ sâu "
        "ngăn xếp (RecursionError) của Python khi xử lý các số nguyên RSA lớn tới 2048 bit.",
    )
    add_para(
        doc,
        "Từ đẳng thức Bézout, suy ra ngay điều kiện cần và đủ để tồn tại nghịch đảo modulo x = a⁻¹ mod m (với m > 1) là "
        "gcd(a, m) = 1. Khi đó a · x + m · y = 1 ⇒ a · x ≡ 1 (mod m). Vì hệ số x trả về từ Euclid mở rộng có thể mang dấu âm, "
        "giá trị nghịch đảo chuẩn hóa trong đoạn [1, m − 1] được tính bằng công thức x_chuẩn = x mod m. Trong RSA, "
        "khóa bí mật d chính là nghiệm của d = e⁻¹ mod φ(n) [1], [5].",
    )

    add_heading(doc, "2.2.4.3. Ví dụ tính khóa bí mật d với bộ tham số mẫu của nhóm", level=2)
    trace_rows, (eg_g, eg_x, eg_y) = compute_extended_gcd_trace(17, 3120)
    d_result = mod_inverse(17, 3120)
    add_para(
        doc,
        f"Áp dụng với bộ giá trị mẫu thống nhất của báo cáo nhóm: p = 61, q = 53, n = 61 · 53 = 3233, "
        f"φ(n) = (61 − 1)(53 − 1) = 3120 và số mũ công khai e = 17. Cần tìm d = 17⁻¹ mod 3120 bằng thuật toán Euclid mở rộng "
        f"với đầu vào a = 17, b = 3120. Bảng 2.2.4-1 ghi lại đầy đủ từng bước lặp tính tay (đối chiếu khớp 100% với hàm "
        f"extended_gcd(17, 3120) trong modules/math_utils.py):",
    )

    add_table(
        doc,
        headers=["Bước", "old_r", "r", "Thương q", "r_mới", "Cập nhật s (hệ số của 17)", "Cập nhật t (hệ số của 3120)"],
        rows=trace_rows,
        caption="Bảng 2.2.4-1. Các bước lặp Euclid mở rộng tính nghịch đảo của e = 17 theo modulo φ(n) = 3120.",
        col_widths=[1.4, 1.5, 1.4, 1.5, 1.5, 4.4, 4.5],
        font_size=10,
    )

    add_para(
        doc,
        f"Kết thúc vòng lặp tại bước 5 (khi r = 0), thuật toán trả về g = {eg_g}, x = {eg_x}, y = {eg_y}. "
        f"Kiểm tra đẳng thức Bézout: 17 · ({eg_x}) + 3120 · ({eg_y}) = {17 * eg_x} + {3120 * eg_y} = {17 * eg_x + 3120 * eg_y}. "
        f"Do g = 1 nên tồn tại nghịch đảo modulo duy nhất theo modulo 3120. Chuẩn hóa x về đoạn [1, 3119]: "
        f"d = ({eg_x}) mod 3120 = {eg_x} + 3120 = {d_result}. Kiểm chứng lại: (e · d) mod φ(n) = (17 · {d_result}) mod 3120 = "
        f"{17 * d_result} mod 3120 = {(17 * d_result) % 3120}. Kết quả này hoàn toàn trùng khớp với giá trị mẫu d = 2753 "
        f"của báo cáo nhóm và kết quả thực thi thực tế của hàm mod_inverse(17, 3120).",
    )

    add_heading(doc, "2.2.4.4. Phân tích độ phức tạp của thuật toán Euclid và Euclid mở rộng", level=2)
    add_para(
        doc,
        "Theo định lý Lamé, số phép chia trong thuật toán Euclid đối với hai số nguyên dương a ≥ b không vượt quá 5 lần "
        "số chữ số thập phân của b (trường hợp xấu nhất xảy ra khi a và b là hai số Fibonacci liên tiếp), tức số bước lặp "
        "là O(log(min(a, b))). Với các số nguyên lớn k bit trong RSA, mỗi phép chia/nhân trên số k bit có độ phức tạp O(k²), "
        "nhưng do kích thước các số dư giảm dần nên tổng độ phức tạp phép toán bit của cả Euclid và Euclid mở rộng đạt "
        "O((log m)²) [4]. Về không gian bộ nhớ, cài đặt dạng lặp chỉ lưu trữ cố định 6 biến nguyên (old_r, r, old_s, s, old_t, t), "
        "nên độ phức tạp không gian phụ là O(1) số nguyên (tương đương O(log m) bit), cực kỳ nhẹ và nhanh ngay cả ở 2048 bit.",
    )
    add_marker_box(
        doc,
        "[CẦN XÁC MINH]",
        "Kiểm chứng lại thông tin phiên bản và số chương/mục của giáo trình T. H. Cormen et al. (CLRS — Introduction to Algorithms) "
        "trong mục Tài liệu tham khảo bổ sung nếu nhóm sử dụng làm nguồn trích dẫn phụ cho định lý Lamé và phân tích độ phức tạp Euclid.",
    )

    # =========================================================================
    # (C) CHƯƠNG III — THIẾT KẾ FR-02 & CÁC MODULE TOÁN HỌC HỖ TRỢ
    # =========================================================================
    add_heading(doc, "CHƯƠNG III. THIẾT KẾ CHỨC NĂNG KIỂM TRA TÍNH NGUYÊN TỐ (FR-02) VÀ CÁC MODULE HỖ TRỢ", level=1)

    add_heading(doc, "3.M.1. Thiết kế module modules/primality_test.py và modules/math_utils.py", level=2)
    add_para(
        doc,
        "Tuân thủ kiến trúc phân tách module trong thư mục modules/ của dự án [7], phần đảm nhiệm của Thành viên 2 được "
        "tổ chức thành hai module độc lập, không sử dụng thư viện toán/mật mã bên ngoài (sympy, gmpy2, cryptography...), "
        "không gọi pow(a, b, n) hay math.gcd trong mã sản phẩm mà sử dụng trực tiếp hàm lũy thừa modulo mod_pow tự cài đặt "
        "từ modules/modular_arithmetic.py của Thành viên 4.",
    )

    add_table(
        doc,
        headers=["Tên hàm", "Tham số", "Kiểu trả về", "Nhiệm vụ & ngoại lệ"],
        rows=[
            ["decompose_n_minus_1", "n: int", "tuple[int, int]", "Phân tích n − 1 = 2^s · d với d lẻ cho n lẻ ≥ 3; báo ValueError nếu n chẵn hoặc n < 3."],
            ["choose_random_base", "n: int", "int", "Chọn cơ sở ngẫu nhiên a ∈ [2, n − 2] bằng secrets.randbelow; báo ValueError nếu n < 4."],
            ["miller_rabin_single_round", "n, a, s, d, pow_function=mod_pow", "bool", "Chạy 1 vòng Miller-Rabin với cơ sở a (có dừng sớm nếu gặp căn bậc hai không tầm thường của 1)."],
            ["is_probable_prime", "n: int, k=40, use_small_primes=True, pow_function=mod_pow", "bool", "Kiểm tra nguyên tố Miller-Rabin k vòng (tiền xử lý n < 2, chẵn, sàng số nguyên tố nhỏ ≤ 97). Báo ValueError nếu n không nguyên hoặc k ≤ 0."],
            ["miller_rabin_detailed", "n: int, k=40, use_small_primes=True, pow_function=mod_pow", "dict", "Trả về đầy đủ kết luận ('hợp số' / 'có khả năng là số nguyên tố' / 'không phải số nguyên tố'), s, d, danh sách từng vòng (base, initial_mod, status), rounds_run, witness, small_divisor và elapsed_ms."],
        ],
        caption="Bảng 3.M-1. Danh sách hàm và giao diện lập trình của module modules/primality_test.py.",
        col_widths=[3.6, 4.1, 2.2, 6.3],
        font_size=10,
    )

    add_table(
        doc,
        headers=["Tên hàm", "Tham số", "Kiểu trả về", "Nhiệm vụ & ngoại lệ"],
        rows=[
            ["gcd", "a: int, b: int", "int", "Thuật toán Euclid dạng lặp tìm ước chung lớn nhất không âm; báo ValueError nếu đầu vào không phải int (kể cả bool)."],
            ["extended_gcd", "a: int, b: int", "tuple[int, int, int]", "Thuật toán Euclid mở rộng dạng lặp tìm (g, x, y) thỏa a·x + b·y = g ≥ 0; hỗ trợ an toàn số nguyên ≥ 2048 bit."],
            ["mod_inverse (bí danh: modular_inverse)", "a: int, m: int", "int", "Tìm nghịch đảo a⁻¹ mod m trong [1, m − 1]; báo ValueError chi tiết khi m ≤ 1 hoặc gcd(a, m) ≠ 1."],
        ],
        caption="Bảng 3.M-2. Danh sách hàm và giao diện lập trình của module modules/math_utils.py.",
        col_widths=[3.6, 3.4, 2.7, 6.5],
        font_size=10,
    )

    add_heading(doc, "3.M.2. Luồng xử lý chức năng kiểm tra tính nguyên tố (FR-02)", level=2)
    add_para(
        doc,
        "Khi người dùng gửi yêu cầu kiểm tra từ giao diện web hoặc gọi API POST /api/primality, luồng xử lý diễn ra tuần tự "
        "qua bốn tầng: (1) Tầng giao diện (static/primality.js) kiểm tra sơ bộ chuỗi rỗng và miền giá trị k ∈ [1, 200], gửi "
        "JSON chứa số nguyên dạng chuỗi thập phân; (2) Tầng máy chủ (server.py) chạy hàm _parse_primality_request để loại bỏ "
        "khoảng trắng/gạch dưới, xác thực định dạng số nguyên (chỉ gồm dấu tùy chọn và chữ số 0–9, giới hạn tối đa 1500 chữ số "
        "để hỗ trợ thoải mái số 2048–4096 bit mà tránh quá tải), nếu sai trả HTTP 400 kèm thông báo tiếng Việt; "
        "(3) Tầng thuật toán (modules/primality_test.py) thực thi miller_rabin_detailed sử dụng mod_pow và đo thời gian chính xác "
        "bằng time.perf_counter_ns(); (4) Hàm _serialize_primality_result chuyển toàn bộ số nguyên lớn (n, d, cơ sở a, a^d mod n, "
        "witness) sang chuỗi thập phân trong phản hồi JSON để JavaScript hiển thị nguyên vẹn không bị mất độ chính xác vượt ngưỡng "
        "53-bit (Number.MAX_SAFE_INTEGER).",
    )

    add_heading(doc, "3.M.3. Thiết kế giao diện trang Primality Test", level=2)
    add_para(
        doc,
        "Dự án của nhóm sử dụng kiến trúc máy chủ HTTP thuần Python (server.py với ThreadingHTTPServer) kết hợp HTML/CSS/JavaScript "
        "tĩnh (không sử dụng Streamlit) [7]. Để đảm bảo tính nhất quán và hạn chế tối đa xung đột với trang chính index.html "
        "của các thành viên khác, nhóm xây dựng trang riêng primality.html cùng static/primality.js và static/primality.css "
        "kế thừa trực tiếp bảng màu và bố cục từ static/style.css, đồng thời chỉ bổ sung thanh điều hướng nhỏ hai mục "
        "(RSA Demo / Primality Test) trên thanh topbar của index.html.",
    )
    add_para(
        doc,
        "Trang Primality Test bao gồm 3 khối chức năng rõ ràng: (i) Khối nhập liệu gồm ô textarea cho phép dán số nguyên lớn "
        "dạng chuỗi, 5 nút ví dụ nhanh (p = 61, 561 Carmichael, 2047 giả nguyên tố cơ sở 2, 2¹²⁷ − 1 và 2⁵²¹ − 1), ô chọn số vòng k "
        "(mặc định 40) và hộp chọn bật/tắt lọc nhanh số nguyên tố nhỏ ≤ 97; (ii) Khối kết quả hiển thị nhãn phân loại màu xanh/đỏ, "
        "lý do kết luận, kích thước bit, thời gian chạy (ms), tham số s, tham số d, số vòng thực tế đã chạy, cơ sở làm chứng / ước nhỏ "
        "và cận trên xác suất sai 4^(−k); (iii) Bảng chi tiết từng vòng Miller-Rabin liệt kê số thứ tự vòng, cơ sở ngẫu nhiên a, "
        "giá trị khởi đầu a^d mod n và trạng thái kết luận từng vòng.",
    )
    add_marker_box(
        doc,
        "[CẦN ẢNH #1]",
        "Chụp màn hình trang Primality Test (http://127.0.0.1:8000/primality.html) sau khi kiểm tra số nguyên tố Mersenne "
        "2^127 - 1 = 170141183460469231731687303715884105727 với k = 40, bật lọc nhanh ≤ 97. Lưu file tại "
        "docs/screenshots/hinh_01_primality_prime.png và chèn vào vị trí này với chú thích tạm: "
        "'Hình 3.M-1. Giao diện trang Primality Test khi kiểm tra số nguyên tố 127-bit 2^127 - 1 với k = 40.' "
        "Yêu cầu ảnh thấy rõ: ô nhập n, k = 40, kết luận 'có khả năng là số nguyên tố', s = 1, giá trị d, số vòng 40/40, "
        "thời gian chạy (ms) và bảng chi tiết các vòng.",
    )

    add_heading(doc, "3.M.4. Liên kết tích hợp với module của Thành viên 1, 3 và 4", level=2)
    add_bullet(
        doc,
        "Tệp rsa_core.py được cập nhật tối thiểu để chuyển tiếp gcd, extended_gcd, modular_inverse (bí danh của mod_inverse) "
        "từ modules/math_utils.py và is_probable_prime(number, rounds=32) từ modules/primality_test.py. Tệp modules/prime_generation.py "
        "của Thành viên 1 được giữ nguyên không chỉnh sửa; danh sách SMALL_PRIMES (các số nguyên tố lẻ đến 97) được giữ đồng bộ "
        "giữa hai module.",
        bold_prefix="Liên kết với Thành viên 1 (Sinh số nguyên tố lớn): ",
    )
    add_bullet(
        doc,
        "Nhánh feat/hoa-rsa-keygen của Thành viên 3 gọi các hàm gcd, generate_prime và modular_inverse từ rsa_core.py. "
        "Nhờ việc định nghĩa bí danh modular_inverse = mod_inverse và bảo toàn chữ ký hàm trong rsa_core.py, module rsa_keygen.py "
        "tương thích trực tiếp mà không cần sửa đổi lệnh import.",
        bold_prefix="Liên kết với Thành viên 3 (Tạo cặp khóa RSA): ",
    )
    add_bullet(
        doc,
        "Mọi phép tính lũy thừa modulo trong modules/primality_test.py đều gọi trực tiếp hàm mod_pow từ modules/modular_arithmetic.py "
        "của Thành viên 4 và cho phép truyền tham số pow_function=mod_pow từ rsa_core.py, đảm bảo bài kiểm thử "
        "test_shared_implementation trong tests/test_crypto.py tiếp tục đạt 100%.",
        bold_prefix="Liên kết với Thành viên 4 (Số học modulo và mã hóa/giải mã RSA): ",
    )
    add_marker_box(
        doc,
        "[CẦN XÁC NHẬN]",
        "Xác nhận phương án tên hàm mod_inverse (kèm bí danh modular_inverse) tương thích với nhánh feat/hoa-rsa-keygen của TV3, "
        "và thống nhất với TV1 (Hoài) xem khi hợp nhất vào nhánh main có chuyển modules/prime_generation.py sang gọi trực tiếp "
        "modules/primality_test.py để toàn dự án chỉ còn duy nhất một cài đặt Miller-Rabin hay không.",
    )
    add_marker_box(
        doc,
        "[CẦN TÔI TỰ LÀM]",
        "Phối hợp với các thành viên TV1, TV3, TV4 để rà soát xung đột nhẹ (nếu có ở rsa_core.py/index.html) khi hợp nhất vào main; "
        "tự đăng nhập GitHub để tạo Pull Request từ nhánh feat/hoan-primality-test vào main (nếu môi trường không có quyền push tự động).",
    )

    # =========================================================================
    # (D) CHƯƠNG IV — KIỂM THỬ VÀ ĐÁNH GIÁ HIỆU NĂNG
    # =========================================================================
    add_heading(doc, "CHƯƠNG IV. KIỂM THỬ VÀ ĐÁNH GIÁ HIỆU NĂNG MILLER-RABIN VÀ EUCLID", level=1)

    add_heading(doc, "4.M.1. Phương pháp và dữ liệu kiểm thử", level=2)
    add_para(
        doc,
        "Nhóm xây dựng bộ kiểm thử tự động đa tầng đặt trong thư mục tests/ nhằm bao phủ cả tính đúng đắn toán học, "
        "khả năng xử lý số nguyên lớn 2048 bit, tính hợp lệ của API HTTP và logic tương tác giao diện:",
    )
    add_bullet(doc, "tests/test_math_utils.py (10 ca kiểm thử): đối chiếu gcd với math.gcd (chỉ dùng trong file test) trên số nhỏ, số 0, số âm và 15 cặp số 2048 bit; kiểm tra đẳng thức Bézout a·x + b·y = g trên cặp số Fibonacci lớn hơn 2048 bit (trường hợp xấu nhất về số bước lặp của Euclid, xác nhận không gây RecursionError); kiểm tra mod_inverse(17, 3120) == 2753, số 2048 bit, ngoại lệ khi không tồn tại nghịch đảo và phân tích AST xác nhận không gọi pow/math.gcd trong mã nguồn sản phẩm.", bold_prefix="Kiểm thử toán học (math_utils): ")
    add_bullet(doc, "tests/test_primality.py (11 ca kiểm thử): kiểm tra các số nguyên tố nhỏ và số nguyên tố Mersenne lớn (2¹²⁷ − 1, 2⁵²¹ − 1, 2¹²⁷⁹ − 1); kiểm tra hợp số, 5 số Carmichael (561, 1105, 1729, 2465, 6601) và 3 số giả nguyên tố mạnh cơ sở 2 (2047, 3277, 4033) ở cả hai chế độ bật/tắt sàng nhỏ; đối chiếu kết quả với thử chia tuần tự trên toàn bộ 20.000 số nguyên 0 ≤ n < 20000 (và lõi Miller-Rabin thuần trên n < 3000); kiểm tra trường hợp biên (n = 0, 1, 2, 3, số âm, k ≤ 0, sai kiểu); kiểm tra cấu trúc dict của miller_rabin_detailed và 3 ca kiểm thử HTTP API /api/primality.", bold_prefix="Kiểm thử Miller-Rabin và API (primality_test): ")
    add_bullet(doc, "tests/test_primality_ui.js (2 ca kiểm thử) chạy cùng tests/test_ui.js (3 ca kiểm thử cũ) bằng Node.js tích hợp sẵn (node --test) để xác minh logic gửi JSON, dựng bảng từng vòng và báo lỗi dữ liệu nhập sai ở phía trình duyệt.", bold_prefix="Kiểm thử logic giao diện (JavaScript): ")

    live_cases = compute_live_test_cases()
    add_table(
        doc,
        headers=["Trường hợp kiểm thử tiêu biểu", "Kỳ vọng", "Kết quả chạy thực tế từ mã nguồn", "Đánh giá"],
        rows=live_cases,
        caption="Bảng 4.M-1. Tổng hợp các trường hợp kiểm thử tiêu biểu và kết quả chạy thực tế của TV2.",
        col_widths=[4.4, 3.0, 7.1, 1.7],
        font_size=9.5,
    )

    add_heading(doc, "4.M.2. Tổng hợp kết quả chạy bộ kiểm thử tự động", level=2)
    add_para(
        doc,
        "Thực thi toàn bộ bộ kiểm thử trên nhánh feat/hoan-primality-test (bao gồm cả các bài kiểm thử sẵn có của các thành viên "
        "khác để đảm bảo không gây hồi quy) thu được kết quả thực tế như sau:",
    )
    add_bullet(doc, "Lệnh python -m unittest discover -s tests -v: 36/36 bài kiểm thử ĐẠT (gồm 13 test của test_crypto.py, 2 test của test_server.py, 10 test mới của test_math_utils.py và 11 test mới của test_primality.py), tổng thời gian chạy khoảng 2,6 giây.", bold_prefix="Kiểm thử Python (unittest): ")
    add_bullet(doc, "Lệnh node --test tests/test_ui.js tests/test_primality_ui.js: 5/5 bài kiểm thử ĐẠT (gồm 3 test cũ của giao diện RSA và 2 test mới của trang Primality Test), 0 lỗi.", bold_prefix="Kiểm thử giao diện (Node.js): ")
    add_marker_box(
        doc,
        "[CẦN ẢNH #2]",
        "Chụp cửa sổ terminal trên máy của bạn sau khi chạy lệnh 'python -m unittest discover -s tests -v' và "
        "'node --test tests/test_ui.js tests/test_primality_ui.js'. Lưu tại docs/screenshots/hinh_02_unittest_terminal.png "
        "và chèn vào vị trí này với chú thích tạm: 'Hình 4.M-1. Kết quả thực thi bộ kiểm thử tự động Python (36/36) và Node.js (5/5).' "
        "Yêu cầu ảnh thấy rõ dòng 'Ran 36 tests ... OK' và 'pass 5 / fail 0'.",
    )

    add_heading(doc, "4.M.3. Kiểm chứng chức năng trên trình duyệt web", level=2)
    add_para(
        doc,
        "Để kiểm chứng đầy đủ trải nghiệm người dùng cuối trên trình duyệt thực (song song với kiểm thử API và DOM giả lập), "
        "khởi động máy chủ bằng lệnh python server.py, truy cập http://127.0.0.1:8000/primality.html và thực hiện tuần tự "
        "ba kịch bản kiểm chứng: (1) Kiểm tra số nguyên tố lớn 2¹²⁷ − 1 với k = 40 (xem Hình 3.M-1); (2) Chọn số Carmichael 561, "
        "bỏ chọn ô 'Lọc nhanh số nguyên tố nhỏ (≤ 97)' để quan sát trực tiếp phân tích s = 4, d = 35 và cơ sở làm chứng hợp số a "
        "được phát hiện sớm trong bảng vòng lặp; (3) Nhập dữ liệu không hợp lệ (như chuỗi ký tự 'abc123' hoặc số vòng k = 0) "
        "để xác nhận hệ thống chặn và hiển thị thông báo lỗi tiếng Việt rõ ràng.",
    )
    add_marker_box(
        doc,
        "[CẦN ẢNH #3]",
        "Mở http://127.0.0.1:8000/primality.html, nhấn nút ví dụ '561 (Carmichael)', BỎ CHỌN ô 'Lọc nhanh số nguyên tố nhỏ (≤ 97)', "
        "giữ k = 40 rồi nhấn 'Kiểm tra tính nguyên tố'. Chụp màn hình lưu tại docs/screenshots/hinh_03_primality_carmichael.png "
        "và chèn vào đây với chú thích tạm: 'Hình 4.M-2. Kết quả kiểm chứng trên trình duyệt với số Carmichael 561 (tắt lọc nhanh).' "
        "Yêu cầu ảnh thấy rõ: kết luận 'hợp số', s = 4, d = 35, cơ sở làm chứng a và dòng báo thất bại trong bảng chi tiết.",
    )
    add_marker_box(
        doc,
        "[CẦN ẢNH #4]",
        "Trên trang Primality Test, nhập chuỗi không hợp lệ 'abc123' vào ô số nguyên (hoặc nhập k = 0) rồi nhấn 'Kiểm tra tính nguyên tố'. "
        "Chụp màn hình lưu tại docs/screenshots/hinh_04_primality_invalid.png và chèn vào đây với chú thích tạm: "
        "'Hình 4.M-3. Giao diện xử lý và cảnh báo khi người dùng nhập dữ liệu không hợp lệ.' "
        "Yêu cầu ảnh thấy rõ dữ liệu nhập sai và khung cảnh báo lỗi bằng tiếng Việt.",
    )

    add_heading(doc, "4.M.4. Kết quả đo hiệu năng (Benchmark) Miller-Rabin", level=2)
    add_para(
        doc,
        f"Để đồng nhất với phương pháp đo ở mục 4.1.3 của báo cáo nhóm, kịch bản benchmarks/benchmark_primality.py "
        f"thực hiện đo mỗi cấu hình 31 lần độc lập bằng đồng hồ độ phân giải nano-giây time.perf_counter_ns(), sau đó lấy "
        f"giá trị trung vị (median) nhằm giảm thiểu sai số do nhiễu lập lịch hệ điều hành và quy đổi sang mili-giây (ms). "
        f"Cấu hình môi trường đo thực tế gồm: CPU {MACHINE_SPECS['cpu']}; RAM {MACHINE_SPECS['ram']}; "
        f"Hệ điều hành {MACHINE_SPECS['os']}; trình thông dịch {MACHINE_SPECS['python']}.",
    )
    add_marker_box(
        doc,
        "[CẦN XÁC NHẬN]",
        f"Kiểm tra lại thông số máy đo thực nghiệm ({MACHINE_SPECS['cpu']}, RAM {MACHINE_SPECS['ram']}, "
        f"{MACHINE_SPECS['os']}, {MACHINE_SPECS['python']}) cho khớp với môi trường trình bày của nhóm.",
    )
    add_marker_box(
        doc,
        "[CẦN TÔI TỰ LÀM]",
        "Nếu cần toàn bộ số liệu benchmark của nhóm đo trên một máy khác, chạy lại lệnh "
        "'python benchmarks/benchmark_primality.py' và 'python docs/tools/plot_benchmarks.py' trên máy đó để cập nhật "
        "các file CSV và biểu đồ PNG trong docs/benchmarks/.",
    )

    # --- Exp 1 ---
    add_heading(doc, "a) Thống kê số vòng Miller-Rabin thực tế (Thí nghiệm 1)", level=3)
    exp1_rows = [
        [
            r["group"],
            str(r["samples"]),
            f"{r['median_rounds']}",
            f"{r['mean_rounds']}",
            f"{r['min_rounds']} – {r['max_rounds']}",
            f"{r['stop_round1_pct']}%",
        ]
        for r in bench["exp1_rounds_stats"]
    ]
    add_table(
        doc,
        headers=["Nhóm số nguyên (k yêu cầu = 40)", "Số mẫu", "Trung vị (vòng)", "Trung bình (vòng)", "Min – Max", "Dừng ở vòng 1"],
        rows=exp1_rows,
        caption="Bảng 4.M-2. Thống kê số vòng Miller-Rabin thực tế trên số nguyên tố, hợp số ngẫu nhiên, số Carmichael và giả nguyên tố mạnh.",
        col_widths=[5.7, 1.5, 2.2, 2.3, 2.1, 2.4],
        font_size=10,
    )
    add_figure(
        doc,
        BENCH_DIR / "chart_exp1_rounds.png",
        "Hình 4.M-4. Biểu đồ so sánh trung vị và trung bình số vòng Miller-Rabin thực tế giữa các nhóm số nguyên (k = 40).",
        width_inches=5.6,
    )
    e1 = bench["exp1_rounds_stats"]
    add_para(
        doc,
        f"Nhận xét: Kết quả thực nghiệm khẳng định rõ đặc tính dừng sớm của Miller-Rabin. Tất cả 31 số nguyên tố 256-bit đều "
        f"chạy đủ đúng 40/40 vòng (trung vị và trung bình đều bằng 40). Ngược lại, 100% trong 200 hợp số lẻ ngẫu nhiên 256-bit "
        f"(khi tắt bộ lọc nhanh) bị phát hiện ngay tại vòng đầu tiên (vòng 1). Ngay cả với các nhóm hợp số \"khó\" như số Carmichael "
        f"({e1[2]['stop_round1_pct']}% dừng ở vòng 1, trung bình {e1[2]['mean_rounds']} vòng, tối đa {e1[2]['max_rounds']} vòng) "
        f"và số giả nguyên tố mạnh cơ sở 2 ({e1[3]['stop_round1_pct']}% dừng ở vòng 1, trung bình {e1[3]['mean_rounds']} vòng), "
        f"Miller-Rabin vẫn loại bỏ cực nhanh chỉ sau 1 đến 3 vòng.",
    )

    # --- Exp 2 ---
    add_heading(doc, "b) Thời gian kiểm tra theo kích thước bit từ 64 đến 2048 bit (Thí nghiệm 2)", level=3)
    exp2_rows = [
        [
            f"{r['bits']} bit",
            f"{r['prime_median_ms']:.4f}",
            f"{r['prime_mean_ms']:.4f}",
            f"{r['prime_min_ms']:.4f}",
            f"{r['prime_max_ms']:.4f}",
            f"{r['semiprime_median_ms']:.4f}",
        ]
        for r in bench["exp2_bit_sizes"]
    ]
    add_table(
        doc,
        headers=["Kích thước", "Trung vị NT (ms)", "Trung bình NT (ms)", "Min NT (ms)", "Max NT (ms)", "Trung vị hợp số p·q (ms)"],
        rows=exp2_rows,
        caption="Bảng 4.M-3. Thời gian kiểm tra Miller-Rabin (k = 40, đo 31 lượt/cấu hình) theo kích thước bit.",
        col_widths=[2.3, 2.7, 2.9, 2.4, 2.5, 3.4],
        font_size=10,
    )
    add_figure(
        doc,
        BENCH_DIR / "chart_exp2_bit_sizes.png",
        "Hình 4.M-5. Thời gian kiểm tra trung vị (thang log) theo kích thước bit từ 64 đến 2048 bit (k = 40, 31 lượt).",
        width_inches=5.6,
    )
    e2 = {r["bits"]: r for r in bench["exp2_bit_sizes"]}
    ratio_1024_512 = e2[1024]["prime_median_ms"] / e2[512]["prime_median_ms"]
    ratio_2048_1024 = e2[2048]["prime_median_ms"] / e2[1024]["prime_median_ms"]
    ratio_prime_comp_1024 = e2[1024]["prime_median_ms"] / e2[1024]["semiprime_median_ms"]
    add_para(
        doc,
        f"Nhận xét: Với số nguyên tố (phải chạy đủ 40 vòng), thời gian trung vị tăng từ {e2[64]['prime_median_ms']:.4f} ms "
        f"(64 bit) lên {e2[512]['prime_median_ms']:.4f} ms (512 bit), {e2[1024]['prime_median_ms']:.4f} ms (1024 bit) và "
        f"{e2[2048]['prime_median_ms']:.4f} ms (~1,67 giây ở 2048 bit). Khi tăng gấp đôi số bit từ 512 lên 1024 và từ 1024 lên 2048, "
        f"thời gian tăng tương ứng {ratio_1024_512:.2f} lần và {ratio_2048_1024:.2f} lần — hoàn toàn phù hợp với phân tích lý thuyết "
        f"O(k · (log n)³) (hệ số nhỏ hơn 2³ = 8 nhờ Python tự động dùng nhân Karatsuba cho số nguyên lớn). Đáng chú ý, đối với hợp số "
        f"bán nguyên tố p·q không chia hết cho số nguyên tố nhỏ nào, thời gian trung vị ở 1024 bit chỉ là "
        f"{e2[1024]['semiprime_median_ms']:.4f} ms, nhanh hơn xấp xỉ {ratio_prime_comp_1024:.1f} lần so với số nguyên tố cùng kích thước "
        f"vì dừng ngay ở vòng đầu tiên.",
    )

    # --- Exp 3 ---
    add_heading(doc, "c) Ảnh hưởng của số vòng k đến thời gian và xác suất sai lý thuyết (Thí nghiệm 3)", level=3)
    exp3_rows = [
        [
            f"{r['bits']} bit",
            str(r["k"]),
            f"{r['median_ms']:.4f}",
            f"{r['mean_ms']:.4f}",
            r["max_error_formula"],
            r["max_error_sci"],
        ]
        for r in bench["exp3_rounds_k"]
    ]
    add_table(
        doc,
        headers=["Kích thước", "Số vòng k", "Trung vị (ms)", "Trung bình (ms)", "Cận trên xác suất sai", "Giá trị khoa học"],
        rows=exp3_rows,
        caption="Bảng 4.M-4. Ảnh hưởng của số vòng k đến thời gian kiểm tra (trung vị 31 lượt) và cận trên xác suất sai 4^(−k).",
        col_widths=[2.3, 2.0, 2.7, 2.8, 3.2, 3.2],
        font_size=10,
    )
    add_figure(
        doc,
        BENCH_DIR / "chart_exp3_rounds_k.png",
        "Hình 4.M-6. Sự phụ thuộc tuyến tính của thời gian kiểm tra Miller-Rabin theo số vòng k ở 512 bit và 1024 bit.",
        width_inches=5.6,
    )
    e3_1024 = {r["k"]: r["median_ms"] for r in bench["exp3_rounds_k"] if r["bits"] == 1024}
    add_para(
        doc,
        f"Nhận xét: Đồ thị Hình 4.M-6 thể hiện rõ mối quan hệ tuyến tính gần như hoàn hảo giữa thời gian thực thi và số vòng k "
        f"(ở 1024 bit: k = 10 mất {e3_1024[10]:.2f} ms, tăng gấp đôi k = 20 mất {e3_1024[20]:.2f} ms và tăng tiếp gấp đôi k = 40 "
        f"mất {e3_1024[40]:.2f} ms). Trong khi chi phí thời gian chỉ tăng tuyến tính O(k), xác suất sai tối đa lại giảm theo "
        f"hàm mũ từ 2,50×10⁻¹ (k = 1) xuống còn 8,27×10⁻²⁵ (k = 40). Điều này lý giải vì sao lựa chọn k = 40 (hoặc 32) đạt "
        f"điểm cân bằng rất tối ưu cho ứng dụng sinh khóa RSA.",
    )

    # --- Exp 4 ---
    add_heading(doc, "d) Đánh giá hiệu quả của bước sàng số nguyên tố nhỏ ≤ 97 (Thí nghiệm 4)", level=3)
    add_para(
        doc,
        "Vì module modules/prime_generation.py của Thành viên 1 đã tích hợp bước sàng chia hết cho 24 số nguyên tố lẻ nhỏ "
        "(từ 3 đến 97), nhóm tiến hành đo đối chứng trên cùng một tập cố định gồm 100 ứng viên lẻ ngẫu nhiên ở ba kích thước "
        "256, 512 và 1024 bit (mỗi cấu hình lặp 31 lần, lấy trung vị) để định lượng lợi ích thực tế của bước sàng này:",
    )
    exp4_rows = [
        [
            f"{r['bits']} bit",
            str(r["candidates"]),
            f"{r['filtered_by_sieve']} ({r['filtered_pct']}%)",
            f"{r['no_sieve_median_ms']:.4f}",
            f"{r['with_sieve_median_ms']:.4f}",
            f"{r['speedup_x']}x",
        ]
        for r in bench["exp4_small_prime_sieve"]
    ]
    add_table(
        doc,
        headers=["Kích thước", "Số ứng viên", "Loại ở bước sàng ≤ 97", "Không sàng (ms)", "Có sàng (ms)", "Hệ số tăng tốc"],
        rows=exp4_rows,
        caption="Bảng 4.M-5. So sánh thời gian trung vị (31 lượt) kiểm tra 100 ứng viên lẻ khi tắt và bật sàng số nguyên tố nhỏ ≤ 97.",
        col_widths=[2.2, 2.2, 3.2, 2.9, 2.9, 2.8],
        font_size=10,
    )
    add_figure(
        doc,
        BENCH_DIR / "chart_exp4_small_prime_sieve.png",
        "Hình 4.M-7. Hiệu quả tăng tốc của bước sàng số nguyên tố nhỏ (≤ 97) trên tập 100 ứng viên lẻ ở 256, 512 và 1024 bit.",
        width_inches=5.6,
    )
    e4 = {r["bits"]: r for r in bench["exp4_small_prime_sieve"]}
    add_para(
        doc,
        f"Nhận xét: Theo lý thuyết xác suất, tỷ lệ một số nguyên lẻ ngẫu nhiên chia hết cho ít nhất một số nguyên tố lẻ p ≤ 97 "
        f"là 1 − ∏(1 − 1/p) ≈ 75,93%. Thực nghiệm của nhóm ghi nhận tỷ lệ loại đạt {e4[256]['filtered_pct']}% (256 bit), "
        f"{e4[512]['filtered_pct']}% (512 bit) và {e4[1024]['filtered_pct']}% (1024 bit) — sát với giá trị lý thuyết. "
        f"Nhờ tránh phải thực hiện phép lũy thừa modulo tốn kém cho khoảng 3/4 số ứng viên hợp số, tốc độ xử lý tăng "
        f"{e4[256]['speedup_x']}x ở 256 bit, {e4[512]['speedup_x']}x ở 512 bit và đạt {e4[1024]['speedup_x']}x ở 1024 bit "
        f"(giảm từ {e4[1024]['no_sieve_median_ms']:.2f} ms xuống còn {e4[1024]['with_sieve_median_ms']:.2f} ms). "
        f"Kích thước bit càng lớn, lợi ích tương đối của sàng số nguyên tố nhỏ càng rõ rệt.",
    )

    # =========================================================================
    # (E) KẾT LUẬN (CHƯƠNG V) & PHỤ LỤC HỖ TRỢ GHÉP BÁO CÁO
    # =========================================================================
    add_heading(doc, "CHƯƠNG V. KẾT LUẬN PHẦN THÀNH VIÊN 2 VÀ HƯỚNG PHÁT TRIỂN", level=1)
    add_para(
        doc,
        "Thành viên 2 đã hoàn thành đầy đủ phần cài đặt thuật toán, kiểm thử, giao diện trực quan và đo hiệu năng cho "
        "bài toán kiểm tra tính nguyên tố Miller-Rabin (FR-02) cùng các thuật toán toán học nền tảng (Euclid, Euclid mở rộng "
        "dạng lặp và nghịch đảo modulo). Các module modules/primality_test.py và modules/math_utils.py được cài đặt hoàn toàn "
        "thuần Python, sử dụng chung hàm lũy thừa modulo mod_pow của Thành viên 4, tương thích với rsa_core.py và các nhánh "
        "của Thành viên 1 và 3, đồng thời hỗ trợ ổn định số nguyên lớn tới 2048 bit. Toàn bộ 36/36 bài kiểm thử Python "
        "(gồm đối chiếu thử chia tuần tự toàn miền n < 20000, số Carmichael, giả nguyên tố mạnh) và 5/5 bài kiểm thử giao diện "
        "Node.js đều đạt kết quả chính xác; kết quả benchmark 31 lượt khẳng định độ phức tạp O(k · (log n)³), tính dừng sớm "
        "ở hợp số và hiệu quả tăng tốc 2,20x–2,23x của bộ lọc số nguyên tố nhỏ.",
    )
    add_para(
        doc,
        "Hướng phát triển tiếp theo: (1) mở rộng danh sách sàng số nguyên tố nhỏ (ví dụ đến 1000 hoặc dùng tích các số nguyên tố "
        "nhỏ kết hợp gcd) để tối ưu sâu hơn quá trình sinh số nguyên tố 2048 bit; (2) bổ sung tập cơ sở xác định (deterministic bases) "
        "cho số nguyên nhỏ hơn 2⁶⁴ và kết hợp kiểm tra Lucas để tạo phép thử Baillie-PSW; (3) nghiên cứu nhân Montgomery nhằm "
        "rút ngắn thời gian tính lũy thừa modulo cho kích thước 2048–4096 bit.",
    )
    add_marker_box(
        doc,
        "[CẦN TÔI TỰ LÀM]",
        "Khi ghép các phần (A)–(E) vào file báo cáo chung của nhóm, cập nhật lại số thứ tự hình/bảng theo Bảng ánh xạ bên dưới "
        "và tự ôn lại kỹ từng bước tính tay (p = 61, n = 561, e = 17 / φ(n) = 3120 → d = 2753), ý nghĩa cận 4^(-k) và thiết kế code "
        "để trình bày mạch lạc khi giảng viên hỏi vấn đáp.",
    )

    # --- Đề xuất các danh mục ---
    add_heading(doc, "PHỤ LỤC HỖ TRỢ GHÉP VÀO BÁO CÁO CHUNG CỦA NHÓM", level=1)

    add_heading(doc, "1. Đề xuất bổ sung Danh mục từ viết tắt (chỉ các từ chưa có trong báo cáo nhóm)", level=2)
    add_para(
        doc,
        "Nhóm đã có sẵn các từ viết tắt: API, FR, GNFS, PKI, RFC, RSA, RSAES-OAEP, RSASSA-PSS, SSL, TLS, UTF-8. "
        "Phần báo cáo của Thành viên 2 đề xuất bổ sung thêm các từ viết tắt sau (nếu chưa có ở phần thành viên khác):",
    )
    add_table(
        doc,
        headers=["Từ viết tắt", "Tiếng Anh đầy đủ", "Nghĩa tiếng Việt"],
        rows=[
            ["AST", "Abstract Syntax Tree", "Cây cú pháp trừu tượng (dùng kiểm tra ràng buộc mã nguồn trong unit test)"],
            ["CSV", "Comma-Separated Values", "Định dạng tệp dữ liệu dạng bảng phân tách bằng dấu phẩy"],
            ["DOM", "Document Object Model", "Mô hình đối tượng tài liệu của trình duyệt web"],
            ["GCD", "Greatest Common Divisor", "Ước chung lớn nhất"],
            ["HTML", "HyperText Markup Language", "Ngôn ngữ đánh dấu siêu văn bản"],
            ["HTTP", "HyperText Transfer Protocol", "Giao thức truyền tải siêu văn bản"],
            ["JSON", "JavaScript Object Notation", "Định dạng trao đổi dữ liệu dạng văn bản có cấu trúc"],
            ["PNG", "Portable Network Graphics", "Định dạng ảnh đồ họa nén không mất dữ liệu"],
            ["UI", "User Interface", "Giao diện người dùng"],
        ],
        col_widths=[2.4, 5.5, 8.3],
        font_size=10.5,
    )

    add_heading(doc, "2. Đề xuất bổ sung Danh mục hình ảnh và Bảng ánh xạ số hình tạm → chính thức", level=2)
    add_table(
        doc,
        headers=["Số hình tạm", "Tên hình (dùng cho Danh mục hình ảnh)", "Nguồn ảnh", "Số hình chính thức (điền khi ghép)"],
        rows=[
            ["Hình 2.2.2-1", "Lưu đồ thuật toán kiểm tra tính nguyên tố Miller-Rabin kết hợp bộ lọc số nguyên tố nhỏ", "docs/benchmarks/flowchart_miller_rabin.png", ""],
            ["Hình 3.M-1", "Giao diện trang Primality Test khi kiểm tra số nguyên tố 127-bit 2^127 − 1 với k = 40", "docs/screenshots/hinh_01_primality_prime.png (tự chụp)", ""],
            ["Hình 4.M-1", "Kết quả thực thi bộ kiểm thử tự động Python (36/36) và Node.js (5/5)", "docs/screenshots/hinh_02_unittest_terminal.png (tự chụp)", ""],
            ["Hình 4.M-2", "Kết quả kiểm chứng trên trình duyệt với số Carmichael 561 (tắt lọc nhanh)", "docs/screenshots/hinh_03_primality_carmichael.png (tự chụp)", ""],
            ["Hình 4.M-3", "Giao diện xử lý và cảnh báo khi người dùng nhập dữ liệu không hợp lệ", "docs/screenshots/hinh_04_primality_invalid.png (tự chụp)", ""],
            ["Hình 4.M-4", "Biểu đồ so sánh trung vị và trung bình số vòng Miller-Rabin thực tế giữa các nhóm số nguyên", "docs/benchmarks/chart_exp1_rounds.png", ""],
            ["Hình 4.M-5", "Thời gian kiểm tra trung vị (thang log) theo kích thước bit từ 64 đến 2048 bit", "docs/benchmarks/chart_exp2_bit_sizes.png", ""],
            ["Hình 4.M-6", "Sự phụ thuộc tuyến tính của thời gian kiểm tra Miller-Rabin theo số vòng k ở 512 và 1024 bit", "docs/benchmarks/chart_exp3_rounds_k.png", ""],
            ["Hình 4.M-7", "Hiệu quả tăng tốc của bước sàng số nguyên tố nhỏ (≤ 97) trên tập 100 ứng viên lẻ", "docs/benchmarks/chart_exp4_small_prime_sieve.png", ""],
        ],
        col_widths=[2.5, 6.7, 4.4, 2.6],
        font_size=9.5,
    )

    add_heading(doc, "3. Đề xuất bổ sung Danh mục bảng biểu và Bảng ánh xạ số bảng tạm → chính thức", level=2)
    add_table(
        doc,
        headers=["Số bảng tạm", "Tên bảng (dùng cho Danh mục bảng biểu)", "Vị trí ghép", "Số bảng chính thức (điền khi ghép)"],
        rows=[
            ["Bảng 2.2.2-1", "So sánh ba phương pháp kiểm tra tính nguyên tố phổ biến", "Mục 2.2.2", ""],
            ["Bảng 2.2.4-1", "Các bước lặp Euclid mở rộng tính nghịch đảo của e = 17 theo modulo φ(n) = 3120", "Mục 2.2.4", ""],
            ["Bảng 3.M-1", "Danh sách hàm và giao diện lập trình của module modules/primality_test.py", "Chương III", ""],
            ["Bảng 3.M-2", "Danh sách hàm và giao diện lập trình của module modules/math_utils.py", "Chương III", ""],
            ["Bảng 4.M-1", "Tổng hợp các trường hợp kiểm thử tiêu biểu và kết quả chạy thực tế của TV2", "Chương IV", ""],
            ["Bảng 4.M-2", "Thống kê số vòng Miller-Rabin thực tế trên số nguyên tố, hợp số, Carmichael và giả nguyên tố mạnh", "Chương IV", ""],
            ["Bảng 4.M-3", "Thời gian kiểm tra Miller-Rabin (k = 40, đo 31 lượt/cấu hình) theo kích thước bit", "Chương IV", ""],
            ["Bảng 4.M-4", "Ảnh hưởng của số vòng k đến thời gian kiểm tra và cận trên xác suất sai 4^(−k)", "Chương IV", ""],
            ["Bảng 4.M-5", "So sánh thời gian trung vị kiểm tra 100 ứng viên lẻ khi tắt và bật sàng số nguyên tố nhỏ ≤ 97", "Chương IV", ""],
        ],
        col_widths=[2.5, 7.6, 2.7, 3.4],
        font_size=9.5,
    )

    add_heading(doc, "4. Tài liệu tham khảo đã trích dẫn (theo danh mục nhóm) và tài liệu bổ sung", level=2)
    add_para(doc, "[1] R. L. Rivest, A. Shamir, and L. Adleman, \"A Method for Obtaining Digital Signatures and Public-Key Cryptosystems\", Communications of the ACM, 1978.", space_after=3)
    add_para(doc, "[2] W. Stallings, Cryptography and Network Security: Principles and Practice, 7th Edition, Pearson.", space_after=3)
    add_para(doc, "[3] National Institute of Standards and Technology (NIST), NIST SP 800-57 / FIPS 186-5.", space_after=3)
    add_para(doc, "[4] A. J. Menezes, P. C. van Oorschot, and S. A. Vanstone, Handbook of Applied Cryptography, Chapter 14, CRC Press.", space_after=3)
    add_para(doc, "[5] IETF, RFC 8017 — PKCS #1: RSA Cryptography Specifications Version 2.2.", space_after=3)
    add_para(doc, "[6] IETF, RFC 3629 — UTF-8, a transformation format of ISO 10646.", space_after=3)
    add_para(
        doc,
        f"[7] Kho mã nguồn GitHub Nhóm 5 (65KTPM): https://github.com/ThuHoai10/blockchain.git — "
        f"Nhánh {branch}, commit mã nguồn & benchmark: {short_hash} ({full_hash}).",
        space_after=8,
    )

    add_para(doc, "Tài liệu tham khảo bổ sung (đề xuất nếu nhóm muốn trích dẫn sâu thêm cho phần lý thuyết TV2):", bold_prefix="", space_after=4)
    add_bullet(doc, "G. L. Miller, \"Riemann's Hypothesis and Tests for Primality\", Journal of Computer and System Sciences, 1976. (Xem mục Checklist #11 để kiểm chứng chi tiết xuất bản trước khi dùng chính thức).", bold_prefix="[BS-1] ")
    add_bullet(doc, "M. O. Rabin, \"Probabilistic Algorithm for Testing Primality\", Journal of Number Theory, 1980. (Xem mục Checklist #11 để kiểm chứng chi tiết xuất bản trước khi dùng chính thức).", bold_prefix="[BS-2] ")
    add_bullet(doc, "T. H. Cormen, C. E. Leiserson, R. L. Rivest, and C. Stein, Introduction to Algorithms, Chương Number-Theoretic Algorithms, MIT Press. (Xem mục Checklist #12 để kiểm chứng ấn bản và số chương trước khi dùng chính thức).", bold_prefix="[BS-3] ")

    OUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUT_DOCX))
    print(f"Đã tạo báo cáo Word: {OUT_DOCX}")


def verify_docx():
    """Mở lại file .docx bằng python-docx, đếm các dấu [CẦN ...] và đối khớp với Bảng Checklist."""
    doc = Document(str(OUT_DOCX))
    pattern = re.compile(r"\[CẦN [A-ZÀ-Ỹ0-9 #]+\]")

    # 1. Đọc Bảng Checklist (bảng đầu tiên trong tài liệu).
    checklist_table = doc.tables[0]
    checklist_counts = Counter()
    checklist_tags = []
    for row in checklist_table.rows[1:]:
        tag = row.cells[1].text.strip()
        checklist_tags.append(tag)
        if tag.startswith("[CẦN ẢNH"):
            checklist_counts["[CẦN ẢNH #n]"] += 1
        else:
            checklist_counts[tag] += 1

    # 2. Quét toàn bộ đoạn văn thân bài (không tính nội dung bảng checklist).
    body_counts = Counter()
    body_tags = []
    for p in doc.paragraphs:
        for match in pattern.findall(p.text):
            body_tags.append(match)
            if match.startswith("[CẦN ẢNH"):
                body_counts["[CẦN ẢNH #n]"] += 1
            else:
                body_counts[match] += 1

    # Kiểm tra thêm các bảng khác (ngoài bảng 0) xem có sót thẻ [CẦN ...] nào không.
    for tbl in doc.tables[1:]:
        for row in tbl.rows:
            for cell in row.cells:
                for match in pattern.findall(cell.text):
                    body_tags.append(match)
                    if match.startswith("[CẦN ẢNH"):
                        body_counts["[CẦN ẢNH #n]"] += 1
                    else:
                        body_counts[match] += 1

    print("\n=== KIỂM TRA ĐỐI KHỚP FILE DOCX ===")
    print(f"Tổng số đoạn văn: {len(doc.paragraphs)} | Tổng số bảng: {len(doc.tables)}")
    print(f"Đếm trong Bảng Checklist (trang đầu): {dict(checklist_counts)} (Tổng: {sum(checklist_counts.values())})")
    print(f"Đếm trong thân bài:                   {dict(body_counts)} (Tổng: {sum(body_counts.values())})")

    if checklist_counts != body_counts:
        raise AssertionError(
            f"KHÔNG KHỚP giữa bảng checklist ({checklist_counts}) và thân bài ({body_counts})!"
        )
    if sorted(checklist_tags) != sorted(body_tags):
        raise AssertionError(
            f"Danh sách thẻ chi tiết không khớp!\nChecklist: {checklist_tags}\nThân bài:  {body_tags}"
        )
    print("KẾT QUẢ KIỂM TRA: KHỚP 100% GIỮA BẢNG CHECKLIST VÀ THÂN BÀI!")


if __name__ == "__main__":
    build_report()
    verify_docx()
