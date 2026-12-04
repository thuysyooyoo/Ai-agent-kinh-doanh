import urllib.request
import urllib.parse
import json
import ssl
import hashlib
from sync_all_43_users import users_list, hash_pw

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
    admin_token = json.loads(resp.read().decode('utf-8'))['access_token']

# Fix upsert for public.users
for u in users_list:
    username = u['username'].lower()
    pw_hash = hash_pw(u['password'])
    row = {
        'username': username,
        'display_name': u['displayName'],
        'password_hash': pw_hash,
        'role': u['role'],
        'updated_at': '2026-10-09T08:20:00Z'
    }
    req = urllib.request.Request(
        f'{SUPABASE_URL}/rest/v1/users?on_conflict=username',
        data=json.dumps(row).encode('utf-8'),
        headers={
            'apikey': SUPABASE_KEY,
            'Authorization': 'Bearer ' + admin_token,
            'Content-Type': 'application/json',
            'Prefer': 'resolution=merge-duplicates'
        }
    )
    try:
        with urllib.request.urlopen(req, timeout=5, context=ctx) as r:
            pass
    except Exception as e:
        print(f'Upsert error for {username}:', e)

# Check total in public.users
req = urllib.request.Request(
    f'{SUPABASE_URL}/rest/v1/users?select=id,username,role,display_name',
    headers={'apikey': SUPABASE_KEY, 'Authorization': 'Bearer ' + admin_token}
)
with urllib.request.urlopen(req, timeout=10, context=ctx) as r:
    all_users = json.loads(r.read().decode('utf-8'))
    print(f'Total users in public.users: {len(all_users)}')

# Test login for all 43 users
failed_login = []
success_login = 0
for u in users_list:
    uname = u['username'].lower()
    email = uname + '@eureka.local'
    l_data = json.dumps({'email': email, 'password': u['password']}).encode('utf-8')
    l_req = urllib.request.Request(
        f'{SUPABASE_URL}/auth/v1/token?grant_type=password',
        data=l_data,
        headers={'apikey': SUPABASE_KEY, 'Content-Type': 'application/json'}
    )
    try:
        with urllib.request.urlopen(l_req, timeout=5, context=ctx) as resp:
            success_login += 1
    except Exception as e:
        failed_login.append((u['username'], e))

print(f'\n=== KẾT QUẢ KIỂM TRA ĐĂNG NHẬP ===')
print(f'Đăng nhập thành công: {success_login}/{len(users_list)}')
if failed_login:
    print(f'Thất bại ({len(failed_login)}):')
    for name, err in failed_login:
        print(f' - {name}: {err}')
else:
    print('TẤT CẢ 43 TÀI KHOẢN ĐỀU ĐÃ ĐĂNG NHẬP THÀNH CÔNG 100% VÀO SUPABASE!')
