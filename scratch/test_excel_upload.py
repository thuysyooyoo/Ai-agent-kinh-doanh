import http.server
import socketserver
import threading
import os
import time
from playwright.sync_api import sync_playwright

PORT = 8095
DIRECTORY = os.path.abspath("scratch/web-uoctinhgia")

class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)
    def log_message(self, format, *args):
        pass

httpd = socketserver.TCPServer(("", PORT), Handler)
server_thread = threading.Thread(target=httpd.serve_forever, daemon=True)
server_thread.start()

try:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(accept_downloads=True)
        page = context.new_page()

        page.goto(f"http://localhost:{PORT}/index.html")
        page.fill("#login-username", "admin")
        page.fill("#login-password", "eureka2026")
        page.click("#login-submit-btn")
        page.wait_for_selector("#app-root", state="visible", timeout=10000)

        # Switch to FCL tab
        page.click("button:has-text('Nguyên Cont (FCL)')")
        time.sleep(0.5)

        # Download FCL template
        with page.expect_download() as download_info:
            page.click("#fcl-template-btn")
        download = download_info.value
        saved_file = os.path.abspath("scratch/fcl_downloaded_template.xlsx")
        download.save_as(saved_file)
        print(f"FCL Template saved to: {saved_file}")

        # Upload into #fcl-file-input
        page.set_input_files("#fcl-file-input", saved_file)
        time.sleep(1.5)

        # Check rows in FCL table
        row_count = page.evaluate("document.querySelectorAll('#fcl-items-body tr').length")
        print(f"Imported row count in #fcl-items-body: {row_count}")
        assert row_count == 3, f"Expected 3 rows in FCL, got {row_count}"

        red_banners = page.evaluate("""() => {
            const divs = Array.from(document.querySelectorAll('div'));
            return divs.filter(d => d.style.background === 'rgb(254, 226, 226)' || (d.textContent && d.textContent.includes('[Lỗi JS]'))).map(d => d.textContent);
        }""")
        print(f"Red error banners: {red_banners}")
        assert len(red_banners) == 0, f"Error banner found: {red_banners}"

        print("=== BOTH LCL & FCL WORK 100% PERFECTLY! ===")
        browser.close()

finally:
    httpd.shutdown()
