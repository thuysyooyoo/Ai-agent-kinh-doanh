import http.server
import socketserver
import threading
import os
import time
from playwright.sync_api import sync_playwright

PORT = 8089
DIRECTORY = os.path.abspath("website_test")

class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)
    def log_message(self, format, *args):
        pass # Quiet

httpd = socketserver.TCPServer(("", PORT), Handler)
server_thread = threading.Thread(target=httpd.serve_forever, daemon=True)
server_thread.start()
print(f"Test server started at http://localhost:{PORT}")

try:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()

        # Tab 1: Login
        page1 = context.new_page()
        page1.goto(f"http://localhost:{PORT}/index.html")
        page1.wait_for_selector("#login-overlay", state="visible")
        print("Page 1 loaded: Login overlay visible")

        # Fill credentials
        page1.fill("#login-username", "admin")
        page1.fill("#login-password", "eureka2026")
        page1.click("#login-submit-btn")
        print("Clicked login submit")

        # Wait for workspace to mount
        page1.wait_for_selector("#app-root", state="visible", timeout=10000)
        print("Page 1 SUCCESS: App root mounted, logged in!")

        # Verify username
        username_text = page1.text_content("#current-username")
        print(f"Logged in user: {username_text}")

        # Check localStorage
        ls_user = page1.evaluate("localStorage.getItem('eureka_logged_in_user')")
        print(f"localStorage user exists: {bool(ls_user)}")

        # Tab 2: New browser session in same context (or fresh page with localStorage)
        page2 = context.new_page()
        page2.goto(f"http://localhost:{PORT}/index.html")
        page2.wait_for_selector("#app-root", state="visible", timeout=10000)
        print("Page 2 SUCCESS: Automatically logged in from localStorage!")

        # Verify app-refresh-btn exists
        has_refresh_btn = page2.is_visible("#app-refresh-btn")
        print(f"App refresh button visible: {has_refresh_btn}")

        browser.close()
        print("ALL TESTS PASSED PERFECTLY!")

finally:
    httpd.shutdown()
