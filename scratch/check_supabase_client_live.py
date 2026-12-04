import time
from playwright.sync_api import sync_playwright

requests_log = []

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()

    def on_request(req):
        if "supabase" in req.url or "google" in req.url:
            requests_log.append(f"REQ: {req.method} {req.url}")
    def on_response(res):
        if "supabase" in res.url or "google" in res.url:
            try:
                body = res.text()[:250]
            except Exception as e:
                body = str(e)
            requests_log.append(f"RESP: {res.status} {res.url} -> {body}")

    page.on("request", on_request)
    page.on("response", on_response)
    page.on("console", lambda msg: print(f"[Browser Console {msg.type}] {msg.text}"))

    page.goto("https://uoctinhgia.netlify.app/")
    page.wait_for_selector("#login-overlay", state="visible")

    page.fill("#login-username", "admin")
    page.fill("#login-password", "eureka2026")
    page.click("#login-submit-btn")
    page.wait_for_selector("#app-root", state="visible", timeout=15000)
    print("Logged in!")

    # Click header-admin-btn
    page.click("#header-admin-btn")
    time.sleep(1)

    page.fill("#cfg-phi-ut-base", "555555")
    requests_log.clear()

    print("Clicking #save-tariffs-btn...")
    page.click("#save-tariffs-btn")
    
    # Wait for the network idle or 6 seconds
    page.wait_for_timeout(6000)

    print("\n=== NETWORK RESPONSES ===")
    for log in requests_log:
        print(log)

    browser.close()
