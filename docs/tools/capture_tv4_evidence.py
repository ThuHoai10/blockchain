"""Chạy kiểm thử và chụp website thật bằng Playwright (dependency tùy chọn)."""
import argparse
from datetime import datetime, timedelta, timezone
import html
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
from urllib.error import URLError
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs/evidence/tv4"


def run_checks():
    results = []
    for name, command in (("python_tests", [sys.executable, "-m", "unittest", "discover", "-v"]),
                          ("javascript_tests", ["node", "--test", "tests/test_ui.js", "tests/test_primality_ui.js"])):
        result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
                                env={**os.environ, "PYTHONUTF8": "1"})
        output = result.stdout + result.stderr
        (OUT / f"{name}.txt").write_text(output, encoding="utf-8")
        results.append({"name": name, "command": command, "exit_code": result.returncode})
        print(f"{name}: exit {result.returncode}", flush=True)
        if result.returncode:
            raise RuntimeError(output)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--browser", default=r"C:\Program Files\Google\Chrome\Application\chrome.exe")
    args = parser.parse_args()
    from playwright.sync_api import sync_playwright, expect
    OUT.mkdir(parents=True, exist_ok=True)
    (ROOT / ".tools").mkdir(exist_ok=True)
    report = {"created_at": datetime.now(timezone(timedelta(hours=7))).isoformat(), "checks": run_checks(), "browser_checks": []}
    report["source_commit"] = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    # Không chiếm hay dừng server có sẵn của người dùng.
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 8000))
    with (ROOT / ".tools/server_evidence.log").open("w", encoding="utf-8") as log:
        process = subprocess.Popen([sys.executable, "server.py"], cwd=ROOT,
                                   stdout=log, stderr=log, env={**os.environ, "PYTHONUTF8": "1"})
        try:
            for _ in range(100):
                if process.poll() is not None:
                    raise RuntimeError("server.py dừng bất thường, xem .tools/server_evidence.log")
                try:
                    with urlopen("http://127.0.0.1:8000", timeout=1):
                        break
                except URLError:
                    time.sleep(.1)
            else:
                raise RuntimeError("Hết thời gian chờ server.py")
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(executable_path=args.browser, headless=True)
                report["browser_version"] = browser.version
                page = browser.new_page(viewport={"width": 1440, "height": 1080}, device_scale_factor=1)
                # Font Google có sẵn từ main là tùy chọn; kiểm chứng vẫn chạy khi không tải được font ngoài.
                page.route("https://fonts.googleapis.com/**", lambda route: route.abort())
                page.route("https://fonts.gstatic.com/**", lambda route: route.abort())
                report["external_fonts_blocked_for_offline_check"] = True
                errors = []
                page.on("pageerror", lambda error: errors.append(str(error)))
                page.goto("http://127.0.0.1:8000", wait_until="networkidle")

                def shot(filename):
                    page.screenshot(path=str(OUT / filename), full_page=True, animations="disabled")

                expect(page.locator("#encrypt")).to_be_disabled()
                expect(page.locator("#decrypt")).to_be_disabled()
                shot("01_initial.png")
                for bits in (512, 768, 1024, 2048):
                    page.select_option("#bits", str(bits))
                    page.click("#generate")
                    expect(page.locator("#encrypt")).to_be_enabled(timeout=120000)
                    expect(page.locator("#key-info")).to_contain_text(f"p · {bits // 2} bit")
                    expect(page.locator("#key-info")).to_contain_text(f"q · {bits // 2} bit")
                    expect(page.locator("#key-info")).to_contain_text(f"n · {bits} bit")
                    shot(f"02_keygen_{bits}.png")
                    message = "Xin chào Hưng! 😀\nRSA 0123 @#"
                    page.fill("#message", message)
                    page.click("#encrypt")
                    expect(page.locator("#decrypt")).to_be_enabled(timeout=30000)
                    expect(page.locator("#metric-characters")).to_have_text(str(len(message)))
                    expect(page.locator("#metric-bytes")).to_have_text(str(len(message.encode("utf-8"))))
                    if bits == 1024:
                        shot("03_encrypt_vietnamese.png")
                    page.fill("#message", "Ô nhập đã thay đổi sau mã hóa")
                    page.click("#decrypt")
                    expect(page.locator("#match-result")).to_contain_text("khớp với thông điệp ban đầu", timeout=60000)
                    expect(page.locator("#plaintext")).to_have_text(message)
                    report["browser_checks"].append({"key_bits": bits, "key_info": page.locator("#key-info").inner_text(),
                        "message": message, "metrics": page.locator(".rsa-metrics table").inner_text(), "matches": True})
                    if bits == 1024:
                        shot("04_decrypt_match.png")
                        page.locator(".rsa-metrics").screenshot(path=str(OUT / "05_metrics_and_timing_chart.png"))
                # Bắt đầu yêu cầu sai phải xóa số liệu lần thành công trước.
                page.fill("#message", "")
                page.click("#encrypt")
                expect(page.locator("#status-text")).to_contain_text("không được để trống")
                expect(page.locator("#decrypt")).to_be_disabled()
                expect(page.locator("#metric-encryption")).to_have_text("—")
                shot("06_invalid_message.png")
                # Kiểm tra không tràn theo chiều ngang trên màn hình điện thoại.
                page.set_viewport_size({"width": 390, "height": 844})
                if page.locator("#private-values").is_hidden():
                    page.click("#toggle-private")
                page.locator("#private-n").scroll_into_view_if_needed()
                expect(page.locator("#private-n")).not_to_be_empty()
                page.evaluate("window.scrollTo(0, 0)")
                assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
                shot("07_mobile.png")
                report["mobile_overflow"] = False
                # Trang TV2 giữ chức năng kiểm tra nguyên tố và hợp số.
                page.set_viewport_size({"width": 1440, "height": 1080})
                page.goto("http://127.0.0.1:8000/primality.html", wait_until="networkidle")
                report["primality_html_loaded"] = page.locator("#number-input").count() == 1
                assert report["primality_html_loaded"]
                for number, expected in (("1009", "có khả năng là số nguyên tố"), ("561", "hợp số")):
                    page.fill("#number-input", number)
                    page.fill("#rounds-input", "20")
                    page.click("#check-primality")
                    expect(page.locator("#verdict-badge")).to_have_text(expected, timeout=30000)
                report["primality_prime_and_composite"] = True
                shot("09_primality_regression.png")
                assert not errors, errors
                report["page_errors"] = errors
                # Ảnh của log kiểm thử thật, hiển thị trong trình duyệt để dễ đưa vào báo cáo.
                logs = "\n\n".join((OUT / f"{name}.txt").read_text(encoding="utf-8") for name in ("python_tests", "javascript_tests"))
                page.set_content('<html lang="vi"><meta charset="utf-8"><body style="background:#10120f;color:#e7f1dc;padding:28px;font:14px monospace"><h1>Kết quả kiểm thử thực tế TV4</h1><p>Nội dung log của hai lệnh kiểm thử, không phải ảnh terminal.</p><pre style="white-space:pre-wrap">' + html.escape(logs) + '</pre></body></html>')
                shot("08_test_results.png")
                browser.close()
        finally:
            process.terminate()
            process.wait(timeout=10)
    (OUT / "evidence_results.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Đã lưu ảnh và log thực tế vào {OUT}", flush=True)


if __name__ == "__main__":
    main()
