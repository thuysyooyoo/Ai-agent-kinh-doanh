import os
import sys
import time
import json
import threading
from http.server import SimpleHTTPRequestHandler, HTTPServer
from playwright.sync_api import sync_playwright

def run_server(folder, port):
    os.chdir(folder)
    server = HTTPServer(('127.0.0.1', port), SimpleHTTPRequestHandler)
    server.serve_forever()

def test_folder(folder_path, port=8899):
    print(f"\n==========================================")
    print(f"TESTING TARGET: {folder_path} on port {port}")
    print(f"==========================================")
    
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

        print(f"Navigating to http://127.0.0.1:{port}/index.html ...")
        page.goto(f"http://127.0.0.1:{port}/index.html", wait_until="networkidle", timeout=30000)

        # Wait for Google Sheet synchronization
        print("Waiting for Google Sheets API to sync data...")
        time.sleep(5)

        # 1. Inspect localStorage
        data = page.evaluate("""() => {
            return {
                tariffs: JSON.parse(localStorage.getItem('eureka_tariffs') || 'null'),
                users: JSON.parse(localStorage.getItem('eureka_users') || 'null'),
                buyers: JSON.parse(localStorage.getItem('eureka_buyers') || 'null'),
                seller: JSON.parse(localStorage.getItem('eureka_contract_seller_info') || 'null'),
                tools: JSON.parse(localStorage.getItem('eureka_support_tools') || 'null')
            };
        }""")

        print("\n--- [1] LOCALSTORAGE SYNC RESULTS ---")
        tariffs = data.get('tariffs')
        users = data.get('users')
        buyers = data.get('buyers')
        seller = data.get('seller')
        tools = data.get('tools')

        print(f"Tariffs loaded: {tariffs is not None}")
        if tariffs:
            print(f"  phiUTBase: {tariffs.get('phiUTBase')}")
            print(f"  cuerQTQC: {tariffs.get('cuerQTQC')}")
            print(f"  vipRates keys: {list(tariffs.get('vipRates', {}).keys())}")

        print(f"Users count: {len(users) if users else 0}")
        print(f"Buyers count: {len(buyers) if buyers else 0}")
        if buyers:
            print(f"  First 3 buyers: {[b.get('name') for b in buyers[:3]]}")

        print(f"Tools count: {len(tools) if tools else 0}")
        if tools:
            print(f"  Tool names: {[t.get('name') for t in tools[:3]]}")

        print(f"Seller info loaded: {seller is not None}")
        if seller:
            print(f"  Company Name: {seller.get('name')}")
            print(f"  Tax Code: {seller.get('taxCode')}")
            print(f"  Phone: {seller.get('phone')}")
            print(f"  Representative: {seller.get('representative')}")

        # 2. Inspect UI Elements
        ui_res = page.evaluate("""() => {
            const buyerSelect = document.getElementById('select-buyer');
            const buyerOptions = buyerSelect ? Array.from(buyerSelect.options).map(o => o.text) : [];
            
            // Check seller tab fields
            const sName = document.getElementById('cfg-seller-name')?.value;
            const sTax = document.getElementById('cfg-seller-tax')?.value;
            const sRep = document.getElementById('cfg-seller-rep')?.value;
            const sOffice = document.getElementById('cfg-seller-office')?.value;

            // Check tariff fields if present
            const phiUT = document.getElementById('cfg-phi-ut-base')?.value;

            return {
                buyerOptionsCount: buyerOptions.length,
                firstFewOptions: buyerOptions.slice(0, 5),
                sName,
                sTax,
                sRep,
                sOffice,
                phiUT
            };
        }""")

        print("\n--- [2] DOM / UI FORM BINDINGS ---")
        print(f"Buyer dropdown options count: {ui_res.get('buyerOptionsCount')}")
        print(f"Sample dropdown options: {ui_res.get('firstFewOptions')}")
        print(f"Seller Name input value: '{ui_res.get('sName')}'")
        print(f"Seller Tax input value: '{ui_res.get('sTax')}'")
        print(f"Seller Rep input value: '{ui_res.get('sRep')}'")
        print(f"Seller Office input value: '{ui_res.get('sOffice')}'")
        print(f"Phi UT Base input value: '{ui_res.get('phiUT')}'")

        # 3. Check for any JS runtime errors
        errors = [log for log in console_logs if "[error]" in log.lower() or "[warning]" in log.lower()]
        print(f"\n--- [3] CONSOLE STATUS ---")
        print(f"Total console entries: {len(console_logs)}")
        if errors:
            print("Errors/Warnings found:")
            for err in errors[:5]:
                print("  ", err)
        else:
            print("No critical console errors detected.")

        browser.close()

if __name__ == '__main__':
    root_dir = r"D:\AI AGENT THUY\AI agent Kinh doanh"
    test_folder(os.path.join(root_dir, "website_test"), port=8891)
    test_folder(os.path.join(root_dir, "website"), port=8892)
