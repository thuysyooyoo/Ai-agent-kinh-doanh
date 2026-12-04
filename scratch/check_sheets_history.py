import urllib.request
import json
import ssl

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

urls = [
    ('URL1 (app.src.js)', 'https://script.google.com/macros/s/AKfycby276KuLW2Pbnx0w3skIcifFzqSCcUS0UPGINMwCZXAAnmgYCWh5ZT-v28D1laEjByG/exec'),
    ('URL2 (test_sheet)', 'https://script.google.com/macros/s/AKfycbyE5imHQsGf6eVW_edef4PN87JgF2Z1WizxNUgCX1ut9v2IQ46IZQ4ljamp9MpF0pe_/exec')
]

for name, u in urls:
    full_url = u + '?action=get_data&token=EUREKA_SECURE_TOKEN_2026_X9%23mK!&username=admin'
    print(f'Checking {name}...')
    try:
        req = urllib.request.Request(full_url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=15, context=ctx) as response:
            body = response.read().decode('utf-8')
            print(f'  Response status: {response.status}, len: {len(body)}')
            try:
                data = json.loads(body)
                print(f'  success: {data.get("success")}')
                hist = data.get("data", {}).get("history", [])
                print(f'  history count: {len(hist)}')
                if hist:
                    print(f'  sample: {hist[0]}')
            except Exception as e:
                print(f'  Not json: {body[:150]}')
    except Exception as e:
        print(f'  Error: {e}')
