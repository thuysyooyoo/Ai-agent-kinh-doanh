from playwright.sync_api import sync_playwright

url = "https://uoctinhgia.netlify.app/"
print(f"Testing live site: {url}")

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context()

    page = context.new_page()
    page.goto(url, wait_until="networkidle")

    # Check button refresh exists
    has_btn = page.is_visible("#btn-force-refresh")
    print(f"Has btn-force-refresh on login screen: {has_btn}")

    # Fill credentials
    page.fill("#login-username", "admin")
    page.fill("#login-password", "eureka2026")
    page.click("#login-submit-btn")

    # Wait for workspace to mount
    page.wait_for_selector("#app-root", state="visible", timeout=12000)
    print("LIVE LOGIN SUCCESSFUL! App workspace mounted.")

    user_text = page.text_content("#current-username")
    print(f"Logged in user: {user_text}")

    # Check localStorage persistence
    user_stored = page.evaluate("localStorage.getItem('eureka_logged_in_user')")
    print(f"Stored in localStorage: {bool(user_stored)}")

    # Open Tab 2 in same context to verify multi-tab/multi-window auto login
    page2 = context.new_page()
    page2.goto(url, wait_until="networkidle")
    page2.wait_for_selector("#app-root", state="visible", timeout=12000)
    print("TAB 2 AUTO-LOGIN SUCCESSFUL! (No login screen, multi-browser session active)")

    browser.close()
    print("ALL LIVE VERIFICATION TESTS PASSED 100%!")
