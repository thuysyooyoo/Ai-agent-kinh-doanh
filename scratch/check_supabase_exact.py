import urllib.request
import json
import ssl

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

SUPABASE_URL = 'https://ilnthvhyzgqyfavgyeoa.supabase.co'
SUPABASE_KEY = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImlsbnRodmh5emdxeWZhdmd5ZW9hIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTE0MDkxNDUsImV4cCI6MjEwNjk4NTE0NX0.B8NgRNCa6QF5xDuR0YYm9JFsxdXzG_iNouSxwHAWdi4'

login_data = json.dumps({'email': 'admin@eureka.local', 'password': 'eureka2026'}).encode('utf-8')
login_req = urllib.request.Request(
    SUPABASE_URL + '/auth/v1/token?grant_type=password',
    data=login_data,
    headers={'apikey': SUPABASE_KEY, 'Content-Type': 'application/json'}
)

with urllib.request.urlopen(login_req, timeout=10, context=ctx) as resp:
    token = json.loads(resp.read().decode('utf-8'))['access_token']

# Get exact count and 1 full record schema
req = urllib.request.Request(
    SUPABASE_URL + '/rest/v1/calculation_history?select=*&limit=1',
    headers={'apikey': SUPABASE_KEY, 'Authorization': f'Bearer {token}', 'Prefer': 'count=exact'}
)

with urllib.request.urlopen(req, timeout=10, context=ctx) as resp:
    content_range = resp.headers.get('Content-Range')
    records = json.loads(resp.read().decode('utf-8'))
    print(f'Content-Range (Total in Supabase): {content_range}')
    if records:
        print('Sample record keys:', list(records[0].keys()))
        print('Sample record:', json.dumps(records[0], indent=2))
