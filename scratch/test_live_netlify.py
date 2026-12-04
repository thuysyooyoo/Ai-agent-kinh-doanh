import os
import time
from playwright.sync_api import sync_playwright

try:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(accept_downloads=True)
        page = context.new_page()

        print("Navigating to live production site: https://uoctinhgia.netlify.app/ ...")
        page.goto("https://uoctinhgia.netlify.app/", wait_until="networkidle")

        # Fill credentials
        page.fill("#login-username", "admin")
        page.fill("#login-password", "eureka2026")
        page.click("#login-submit-btn")
        page.wait_for_selector("#app-root", state="visible", timeout=15000)
        print("Logged into live site successfully!")

        # Verify XLSX exists
        has_xlsx = page.evaluate("typeof window.XLSX !== 'undefined' && typeof window.XLSX.utils !== 'undefined'")
        print(f"Live window.XLSX: {has_xlsx}")
        assert has_xlsx, "XLSX is not defined on live site!"

        # Test downloading Excel template on live site
        with page.expect_download(timeout=10000) as download_info:
            page.click("#lcl-template-btn")
        download = download_info.value
        saved_file = os.path.abspath("scratch/live_downloaded_template.xlsx")
        download.save_as(saved_file)
        print(f"Live download template success: {saved_file} (Size: {os.path.getsize(saved_file)} bytes)")

        # Test uploading template back on live site
        page.set_input_files("#lcl-file-input", saved_file)
        time.sleep(1.5)

        row_count = page.evaluate("document.querySelectorAll('#lcl-items-body tr').length")
        print(f"Live imported row count: {row_count}")
        assert row_count == 3, f"Expected 3 rows on live site, got {row_count}"

        # Check for any error banner
        red_banners = page.evaluate("""() => {
            const divs = Array.from(document.querySelectorAll('div'));
            return divs.filter(d => d.style.background === 'rgb(254, 226, 226)' || (d.textContent && d.textContent.includes('[Lỗi JS]'))).map(d => d.textContent);
        }""")
        print(f"Live red banners: {red_banners}")
        assert len(red_banners) == 0, f"Error banner on live site: {red_banners}"

        print(">>> LIVE SITE VERIFICATION: 100% PASSED AND OPERATIONAL! <<<")
        browser.close()

except Exception as e:
    print(f"Error during live test: {e}")
    raise e
