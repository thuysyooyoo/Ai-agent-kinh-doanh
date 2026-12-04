import time
from playwright.sync_api import sync_playwright

def test_live_site():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()

        page.on("console", lambda msg: print(f"CONSOLE [{msg.type}]: {msg.text}"))
        page.on("pageerror", lambda err: print(f"PAGEERROR: {err}"))

        print("Navigating to https://thuysyooyoo.github.io/web-uoctinhgia/ ...")
        page.goto("https://thuysyooyoo.github.io/web-uoctinhgia/", wait_until="networkidle")
        time.sleep(2)

        print("Entering credentials (admin / eureka2026)...")
        page.fill("#login-username", "admin")
        page.fill("#login-password", "eureka2026")
        page.click("#login-form button[type='submit']")

        print("Checking login overlay status...")
        page.wait_for_function(
            "() => document.getElementById('login-overlay').style.display === 'none'",
            timeout=15000
        )
        print(">>> LOGIN SUCCESSFUL! Overlay closed!")

        print("Waiting for Google Sheets sync (buyers)...")
        page.wait_for_function(
            "() => { const b = localStorage.getItem('eureka_buyers'); return b && JSON.parse(b).length > 0; }",
            timeout=25000
        )
        print(">>> Google Sheets Sync Completed!")

        results = page.evaluate("""() => {
            const u = sessionStorage.getItem('eureka_logged_in_user');
            const b = JSON.parse(localStorage.getItem('eureka_buyers') || '[]');
            const s = JSON.parse(localStorage.getItem('eureka_contract_seller_info') || 'null');
            const t = JSON.parse(localStorage.getItem('eureka_tariffs') || 'null');
            const tools = JSON.parse(localStorage.getItem('eureka_support_tools') || '[]');
            const users = JSON.parse(localStorage.getItem('eureka_users') || '[]');
            return {
                loggedUser: u ? JSON.parse(u) : null,
                buyersCount: b.length,
                usersCount: users.length,
                toolsCount: tools.length,
                sellerName: s ? s.name : null,
                phiUT: t ? t.phiUTBase : null
            };
        }""")

        print("\n--- LIVE GITHUB PAGES VERIFICATION RESULTS ---")
        print("Logged User:", results["loggedUser"])
        print("Buyers Count:", results["buyersCount"])
        print("Users Count:", results["usersCount"])
        print("Tools Count:", results["toolsCount"])
        print("Seller Name:", results["sellerName"])
        print("Phi UT Base:", results["phiUT"])

        browser.close()

if __name__ == "__main__":
    test_live_site()
