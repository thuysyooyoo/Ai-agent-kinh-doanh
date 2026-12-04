import urllib.request, json, ssl

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

SUPABASE_URL = 'https://ilnthvhyzgqyfavgyeoa.supabase.co'
SUPABASE_KEY = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImlsbnRodmh5emdxeWZhdmd5ZW9hIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTE0MDkxNDUsImV4cCI6MjEwNjk4NTE0NX0.B8NgRNCa6QF5xDuR0YYm9JFsxdXzG_iNouSxwHAWdi4'

# 1. Login via REST API
login_url = f"{SUPABASE_URL}/auth/v1/token?grant_type=password"
login_payload = json.dumps({'email': 'admin@eureka.local', 'password': 'eureka2026'}).encode('utf-8')
login_req = urllib.request.Request(
    login_url,
    data=login_payload,
    headers={'apikey': SUPABASE_KEY, 'Content-Type': 'application/json'}
)

with urllib.request.urlopen(login_req, timeout=10, context=ctx) as resp:
    auth_data = json.loads(resp.read().decode('utf-8'))
    access_token = auth_data['access_token']
    user = auth_data.get('user', {})
    print("REST Login Successful! User:", user.get('email'))

# 2. Call RPC get_secure_sheet_token via REST API
rpc_url = f"{SUPABASE_URL}/rest/v1/rpc/get_secure_sheet_token"
rpc_req = urllib.request.Request(
    rpc_url,
    data=b'{}',
    headers={
        'apikey': SUPABASE_KEY,
        'Authorization': f'Bearer {access_token}',
        'Content-Type': 'application/json'
    }
)

with urllib.request.urlopen(rpc_req, timeout=10, context=ctx) as resp:
    token_data = json.loads(resp.read().decode('utf-8'))
    print("REST RPC Successful! Token:", token_data)
