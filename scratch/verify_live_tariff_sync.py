import os
import time
import json
import urllib.request
import ssl
from playwright.sync_api import sync_playwright

SUPABASE_URL = "https://ilnthvhyzgqyfavgyeoa.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImlsbnRodmh5emdxeWZhdmd5ZW9hIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTE0MDkxNDUsImV4cCI6MjEwNjk4NTE0NX0.B8NgRNCa6QF5xDuR0YYm9JFsxdXzG_iNouSxwHAWdi4"

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

def get_auth_token():
    login_data = json.dumps({'email': 'admin@eureka.local', 'password': 'eureka2026'}).encode('utf-8')
    login_req = urllib.request.Request(
        SUPABASE_URL + '/auth/v1/token?grant_type=password',
        data=login_data,
        headers={'apikey': SUPABASE_KEY, 'Content-Type': 'application/json'}
    )
    with urllib.request.urlopen(login_req, timeout=10, context=ctx) as resp:
        return json.loads(resp.read().decode('utf-8'))['access_token']

token = get_auth_token()

def get_supabase_tariff():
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

before = get_supabase_tariff()
print("Live check before updated_at:", before.get("updated_at"))

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()

    print("Navigating to https://uoctinhgia.netlify.app/ ...")
    page.goto("https://uoctinhgia.netlify.app/", wait_until="networkidle")

    # Login
    page.wait_for_selector("#login-username", state="visible")
    page.fill("#login-username", "admin")
    page.fill("#login-password", "eureka2026")
    page.click("#login-submit-btn")
    page.wait_for_selector("#app-root", state="visible", timeout=15000)
    print("Logged in on live Netlify site!")

    # Switch to Admin tab
    page.click("#header-admin-btn")
    page.wait_for_selector("#admin-sub-tariff", state="visible")
    print("Navigated to Admin Tab")

    # Click Save Tariffs
    page.click("#save-tariffs-btn")
    print("Clicked #save-tariffs-btn on live site")

    page.wait_for_selector(".toast", state="visible", timeout=15000)
    toast_msg = page.text_content(".toast")
    print(f"Live Toast: {toast_msg}")

    time.sleep(3)

    after = get_supabase_tariff()
    print("Live check after updated_at:", after.get("updated_at"))
    print("Live check phiUTBase:", after.get("tariff_data", {}).get("phiUTBase"))

    assert before.get("updated_at") != after.get("updated_at"), "Live site did not update Supabase!"
    print("VERIFIED LIVE DEPLOYMENT SUCCESSFUL!")
    browser.close()
