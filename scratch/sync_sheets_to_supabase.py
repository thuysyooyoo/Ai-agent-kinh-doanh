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

# 1. Login to Supabase
print('1. Logging in to Supabase...')
login_data = json.dumps({'email': 'admin@eureka.local', 'password': 'eureka2026'}).encode('utf-8')
login_req = urllib.request.Request(
    SUPABASE_URL + '/auth/v1/token?grant_type=password',
    data=login_data,
    headers={'apikey': SUPABASE_KEY, 'Content-Type': 'application/json'}
)
with urllib.request.urlopen(login_req, timeout=10, context=ctx) as resp:
    token = json.loads(resp.read().decode('utf-8'))['access_token']
print('   Supabase login successful!')

# 2. Fetch all history from Google Sheets
print('2. Fetching history from Google Sheets...')
sheet_url = f'{GOOGLE_SHEET_URL}?action=get_data&token={urllib.parse.quote(TOKEN)}&username=admin'
req = urllib.request.Request(sheet_url, headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req, timeout=30, context=ctx) as resp:
    sheet_json = json.loads(resp.read().decode('utf-8'))

sheet_history = sheet_json.get('data', {}).get('history', [])
print(f'   Retrieved {len(sheet_history)} records from Google Sheets.')

# 3. Fetch all existing IDs / timestamps from Supabase
print('3. Fetching existing records from Supabase...')
supabase_records = []
page = 0
page_size = 1000

while True:
    offset = page * page_size
    sb_req = urllib.request.Request(
        f'{SUPABASE_URL}/rest/v1/calculation_history?select=id,timestamp,data_payload&limit={page_size}&offset={offset}',
        headers={'apikey': SUPABASE_KEY, 'Authorization': f'Bearer {token}'}
    )
    with urllib.request.urlopen(sb_req, timeout=15, context=ctx) as resp:
        batch = json.loads(resp.read().decode('utf-8'))
        if not batch:
            break
        supabase_records.extend(batch)
        if len(batch) < page_size:
            break
        page += 1

print(f'   Retrieved {len(supabase_records)} records from Supabase.')

# Extract existing IDs from Supabase
existing_ids = set()
existing_timestamps = set()

for r in supabase_records:
    payload = r.get('data_payload') or {}
    if isinstance(payload, dict):
        if 'id' in payload:
            existing_ids.add(str(payload['id']))
        inner = payload.get('data_payload')
        if isinstance(inner, dict) and 'id' in inner:
            existing_ids.add(str(inner['id']))
    if r.get('timestamp'):
        existing_timestamps.add(str(r['timestamp'])[:19])

print(f'   Existing unique IDs in Supabase: {len(existing_ids)}')

# 4. Check which records from Google Sheet are missing
missing_in_supabase = []
for item in sheet_history:
    item_id = str(item.get('id', ''))
    item_ts = str(item.get('timestamp', ''))[:19]
    if item_id and item_id in existing_ids:
        continue
    if item_ts and item_ts in existing_timestamps:
        continue
    missing_in_supabase.append(item)

print(f'4. Missing records from Google Sheets to migrate: {len(missing_in_supabase)}')

# 5. Migrate missing records in batches
if missing_in_supabase:
    print('5. Migrating missing records to Supabase...')
    insert_batch = []
    migrated_count = 0
    for item in missing_in_supabase:
        # Reconstruct clean data_payload
        items_list = item.get('items', [])
        if not items_list and item.get('itemsJson'):
            try:
                items_list = json.loads(item['itemsJson'])
            except:
                items_list = []
        
        full_payload = {
            'id': item.get('id') or int(time.time() * 1000),
            'timestamp': item.get('timestamp') or time.strftime('%Y-%m-%dT%H:%M:%S.000Z'),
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

        # Normalize timestamp format for Supabase timestamptz
        ts_val = full_payload['timestamp']
        if not ts_val.endswith('Z') and '+' not in ts_val:
            ts_val += 'Z'

        row = {
            'type': full_payload['type'],
            'customer_name': full_payload['buyerName'],
            'timestamp': ts_val,
            'data_payload': full_payload,
            'created_by': full_payload['createdBy']
        }
        insert_batch.append(row)

        if len(insert_batch) >= 100:
            post_data = json.dumps(insert_batch).encode('utf-8')
            ins_req = urllib.request.Request(
                f'{SUPABASE_URL}/rest/v1/calculation_history',
                data=post_data,
                headers={
                    'apikey': SUPABASE_KEY,
                    'Authorization': f'Bearer {token}',
                    'Content-Type': 'application/json',
                    'Prefer': 'return=minimal'
                }
            )
            with urllib.request.urlopen(ins_req, timeout=15, context=ctx) as ins_resp:
                pass
            migrated_count += len(insert_batch)
            print(f'   Migrated {migrated_count}/{len(missing_in_supabase)} records...')
            insert_batch = []

    if insert_batch:
        post_data = json.dumps(insert_batch).encode('utf-8')
        ins_req = urllib.request.Request(
            f'{SUPABASE_URL}/rest/v1/calculation_history',
            data=post_data,
            headers={
                'apikey': SUPABASE_KEY,
                'Authorization': f'Bearer {token}',
                'Content-Type': 'application/json',
                'Prefer': 'return=minimal'
            }
        )
        with urllib.request.urlopen(ins_req, timeout=15, context=ctx) as ins_resp:
            pass
        migrated_count += len(insert_batch)
        print(f'   Migrated {migrated_count}/{len(missing_in_supabase)} records.')
else:
    print('   All Google Sheets records are ALREADY safely in Supabase! No migration needed.')

# 6. Final verification of total records in Supabase
verif_req = urllib.request.Request(
    f'{SUPABASE_URL}/rest/v1/calculation_history?select=id&limit=1',
    headers={'apikey': SUPABASE_KEY, 'Authorization': f'Bearer {token}', 'Prefer': 'count=exact'}
)
with urllib.request.urlopen(verif_req, timeout=10, context=ctx) as resp:
    print(f'Final total records in Supabase: {resp.headers.get("Content-Range")}')
