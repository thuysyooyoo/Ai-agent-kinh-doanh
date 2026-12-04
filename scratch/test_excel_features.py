import http.server
import socketserver
import threading
import os
import time
from playwright.sync_api import sync_playwright

PORT = 8092
DIRECTORY = os.path.abspath("scratch/web-uoctinhgia")

class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)
    def log_message(self, format, *args):
        pass

httpd = socketserver.TCPServer(("", PORT), Handler)
server_thread = threading.Thread(target=httpd.serve_forever, daemon=True)
server_thread.start()
print(f"Test server started at http://localhost:{PORT}")

errors_found = []

try:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(accept_downloads=True)
        page = context.new_page()

        # Listen for any console error or page error
        page.on("pageerror", lambda err: errors_found.append(f"PageError: {err}"))
        page.on("console", lambda msg: errors_found.append(f"ConsoleError: {msg.text}") if msg.type == "error" else None)

        page.goto(f"http://localhost:{PORT}/index.html")
        page.wait_for_selector("#login-overlay", state="visible")
        print("Login overlay visible")

        # Fill credentials
        page.fill("#login-username", "admin")
        page.fill("#login-password", "eureka2026")
        page.click("#login-submit-btn")

        # Wait for workspace to mount
        page.wait_for_selector("#app-root", state="visible", timeout=10000)
        print("Logged in successfully, app root mounted!")

        # Verify XLSX exists in window
        has_xlsx = page.evaluate("typeof window.XLSX !== 'undefined' && typeof window.XLSX.utils !== 'undefined'")
        print(f"window.XLSX defined: {has_xlsx}")
        assert has_xlsx, "XLSX must be defined in window!"

        # Check for LCL template button
        template_btn = page.query_selector("#lcl-template-btn")
        if not template_btn:
            print("Looking for other template buttons...")
            template_btns = page.query_selector_all("button:has-text('Tải mẫu Excel')")
            print(f"Found {len(template_btns)} 'Tải mẫu Excel' buttons")
            template_btn = template_btns[0] if template_btns else None

        assert template_btn, "Could not find 'Tải mẫu Excel' button!"
        print("Found 'Tải mẫu Excel' button. Clicking...")

        # Test download
        with page.expect_download(timeout=5000) as download_info:
            template_btn.click()
        download = download_info.value
        download_path = download.suggested_filename
        print(f"Successfully downloaded Excel template: {download_path}")

        # Check if any red error banner exists on the page
        red_banners = page.evaluate("""() => {
            const divs = Array.from(document.querySelectorAll('div'));
            return divs.filter(d => d.style.background === 'rgb(254, 226, 226)' || (d.textContent && d.textContent.includes('[Lỗi JS]'))).map(d => d.textContent);
        }""")
        print(f"Red error banners on page: {red_banners}")
        assert len(red_banners) == 0, f"Found error banner: {red_banners}"

        print("=== VERIFICATION PASSED 100% ===")
        browser.close()

finally:
    httpd.shutdown()
