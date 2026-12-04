import urllib.request, json

auth_url = 'https://ilnthvhyzgqyfavgyeoa.supabase.co/auth/v1/token?grant_type=password'
key = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImlsbnRodmh5emdxeWZhdmd5ZW9hIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTE0MDkxNDUsImV4cCI6MjEwNjk4NTE0NX0.B8NgRNCa6QF5xDuR0YYm9JFsxdXzG_iNouSxwHAWdi4'

# Log in as a normal sales rep: chipkd1 (password: 123456)
login_data = json.dumps({'email': 'chipkd1@eureka.local', 'password': '123456'}).encode()
req = urllib.request.Request(auth_url, data=login_data, headers={'apikey': key, 'Content-Type': 'application/json'})
token = json.loads(urllib.request.urlopen(req).read().decode())['access_token']
print('Login as chipkd1 successful!')

# 1. Can chipkd1 select from users table?
req_users = urllib.request.Request('https://ilnthvhyzgqyfavgyeoa.supabase.co/rest/v1/users?select=username,role,password', headers={'apikey': key, 'Authorization': f'Bearer {token}'})
users_data = json.loads(urllib.request.urlopen(req_users).read().decode())
print(f'1. chipkd1 can read ALL {len(users_data)} users! Sample: {users_data[0]}')

# 2. Can chipkd1 select all calculation_history?
req_hist = urllib.request.Request('https://ilnthvhyzgqyfavgyeoa.supabase.co/rest/v1/calculation_history?select=id,created_by,expected_profit&limit=10', headers={'apikey': key, 'Authorization': f'Bearer {token}'})
hist_data = json.loads(urllib.request.urlopen(req_hist).read().decode())
print(f'2. chipkd1 can read calculation_history of others! Total 10 fetched:')
for h in hist_data[:5]:
    print('   -', h['created_by'], 'Profit:', h['expected_profit'])

# 3. Can chipkd1 select from ip_logs?
req_ip = urllib.request.Request('https://ilnthvhyzgqyfavgyeoa.supabase.co/rest/v1/ip_logs?select=*&limit=5', headers={'apikey': key, 'Authorization': f'Bearer {token}'})
ip_data = json.loads(urllib.request.urlopen(req_ip).read().decode())
print(f'3. chipkd1 can read ip_logs of company: {len(ip_data)} rows!')
