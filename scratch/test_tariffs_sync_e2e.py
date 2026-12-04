import http.server
import socketserver
import threading
import os
import time
import json
import urllib.request
import ssl
from playwright.sync_api import sync_playwright

PORT = 8092
DIRECTORY = os.path.abspath("website_test")

class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)
    def log_message(self, format, *args):
        pass

httpd = socketserver.TCPServer(("", PORT), Handler)
server_thread = threading.Thread(target=httpd.serve_forever, daemon=True)
server_thread.start()
print(f"Test server started at http://localhost:{PORT}")

SUPABASE_URL = "https://ilnthvhyzgqyfavgyeoa.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImlsbnRodmh5emdxeWZhdmd5ZW9hIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTE0MDkxNDUsImV4cCI6MjEwNjk4NTE0NX0.B8NgRNCa6QF5xDuR0YYm9JFsxdXzG_iNouSxwHAWdi4"

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

def get_auth_token(email="admin@eureka.local", pwd="eureka2026"):
    login_data = json.dumps({'email': email, 'password': pwd}).encode('utf-8')
    login_req = urllib.request.Request(
        SUPABASE_URL + '/auth/v1/token?grant_type=password',
        data=login_data,
        headers={'apikey': SUPABASE_KEY, 'Content-Type': 'application/json'}
    )
    with urllib.request.urlopen(login_req, timeout=10, context=ctx) as resp:
        return json.loads(resp.read().decode('utf-8'))['access_token']

auth_token = get_auth_token()

def get_current_supabase_tariff(token):
    req = urllib.request.Request(
        f"{SUPABASE_URL}/rest/v1/tariffs?id=eq.00000000-0000-0000-0000-000000000001&select=*",
        headers={
            "apikey": SUPABASE_KEY,
            "Authorization": f"Bearer {token}"
        }
    )
    with urllib.request.urlopen(req, context=ctx) as resp:
        data = json.loads(resp.read().decode())
        return data[0] if data else None

before_tariff = get_current_supabase_tariff(auth_token)
print("Supabase before updated_at:", before_tariff.get("updated_at"))
print("Supabase before phiUTBase:", before_tariff.get("tariff_data", {}).get("phiUTBase"))

try:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()

        # Capture browser logs
        page.on("console", lambda msg: print(f"[Browser Console {msg.type}]: {msg.text}"))

        page.goto(f"http://localhost:{PORT}/index.html")
        page.wait_for_selector("#login-overlay", state="visible")
        print("Login overlay visible")

        # Fill credentials
        page.fill("#login-username", "admin")
        page.fill("#login-password", "eureka2026")
        page.click("#login-submit-btn")
        print("Clicked login submit")

        page.wait_for_selector("#app-root", state="visible", timeout=15000)
        print("Logged in, app root mounted!")

        # Click Admin tab button in header
        admin_btn = page.wait_for_selector("#header-admin-btn", state="visible")
        admin_btn.click()
        print("Clicked Admin tab button")

        # Wait for admin section
        page.wait_for_selector("#admin-sub-tariff", state="visible")
        print("Admin subtab visible")

        val_before = page.input_value("#cfg-phi-ut-base")
        print(f"Current #cfg-phi-ut-base value in UI: {val_before}")

        # Keep phiUTBase at 400.000
        page.fill("#cfg-phi-ut-base", "400.000")

        # Click Save Tariffs button
        print("Clicking #save-tariffs-btn...")
        page.click("#save-tariffs-btn")

        # Wait for toast
        page.wait_for_selector(".toast", state="visible", timeout=10000)
        toast_text = page.text_content(".toast")
        print(f"Toast displayed: {toast_text}")

        # Wait for network requests
        time.sleep(3)

        after_tariff = get_current_supabase_tariff(auth_token)
        print("Supabase after updated_at:", after_tariff.get("updated_at"))
        print("Supabase after phiUTBase:", after_tariff.get("tariff_data", {}).get("phiUTBase"))

        assert before_tariff.get("updated_at") != after_tariff.get("updated_at"), "Supabase updated_at did not change!"
        print("SUCCESS! Supabase was updated in real time via UI save button!")

        browser.close()

finally:
    httpd.shutdown()
