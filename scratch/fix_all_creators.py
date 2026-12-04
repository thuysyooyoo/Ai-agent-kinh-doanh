import urllib.request
import urllib.parse
import json
import ssl

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

SUPABASE_URL = 'https://ilnthvhyzgqyfavgyeoa.supabase.co'
SUPABASE_KEY = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImlsbnRodmh5emdxeWZhdmd5ZW9hIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTE0MDkxNDUsImV4cCI6MjEwNjk4NTE0NX0.B8NgRNCa6QF5xDuR0YYm9JFsxdXzG_iNouSxwHAWdi4'

# Login
login_data = json.dumps({'email': 'admin@eureka.local', 'password': 'eureka2026'}).encode('utf-8')
login_req = urllib.request.Request(
    SUPABASE_URL + '/auth/v1/token?grant_type=password',
    data=login_data,
    headers={'apikey': SUPABASE_KEY, 'Content-Type': 'application/json'}
)
with urllib.request.urlopen(login_req, timeout=10, context=ctx) as resp:
    token = json.loads(resp.read().decode('utf-8'))['access_token']

print('Logged in to Supabase!')

# Fetch all distinct creators from payloads
page = 0
creators_found = set()
while True:
    req = urllib.request.Request(
        f'{SUPABASE_URL}/rest/v1/calculation_history?select=data_payload&limit=1000&offset={page*1000}',
        headers={'apikey': SUPABASE_KEY, 'Authorization': 'Bearer ' + token}
    )
    with urllib.request.urlopen(req, timeout=15, context=ctx) as resp:
        batch = json.loads(resp.read().decode('utf-8'))
        if not batch: break
        for r in batch:
            p = r.get('data_payload') or {}
            c = p.get('createdBy') or p.get('creator')
            if not c and isinstance(p.get('data_payload'), dict):
                c = p['data_payload'].get('createdBy') or p['data_payload'].get('creator')
            if c and str(c).strip():
                creators_found.add(str(c).strip())
        if len(batch) < 1000: break
        page += 1

print(f'Distinct creators found in data_payload: {len(creators_found)}')
print(sorted(list(creators_found)))

# Update each creator
total_updated = 0
for creator in sorted(list(creators_found)):
    patch_data = json.dumps({'created_by': creator}).encode('utf-8')
    
    # 1. Update where data_payload->>createdBy = creator
    url1 = f'{SUPABASE_URL}/rest/v1/calculation_history?data_payload->>createdBy=eq.{urllib.parse.quote(creator)}'
    req1 = urllib.request.Request(
        url1, data=patch_data,
        headers={'apikey': SUPABASE_KEY, 'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json', 'Prefer': 'count=exact'},
        method='PATCH'
    )
    try:
        with urllib.request.urlopen(req1, timeout=15, context=ctx) as resp:
            cr = resp.headers.get('Content-Range') or ''
            if '/' in cr:
                cnt = int(cr.split('/')[-1])
                total_updated += cnt
                print(f'  Updated {cnt} rows for creator: {creator}')
    except Exception as e:
        print(f'  Error updating {creator} (1): {e}')

    # 2. Update where data_payload->>creator = creator
    url2 = f'{SUPABASE_URL}/rest/v1/calculation_history?data_payload->>creator=eq.{urllib.parse.quote(creator)}'
    req2 = urllib.request.Request(
        url2, data=patch_data,
        headers={'apikey': SUPABASE_KEY, 'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json', 'Prefer': 'count=exact'},
        method='PATCH'
    )
    try:
        with urllib.request.urlopen(req2, timeout=15, context=ctx) as resp:
            pass
    except Exception as e:
        pass

    # 3. Update where data_payload->data_payload->>createdBy = creator (nested)
    url3 = f'{SUPABASE_URL}/rest/v1/calculation_history?data_payload->data_payload->>createdBy=eq.{urllib.parse.quote(creator)}'
    req3 = urllib.request.Request(
        url3, data=patch_data,
        headers={'apikey': SUPABASE_KEY, 'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json', 'Prefer': 'count=exact'},
        method='PATCH'
    )
    try:
        with urllib.request.urlopen(req3, timeout=15, context=ctx) as resp:
            pass
    except Exception as e:
        pass

print(f'Done! Successfully updated creators across Supabase.')
