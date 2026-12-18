"""Kiểm tra Chrome thật và chụp giao diện sáng; không ghi đè ảnh TV4 cũ."""
import argparse
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from urllib.error import URLError
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs/evidence/tv4/light_ui"
STYLE_PROBE = """Array.from(document.querySelectorAll('*')).map(e=>{let s=getComputedStyle(e);return [e.tagName,e.id,s.color,s.backgroundColor,s.fontFamily,s.fontSize,s.display,s.borderColor,s.padding,s.margin]})"""


def run_tests():
    results = []
    for name, command in (("python_tests", [sys.executable, "-m", "unittest", "discover", "-v"]),
                          ("javascript_tests", ["node", "--test", "tests/test_ui.js", "tests/test_primality_ui.js"])):
        result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
                                env={**os.environ, "PYTHONUTF8": "1"})
        (OUT / f"{name}.txt").write_text(result.stdout + result.stderr, encoding="utf-8")
        results.append({"command": command, "exit_code": result.returncode})
        if result.returncode:
            raise RuntimeError(result.stdout + result.stderr)
    return results


def is_ready(url):
    try:
        with urlopen(url, timeout=2) as response:
            return response.status == 200
    except (URLError, TimeoutError):
        return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--browser", default=r"C:\Program Files\Google\Chrome\Application\chrome.exe")
    parser.add_argument("--skip-tests", action="store_true", help="Chỉ dùng khi điều chỉnh ảnh; lần bàn giao phải chạy cả test")
    args = parser.parse_args()
    from playwright.sync_api import sync_playwright, expect
    OUT.mkdir(parents=True, exist_ok=True)
    (ROOT / ".tools").mkdir(exist_ok=True)
    report = {"created_at": datetime.now(timezone(timedelta(hours=7))).isoformat(),
              "tests": [] if args.skip_tests else run_tests(), "key_checks": [], "viewports": []}
    process = None
    log = None
    url = "http://127.0.0.1:8000/"
    try:
        if not is_ready(url):
            log = (ROOT / ".tools/light-ui-server.log").open("w", encoding="utf-8")
            process = subprocess.Popen([sys.executable, "server.py"], cwd=ROOT, stdout=log, stderr=log,
                                       env={**os.environ, "PYTHONUTF8": "1"})
            for _ in range(100):
                if is_ready(url):
                    break
                if process.poll() is not None:
                    raise RuntimeError("Không khởi động được server.py")
                time.sleep(.1)
            else:
                raise RuntimeError("Hết thời gian chờ server.py")
        report["reused_running_server"] = process is None
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(executable_path=args.browser, headless=True)
            context = browser.new_context(viewport={"width": 1440, "height": 900}, permissions=["clipboard-read", "clipboard-write"])
            context.route("https://**/*", lambda route: route.abort())
            page = context.new_page()
            errors, network_requests, console_errors = [], [], []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.on("request", lambda request: network_requests.append(request.url))
            page.on("console", lambda message: console_errors.append(message.text) if message.type == "error" else None)
            page.goto(url, wait_until="networkidle")

            def shot(filename, selector=None):
                if selector:
                    page.locator(selector).screenshot(path=str(OUT / filename), animations="disabled")
                else:
                    page.evaluate("window.scrollTo(0, 0)")
                    page.screenshot(path=str(OUT / filename), full_page=True, animations="disabled")

            def no_overflow():
                assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"), "Trang tràn ngang"

            expect(page.locator("#encrypt")).to_be_disabled()
            expect(page.locator("#decrypt")).to_be_disabled()
            assert page.locator("#metric-key-bits").inner_text() == "—"
            assert page.locator("#metric-match").inner_text() == "Chưa đối chiếu"
            assert page.evaluate("getComputedStyle(document.body).backgroundColor") == "rgb(244, 247, 251)"
            # Chứng minh các điều khiển có thể tiếp cận bằng bàn phím, focus nhìn thấy.
            page.keyboard.press("Tab")
            assert page.evaluate("document.activeElement.className") == "skip-link"
            page.keyboard.press("Enter")
            page.locator("#bits").focus()
            page.keyboard.press("Tab")
            expect(page.locator("#generate")).to_be_focused()
            assert page.locator("#generate").evaluate("e => getComputedStyle(e).outlineStyle") != "none"
            page.locator("#generate").blur()
            shot("01_initial_dashboard.png")
            message = "Xin chào Hưng! 🔐\nBlockchain 2026 — RSA"
            for bits in (512, 768, 1024, 2048):
                page.select_option("#bits", str(bits))
                page.click("#generate")
                expect(page.locator("#encrypt")).to_be_enabled(timeout=120000)
                expect(page.locator("#key-info")).to_contain_text(f"p · {bits // 2} bit")
                expect(page.locator("#key-info")).to_contain_text(f"q · {bits // 2} bit")
                expect(page.locator("#key-info")).to_contain_text(f"n · {bits} bit")
                expect(page.locator("#private-values")).to_be_hidden()
                page.click("#toggle-private")
                expect(page.locator("#private-values")).to_be_visible()
                assert page.locator("#private-n").inner_text() == page.locator("#public-n").inner_text()
                if bits == 1024:
                    shot("02_key_generation.png", "#key-generation")
                page.click("#toggle-private")
                expect(page.locator("#private-values")).to_be_hidden()
                page.click('[data-copy="public"]')
                expect(page.locator("#status-text")).to_have_text("Đã sao chép khóa công khai")
                copied = page.evaluate("navigator.clipboard.readText()")
                assert json.loads(copied)["n"] == page.locator("#public-n").inner_text()
                page.click('[data-copy="private"]')
                expect(page.locator("#status-text")).to_have_text("Đã sao chép khóa riêng")
                private = json.loads(page.evaluate("navigator.clipboard.readText()"))
                assert private["d"] == page.locator("#private-d").inner_text()
                page.fill("#message", message)
                expect(page.locator("#input-count")).to_have_text(f"{len(message)} ký tự Unicode · {len(message.encode('utf-8'))} byte UTF-8")
                page.click("#encrypt")
                expect(page.locator("#decrypt")).to_be_enabled(timeout=30000)
                expect(page.locator("#metric-bytes")).to_have_text(str(len(message.encode("utf-8"))))
                expect(page.locator("#metric-characters")).to_have_text(str(len(message)))
                page.click("#copy-cipher")
                expect(page.locator("#status-text")).to_have_text("Đã sao chép bản mã")
                cipher = json.loads(page.evaluate("navigator.clipboard.readText()"))
                assert len(cipher) == len(message.encode("utf-8"))
                assert all(isinstance(item, str) for item in cipher)
                cipher_text = page.locator("#ciphertext").inner_text()
                page.click("#toggle-cipher")
                expect(page.locator("#toggle-cipher")).to_have_attribute("aria-expanded", "true")
                assert page.locator("#ciphertext").inner_text() == cipher_text
                page.click("#toggle-cipher")
                if bits == 1024:
                    shot("03_encryption.png", "#message-workspace")
                page.fill("#message", "Nội dung đã sửa sau mã hóa")
                page.click("#decrypt")
                expect(page.locator("#match-result")).to_contain_text("Thông điệp khôi phục khớp với thông điệp ban đầu.", timeout=60000)
                expect(page.locator("#metric-match")).to_have_text("✓ Khớp")
                assert page.locator("#plaintext").inner_text() == message
                page.click("#copy-plaintext")
                expect(page.locator("#status-text")).to_have_text("Đã sao chép văn bản giải mã")
                copied_message = page.evaluate("navigator.clipboard.readText()")
                # Clipboard Windows chuẩn hóa xuống dòng thành CRLF; nội dung Unicode vẫn nguyên vẹn.
                assert copied_message.replace("\r\n", "\n") == message, repr(copied_message)
                no_overflow()
                report["key_checks"].append({"bits": bits, "matches": True, "key_info": page.locator("#key-info").inner_text(), "clipboard_roundtrip": True})
                if bits == 1024:
                    shot("04_decryption_success.png", "#message-workspace")
                    shot("05_experiment_metrics.png", "#experiment")
                    shot("06_timing_chart.png", ".timing-chart")
            shot("09_full_dashboard.png")
            # Kiểm tra đầy đủ responsive trên dữ liệu thật với khóa 2048 bit.
            page.click("#toggle-private")
            for width, height in ((1920, 1080), (1440, 900), (1366, 768), (768, 1024), (390, 844), (375, 812)):
                page.set_viewport_size({"width": width, "height": height})
                no_overflow()
                report["viewports"].append({"width": width, "height": height, "horizontal_overflow": False})
                if width == 390:
                    shot("08_mobile_layout.png")
            page.set_viewport_size({"width": 1440, "height": 900})
            page.fill("#message", "")
            page.click("#encrypt")
            expect(page.locator("#operation-status")).to_have_attribute("data-state", "error")
            expect(page.locator("#status-text")).to_contain_text("không được để trống")
            expect(page.locator("#decrypt")).to_be_disabled()
            expect(page.locator("#metric-encryption")).to_have_text("—")
            shot("07_error_handling.png")
            # Clipboard bị từ chối: kiểm tra nhánh lỗi bằng cách giả lập quyền bị từ chối.
            page.evaluate("() => { navigator.clipboard.writeText = async () => { throw new DOMException('Denied', 'NotAllowedError'); }; }")
            page.click('[data-copy="public"]')
            expect(page.locator("#status-text")).to_contain_text("chọn văn bản thủ công")
            report["clipboard_denial_handled"] = True
            report["rsa_external_requests"] = [request for request in network_requests if not request.startswith(url)]
            assert report["rsa_external_requests"] == []
            # Trình duyệt có thể log HTTP 400 ở case nhập rỗng; không được có lỗi script.
            report["console_errors"] = list(console_errors)
            # Case nhập rỗng cố ý nhận HTTP 400; các lỗi console khác cần được xem xét.
            report["unexpected_console_errors"] = [text for text in console_errors if "400 (Bad Request)" not in text]
            assert not report["unexpected_console_errors"], report["unexpected_console_errors"]
            report["page_errors"] = list(errors)
            assert not errors, errors
            page.get_by_role("link", name="Kiểm tra số nguyên tố", exact=True).click()
            expect(page.locator("#number-input")).to_be_visible()
            before_path = ROOT / ".tools/primality_before_light.json"
            if before_path.exists():
                before = json.loads(before_path.read_text(encoding="utf-8"))
                assert page.evaluate(STYLE_PROBE) == before, "Style trang TV2 đã thay đổi"
                report["primality_computed_styles_unchanged"] = True
            for number, expected in (("1009", "có khả năng là số nguyên tố"), ("561", "hợp số")):
                page.fill("#number-input", number)
                page.fill("#rounds-input", "20")
                page.click("#check-primality")
                expect(page.locator("#verdict-badge")).to_have_text(expected, timeout=30000)
            report["primality_regression"] = True
            assert not errors, errors
            report["browser_version"] = browser.version
            browser.close()
        (OUT / "browser_results.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("Đã kiểm tra website thật và lưu 9 ảnh light_ui.", flush=True)
    finally:
        if process is not None:
            process.terminate()
            process.wait(timeout=10)
        if log is not None:
            log.close()


if __name__ == "__main__":
    main()
