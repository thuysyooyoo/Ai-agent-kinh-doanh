import urllib.request
import json
import ssl
import time

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

SUPABASE_URL = 'https://ilnthvhyzgqyfavgyeoa.supabase.co'
SUPABASE_KEY = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImlsbnRodmh5emdxeWZhdmd5ZW9hIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTE0MDkxNDUsImV4cCI6MjEwNjk4NTE0NX0.B8NgRNCa6QF5xDuR0YYm9JFsxdXzG_iNouSxwHAWdi4'
GOOGLE_SHEET_URL = 'https://script.google.com/macros/s/AKfycby276KuLW2Pbnx0w3skIcifFzqSCcUS0UPGINMwCZXAAnmgYCWh5ZT-v28D1laEjByG/exec'
TOKEN = 'EUREKA_SECURE_TOKEN_2026_X9#mK!'

# 1. Login
login_data = json.dumps({'email': 'admin@eureka.local', 'password': 'eureka2026'}).encode('utf-8')
login_req = urllib.request.Request(
    SUPABASE_URL + '/auth/v1/token?grant_type=password',
    data=login_data,
    headers={'apikey': SUPABASE_KEY, 'Content-Type': 'application/json'}
)
with urllib.request.urlopen(login_req, timeout=10, context=ctx) as resp:
    token = json.loads(resp.read().decode('utf-8'))['access_token']

# 2. Get sheet history
sheet_url = f'{GOOGLE_SHEET_URL}?action=get_data&token=EUREKA_SECURE_TOKEN_2026_X9%23mK!&username=admin'
req = urllib.request.Request(sheet_url, headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req, timeout=30, context=ctx) as resp:
    sheet_data = json.loads(resp.read().decode('utf-8'))['data']['history']

# 3. Get all IDs in Supabase
supabase_ids = set()
page = 0
while True:
    req = urllib.request.Request(
        f'{SUPABASE_URL}/rest/v1/calculation_history?select=id,data_payload&limit=1000&offset={page*1000}',
        headers={'apikey': SUPABASE_KEY, 'Authorization': 'Bearer ' + token}
    )
    with urllib.request.urlopen(req, timeout=15, context=ctx) as resp:
        batch = json.loads(resp.read().decode('utf-8'))
        if not batch: break
        for r in batch:
            p = r.get('data_payload') or {}
            if p.get('id'):
                supabase_ids.add(str(p['id']))
        if len(batch) < 1000: break
        page += 1

missing = [it for it in sheet_data if str(it.get('id', '')) not in supabase_ids]
print(f'Migrating {len(missing)} missing items...')

insert_rows = []
for item in missing:
    items_list = item.get('items', [])
    if not items_list and item.get('itemsJson'):
        try: items_list = json.loads(item['itemsJson'])
        except: items_list = []
    
    clean_p = {
        'id': item.get('id') or int(time.time()*1000),
        'timestamp': item.get('timestamp') or time.strftime('%Y-%m-%dT%H:%M:%SZ'),
        'type': item.get('type') or 'LCL',
        'buyerName': item.get('buyerName') or '',
        'totalAmount': item.get('totalAmount') or item.get('totalValue') or 0,
        'totalValue': item.get('totalValue') or 0,
        'costPrice': item.get('costPrice') or 0,
        'expectedProfit': item.get('expectedProfit') or 0,
        'profitMargin': item.get('profitMargin') or 0,
        'exchangeRate': str(item.get('exchangeRate') or '25.900'),
        'exchangeRateRMB': str(item.get('exchangeRateRMB') or '3.600'),
        'shared': item.get('shared') or {},
        'items': items_list,
        'createdBy': item.get('createdBy') or 'admin'
    }
    
    ts = clean_p['timestamp']
    if not ts.endswith('Z') and '+' not in ts: ts += 'Z'
    
    insert_rows.append({
        'type': clean_p['type'],
        'customer_name': clean_p['buyerName'],
        'timestamp': ts,
        'data_payload': clean_p,
        'created_by': clean_p['createdBy']
    })
    first_item = items_list[0].get('name', '') if items_list else ''
    print(f" - ID: {clean_p['id']} | Creator: {clean_p['createdBy']} | Item: {first_item[:40]}")

if insert_rows:
    ins_req = urllib.request.Request(
        f'{SUPABASE_URL}/rest/v1/calculation_history',
        data=json.dumps(insert_rows).encode('utf-8'),
        headers={'apikey': SUPABASE_KEY, 'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json', 'Prefer': 'return=minimal'}
    )
    with urllib.request.urlopen(ins_req, timeout=10, context=ctx) as r:
        pass
    print('Successfully inserted all missing records into Supabase!')
else:
    print('Supabase is 100% complete and up to date!')
