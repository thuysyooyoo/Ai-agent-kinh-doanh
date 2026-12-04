import http.server
import socketserver
import threading
import os
from playwright.sync_api import sync_playwright

PORT = 8090
DIRECTORY = os.path.abspath("website_test")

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
        context = browser.new_context()

        page = context.new_page()
        # BLOCK jsdelivr CDN completely!
        page.route("**/*jsdelivr*", lambda route: route.abort())

        page.goto(f"http://localhost:{PORT}/index.html")
        page.wait_for_selector("#login-overlay", state="visible")

        # Fill credentials
        page.fill("#login-username", "admin")
        page.fill("#login-password", "eureka2026")
        page.click("#login-submit-btn")

        # Wait for workspace to mount despite CDN blocked!
        page.wait_for_selector("#app-root", state="visible", timeout=10000)
        print("TEST PASSED: Logged in successfully even with CDN completely blocked!")

        user_text = page.text_content("#current-username")
        print(f"Logged in user: {user_text}")

        # Check no error message shown
        err_visible = page.is_visible("#login-error-msg")
        print(f"Error msg visible: {err_visible}")

        browser.close()

finally:
    httpd.shutdown()
