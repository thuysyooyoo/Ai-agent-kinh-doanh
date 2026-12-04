import os
import time
import json
import threading
from http.server import SimpleHTTPRequestHandler, HTTPServer
from playwright.sync_api import sync_playwright

def run_server(folder, port):
    os.chdir(folder)
    server = HTTPServer(('127.0.0.1', port), SimpleHTTPRequestHandler)
    server.serve_forever()

def test_full_login_sync(folder_path, port):
    print(f"\n=======================================================")
    print(f"TESTING FULL LOGIN & SHEET SYNC: {folder_path} (port {port})")
    print(f"=======================================================")

    server_thread = threading.Thread(target=run_server, args=(folder_path, port), daemon=True)
    server_thread.start()
    time.sleep(1)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()

        console_logs = []
        page.on("console", lambda msg: console_logs.append(f"[{msg.type}] {msg.text}"))
        page.on("pageerror", lambda err: console_logs.append(f"[ERROR] {err}"))

        page.goto(f"http://127.0.0.1:{port}/index.html", wait_until="networkidle", timeout=30000)
        time.sleep(2)

        print("Filling login form...")
        page.fill("#login-username", "admin")
        page.fill("#login-password", "eureka2026")
        page.click("#login-form button[type='submit']")

        print("Waiting for login and Google Sheets synchronization (7 seconds)...")
        time.sleep(7)

        # 1. LocalStorage verification
        storage = page.evaluate("""() => {
            return {
                tariffs: JSON.parse(localStorage.getItem('eureka_tariffs') || 'null'),
                users: JSON.parse(localStorage.getItem('eureka_users') || 'null'),
                buyers: JSON.parse(localStorage.getItem('eureka_buyers') || 'null'),
                seller: JSON.parse(localStorage.getItem('eureka_contract_seller_info') || 'null'),
                tools: JSON.parse(localStorage.getItem('eureka_support_tools') || 'null')
            };
        }""")

        print("\n--- [1] LOCALSTORAGE POST-LOGIN ---")
        tariffs = storage.get('tariffs') or {}
        users = storage.get('users') or []
        buyers = storage.get('buyers') or []
        seller = storage.get('seller') or {}
        tools = storage.get('tools') or []

        print(f"Tariffs loaded: {bool(tariffs)}")
        print(f"  phiUTBase: {tariffs.get('phiUTBase')}")
        print(f"  cuerQTQC: {tariffs.get('cuerQTQC')}")
        print(f"Users synced: {len(users)} users")
        print(f"Buyers synced: {len(buyers)} buyers")
        if buyers:
            print(f"  First 3 buyers: {[b.get('name') for b in buyers[:3]]}")
        print(f"Tools synced: {len(tools)} tools")
        if tools:
            print(f"  First 3 tools: {[t.get('name') for t in tools[:3]]}")
        print(f"Seller loaded: {bool(seller)}")
        print(f"  Seller Name: {seller.get('name')}")
        print(f"  Seller Tax: {seller.get('taxCode')}")

        # 2. UI DOM element checks
        ui_res = page.evaluate("""() => {
            // Click admin settings tab to render tables and forms
            const adminTabBtn = document.getElementById('tab-btn-admin');
            if (adminTabBtn) adminTabBtn.click();

            const sName = document.getElementById('cfg-seller-name')?.value;
            const sTax = document.getElementById('cfg-seller-tax')?.value;
            const sRep = document.getElementById('cfg-seller-rep')?.value;
            const sOffice = document.getElementById('cfg-seller-office')?.value;

            const phiUT = document.getElementById('cfg-phi-ut-base')?.value;
            const vcQC = document.getElementById('cfg-phi-vc-tq-qc')?.value;

            const buyerSelect = document.getElementById('contract-buyer-select');
            const buyerSelectOptions = buyerSelect ? Array.from(buyerSelect.options).map(o => o.text) : [];

            const buyerTableRows = document.querySelectorAll('#admin-buyer-list-body tr').length;
            const toolsGridCount = document.querySelectorAll('#support-tools-grid .tool-card, #support-tools-grid > div').length;

            return {
                sName,
                sTax,
                sRep,
                sOffice,
                phiUT,
                vcQC,
                buyerSelectCount: buyerSelectOptions.length,
                buyerSelectSample: buyerSelectOptions.slice(0, 5),
                buyerTableRows,
                toolsGridCount
            };
        }""")

        print("\n--- [2] UI DOM VERIFICATION ---")
        print(f"Seller Name input: '{ui_res.get('sName')}'")
        print(f"Seller Tax input: '{ui_res.get('sTax')}'")
        print(f"Seller Rep input: '{ui_res.get('sRep')}'")
        print(f"Phi UT Base input: '{ui_res.get('phiUT')}'")
        print(f"Phi VC QC input: '{ui_res.get('vcQC')}'")
        print(f"Buyer dropdown count: {ui_res.get('buyerSelectCount')}")
        print(f"Buyer dropdown sample: {ui_res.get('buyerSelectSample')}")
        print(f"Admin buyers table rows: {ui_res.get('buyerTableRows')}")
        print(f"Tools displayed count: {ui_res.get('toolsGridCount')}")

        browser.close()

if __name__ == '__main__':
    root_dir = r"D:\AI AGENT THUY\AI agent Kinh doanh"
    test_full_login_sync(os.path.join(root_dir, "website_test"), port=8895)
    test_full_login_sync(os.path.join(root_dir, "website"), port=8896)
