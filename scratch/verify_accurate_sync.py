import time
import os
import json
import threading
from http.server import SimpleHTTPRequestHandler, HTTPServer
from playwright.sync_api import sync_playwright

def run_server(folder, port):
    os.chdir(folder)
    server = HTTPServer(('127.0.0.1', port), SimpleHTTPRequestHandler)
    server.serve_forever()

def verify_folder(target_folder, port):
    print(f"\n=======================================================")
    print(f"VERIFYING TARGET: {target_folder} on port {port}")
    print(f"=======================================================")
    
    server_thread = threading.Thread(target=run_server, args=(target_folder, port), daemon=True)
    server_thread.start()
    time.sleep(1)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        page.goto(f"http://127.0.0.1:{port}/index.html", wait_until="networkidle")
        page.fill("#login-username", "admin")
        page.fill("#login-password", "eureka2026")
        page.click("#login-form button[type='submit']")

        print("Waiting for sync from Google Sheets...")
        t0 = time.time()
        page.wait_for_function(
            "() => { const b = localStorage.getItem('eureka_buyers'); return b && JSON.parse(b).length > 0; }",
            timeout=30000
        )
        elapsed = time.time() - t0
        print(f"Synchronization completed in {elapsed:.2f}s!")

        # Check localStorage
        storage = page.evaluate("""() => {
            return {
                buyersCount: JSON.parse(localStorage.getItem('eureka_buyers') || '[]').length,
                usersCount: JSON.parse(localStorage.getItem('eureka_users') || '[]').length,
                toolsCount: JSON.parse(localStorage.getItem('eureka_support_tools') || '[]').length,
                seller: JSON.parse(localStorage.getItem('eureka_contract_seller_info') || 'null'),
                tariffs: JSON.parse(localStorage.getItem('eureka_tariffs') || 'null')
            };
        }""")

        print(f"Buyers count: {storage['buyersCount']}")
        print(f"Users count: {storage['usersCount']}")
        print(f"Tools count: {storage['toolsCount']}")
        print(f"Seller Name: {storage['seller']['name'] if storage['seller'] else 'None'}")
        print(f"Seller Tax: {storage['seller']['taxCode'] if storage['seller'] else 'None'}")
        print(f"Tariff phiUTBase: {storage['tariffs']['phiUTBase'] if storage['tariffs'] else 'None'}")

        # Check DOM Elements
        ui_res = page.evaluate("""() => {
            const adminTabBtn = document.getElementById('tab-btn-admin');
            if (adminTabBtn) adminTabBtn.click();

            const sName = document.getElementById('cfg-seller-name')?.value;
            const sTax = document.getElementById('cfg-seller-tax')?.value;
            const sRep = document.getElementById('cfg-seller-rep')?.value;
            const sOffice = document.getElementById('cfg-seller-office')?.value;

            const buyerSelect = document.getElementById('contract-buyer-select');
            const buyerSelectOptions = buyerSelect ? Array.from(buyerSelect.options).map(o => o.text) : [];
            const buyerTableRows = document.querySelectorAll('#admin-buyer-list-body tr').length;

            return {
                sName,
                sTax,
                sRep,
                sOffice,
                buyerSelectCount: buyerSelectOptions.length,
                buyerSelectSample: buyerSelectOptions.slice(0, 4),
                buyerTableRows
            };
        }""")

        print(f"\nUI Verification for {os.path.basename(target_folder)}:")
        print(f"  Seller Form Name: '{ui_res['sName']}'")
        print(f"  Seller Form Tax: '{ui_res['sTax']}'")
        print(f"  Buyer Dropdown Count: {ui_res['buyerSelectCount']}")
        print(f"  Buyer Dropdown Sample: {ui_res['buyerSelectSample']}")
        print(f"  Buyer Admin Table Rows: {ui_res['buyerTableRows']}")

        browser.close()

if __name__ == '__main__':
    root = r"D:\AI AGENT THUY\AI agent Kinh doanh"
    verify_folder(os.path.join(root, "website_test"), 8911)
    verify_folder(os.path.join(root, "website"), 8912)
