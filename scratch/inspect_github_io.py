import urllib.request
import re

url = 'https://thuysyooyoo.github.io/web-uoctinhgia/'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
try:
    with urllib.request.urlopen(req) as resp:
        html = resp.read().decode('utf-8', errors='ignore')
        print('HTTP Status:', resp.status)
        scripts = re.findall(r'<script[^>]*src=["\']([^"\']+)["\']', html)
        print('Scripts:', scripts)

    # Fetch app.js from github.io
    app_url = 'https://thuysyooyoo.github.io/web-uoctinhgia/app.js'
    req_app = urllib.request.Request(app_url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req_app) as resp_app:
        app_js = resp_app.read().decode('utf-8', errors='ignore')
        print('app.js length:', len(app_js))
        # Look for sheet url in app.js
        matches = re.findall(r'AKfycby[a-zA-Z0-9_-]+', app_js)
        print('Sheet script IDs found in app.js:', list(set(matches)))
        # Check if sha256 or security module is referenced
        print('Has security:', 'EurekaSecurity' in app_js or 'sha256' in app_js)
        print('Has DEFAULT_ACCOUNTS:', 'DEFAULT_ACCOUNTS' in app_js)

except Exception as e:
    print('Error:', e)
