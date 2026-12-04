import urllib.request, json
url = 'https://script.google.com/macros/s/AKfycby276KuLW2Pbnx0w3skIcifFzqSCcUS0UPGINMwCZXAAnmgYCWh5ZT-v28D1laEjByG/exec?action=get_data'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req) as resp:
    data = json.loads(resp.read().decode())
    accounts = data.get('data', {}).get('accounts', [])
    for a in accounts:
        print(f"username='{a.get('username')}', password='{a.get('password')}', role='{a.get('role')}', name='{a.get('displayName')}'")
