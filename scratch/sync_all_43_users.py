import urllib.request
import json
import ssl
import hashlib

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

SUPABASE_URL = 'https://ilnthvhyzgqyfavgyeoa.supabase.co'
SUPABASE_KEY = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImlsbnRodmh5emdxeWZhdmd5ZW9hIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTE0MDkxNDUsImV4cCI6MjEwNjk4NTE0NX0.B8NgRNCa6QF5xDuR0YYm9JFsxdXzG_iNouSxwHAWdi4'

users_raw = """
admin	eureka2026	admin	Quản trị viên
thu	123456	user	Tăng Thị Thu
huyen	phamhuyen	admin	Phạm Huyền
lê mai linh	Linh123456	user	Lê Mai Linh
huyenptk	huyenptk	user	Phạm Thị Khánh Huyền
nguyễn minh hiếu	Hieu123456	user	Nguyễn Minh Hiếu
vũ như ý	Y123456	user	Vũ Như Ý
chipkd1	123456	user	Nguyễn Tùng Chi
linhpkd1	123456	user	Nguyễn Thị Linh
yenpkd1	123456	user	Chu Thị Bảo Yến
mphuongpkd1	123456	user	Trần Thị Minh Phượng
ngocanhpkd1	123456	user	Nguyễn Thị Ngọc Anh
dieuanhpkd1	123456	user	Nguyễn Diệu Anh
huongpkd1	123456	user	Phạm Thị Hương
trần thị ngọc anh	NAnh123456	user	Trần Thị Ngọc Anh
mungpkd1	123456	user	Đào Thị Mừng
thupkd1	123456	user	Tăng Thị Thu
maipkd1	123456	user	Phạm Hồng Mai
giangpkd1	123456	user	Lại Thị Hương Giang
nguyễn thu tâm	Tam123456	user	Nguyễn Thu Tâm
htqnga	131202	user	Hoàng Thị Quỳnh Nga
khanhhuyenn	20020227	user	Đinh Thị Khánh Huyền
nguyễn thế dũng	Dung123456	user	Nguyễn Thế Dũng
hang	tranhang	user	Trần Hằng
ha	thuha	admin	Trần Thu Hà
uyen	baouyen	admin	Nguyễn Thị Tú Uyên
linhttt	mylinh	user	Trần Thị Mỹ Linh
oanhvt	hoangoanh	user	Vũ Thị Oanh
anhntq	quynhanh	user	Nguyễn Thị Quỳnh Anh
hiendt	thuyhien	user	Đặng Thúy Hiền
thanhdt	dothanh	user	Đỗ Thị Thanh
huyenpk	khanhhuyen	user	Phạm Khánh Huyền
nganpdt	thanhngan	user	Phùng Diệu Thanh Ngân
hongptt	thanhhong	user	Phan Thị Thanh Hồng
tranght	thutrang	user	Hoàng Thu Trang
ngocthuy	123456	user	Ngọc Thúy
phuonglt	123456	user	Lê Thị Phương
quỳnh anh pkd03	QA123456	user	Quách Quỳnh Anh
phương thảo	PT123456	user	Phương Thảo
hải yến	HY123456	user	Hải Yến PKD03
tam	thanhtam	user	Nguyễn Thị Thanh Tâm
hanglt	lehang	user	Lê Thị Hằng
thaontp	phuongthao	user	Nguyễn Thị Phương Thảo
"""

users_list = []
for line in users_raw.strip().split('\n'):
    parts = line.strip().split('\t')
    if len(parts) >= 4:
        users_list.append({
            'username': parts[0].strip(),
            'password': parts[1].strip(),
            'role': parts[2].strip().lower(),
            'displayName': parts[3].strip()
        })

print(f'Total users to process: {len(users_list)}')

# 1. Login admin
login_data = json.dumps({'email': 'admin@eureka.local', 'password': 'eureka2026'}).encode('utf-8')
login_req = urllib.request.Request(
    SUPABASE_URL + '/auth/v1/token?grant_type=password',
    data=login_data,
    headers={'apikey': SUPABASE_KEY, 'Content-Type': 'application/json'}
)
with urllib.request.urlopen(login_req, timeout=10, context=ctx) as resp:
    admin_token = json.loads(resp.read().decode('utf-8'))['access_token']

def hash_pw(pw):
    raw = 'eureka_salt_v1:' + pw
    return '$sha256$' + hashlib.sha256(raw.encode('utf-8')).hexdigest()

auth_success = 0
public_success = 0

for u in users_list:
    username = u['username']
    password = u['password']
    role = u['role']
    displayName = u['displayName']
    email = f"{username.lower()}@eureka.local"

    # Step A: Check if can login to Supabase Auth
    can_login = False
    try:
        check_login = json.dumps({'email': email, 'password': password}).encode('utf-8')
        c_req = urllib.request.Request(
            SUPABASE_URL + '/auth/v1/token?grant_type=password',
            data=check_login,
            headers={'apikey': SUPABASE_KEY, 'Content-Type': 'application/json'}
        )
        with urllib.request.urlopen(c_req, timeout=5, context=ctx) as c_resp:
            can_login = True
    except:
        can_login = False

    # If cannot login, create via admin_create_user
    if not can_login:
        create_payload = json.dumps({
            'email': email,
            'password': password,
            'user_metadata': {'username': username, 'role': role, 'displayName': displayName}
        }).encode('utf-8')
        cr_req = urllib.request.Request(
            SUPABASE_URL + '/rest/v1/rpc/admin_create_user',
            data=create_payload,
            headers={'apikey': SUPABASE_KEY, 'Authorization': 'Bearer ' + admin_token, 'Content-Type': 'application/json'}
        )
        try:
            with urllib.request.urlopen(cr_req, timeout=10, context=ctx) as resp:
                print(f' [+] Created in auth: {username}')
                auth_success += 1
        except Exception as e:
            # If 409 conflict, maybe password was different, update password via SQL or skip
            print(f' [!] Auth create warning for {username}: {e}')
    else:
        auth_success += 1

    # Step B: Upsert into public.users table
    pw_hash = hash_pw(password)
    user_row = {
        'username': username.lower(),
        'display_name': displayName,
        'password_hash': pw_hash,
        'role': role,
        'updated_at': '2026-10-09T08:15:00Z'
    }
    
    upsert_req = urllib.request.Request(
        SUPABASE_URL + '/rest/v1/users',
        data=json.dumps(user_row).encode('utf-8'),
        headers={
            'apikey': SUPABASE_KEY,
            'Authorization': 'Bearer ' + admin_token,
            'Content-Type': 'application/json',
            'Prefer': 'resolution=merge-duplicates'
        }
    )
    try:
        with urllib.request.urlopen(upsert_req, timeout=10, context=ctx) as u_resp:
            public_success += 1
    except Exception as e:
        print(f' [!] public.users upsert error for {username}: {e}')

print(f'\n--- SUMMARY ---')
print(f'Auth verified/created: {auth_success}/{len(users_list)}')
print(f'public.users upserted: {public_success}/{len(users_list)}')
