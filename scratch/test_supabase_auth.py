import urllib.request, json

SUPABASE_URL = "https://ilnthvhyzgqyfavgyeoa.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImlsbnRodmh5enF5ZmF2Z3llb2EiLCJyb2xlIjoiYW5vbiIsImlhdCI6MTczOTExMDk1OCwiZXhwIjoyMDU0Njg4NTU4fQ.B8NgRNCa6QF5xDuR0YYm9JFsxdXzG_iNouSxwHAWdi4"

# Let's check users in public.users
url = f"{SUPABASE_URL}/rest/v1/users?select=username,role"
headers = {
    "apikey": SUPABASE_KEY,
    "Authorization": f"Bearer {SUPABASE_KEY}"
}

req = urllib.request.Request(url, headers=headers)
try:
    with urllib.request.urlopen(req) as resp:
        users = json.loads(resp.read().decode())
        print(f"Total users: {len(users)}")
        print("First 3 users:", users[:3])
except Exception as e:
    print("Error:", e)
