import urllib.request, json

SUPABASE_URL = "https://ilnthvhyzgqyfavgyeoa.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImlsbnRodmh5emdxeWZhdmd5ZW9hIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTE0MDkxNDUsImV4cCI6MjEwNjk4NTE0NX0.B8NgRNCa6QF5xDuR0YYm9JFsxdXzG_iNouSxwHAWdi4"

# Let's test Supabase Auth signInWithPassword
# Let's see what users exist in Supabase auth by signing in with admin or testing
url = f"{SUPABASE_URL}/auth/v1/token?grant_type=password"
headers = {
    "apikey": SUPABASE_KEY,
    "Content-Type": "application/json"
}

# In app.src.js, what is the admin password or users?
# Let's check scratch/verify_all_43_logins.py!
