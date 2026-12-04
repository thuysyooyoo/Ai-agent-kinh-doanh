import urllib.request
import json

url = 'https://ilnthvhyzgqyfavgyeoa.supabase.co/rest/v1/ip_logs?select=*&order=created_at.desc&limit=25'
key = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImlsbnRodmh5emdxeWZhdmd5ZW9hIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTE0MDkxNDUsImV4cCI6MjEwNjk4NTE0NX0.B8NgRNCa6QF5xDuR0YYm9JFsxdXzG_iNouSxwHAWdi4'

req = urllib.request.Request(url, headers={
    'apikey': key,
    'Authorization': f'Bearer {key}'
})

try:
    with urllib.request.urlopen(req) as response:
        data = json.loads(response.read().decode())
        print(f"Total fetched: {len(data)}")
        for row in data:
            print(f"{row.get('created_at')} | {row.get('timestamp')} | {row.get('username')} | {row.get('ip')} | {row.get('status')} | {row.get('details')}")
except Exception as e:
    print('Error:', e)
