import urllib.request
import json
import re

url = 'https://uoctinhgia.netlify.app/'

# 1. Test index.html and headers
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req) as resp:
    headers = dict(resp.headers)
    body = resp.read().decode('utf-8')

print('=== 1. SECURITY HEADERS ===')
sec_headers = [
    'Strict-Transport-Security',
    'X-Frame-Options',
    'X-Content-Type-Options',
    'Content-Security-Policy',
    'Referrer-Policy',
    'Permissions-Policy'
]
for h in sec_headers:
    val = headers.get(h) or headers.get(h.lower()) or 'MISSING'
    print(f'{h}: {val[:80]}...')

print('\n=== 2. INDEX.HTML AUDIT ===')
print(f'HTML Length: {len(body)} chars')
lines = [l for l in body.splitlines() if l.strip()]
print(f'Total non-empty lines: {len(lines)}')
has_passwords = 'eureka2026' in body or '123456' in body
has_tariffs = 'phiVC' in body or 'cuocVC' in body or 'Quảng Châu' in body
has_vault = 'vault.data.js' in body and 'vault-gate.js' in body
print(f'Contains leaked passwords? {has_passwords}')
print(f'Contains leaked tariff formulas? {has_tariffs}')
print(f'Contains Vault Gatekeeper & Data? {has_vault}')

# 3. Test sensitive files probing
print('\n=== 3. SENSITIVE PATHS PROBING ===')
paths = [
    '/app.src.js',
    '/index.source.html',
    '/supabase-client.js',
    '/security.js',
    '/build_vault.js',
    '/.env',
    '/.git/config',
    '/package.json',
    '/muchangmau.xlsx'
]

for p in paths:
    test_url = url.rstrip('/') + p
    try:
        req_p = urllib.request.Request(test_url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req_p) as r_p:
            print(f'{p:25} -> HTTP {r_p.status} (LEAKED!)')
    except urllib.error.HTTPError as e:
        print(f'{p:25} -> HTTP {e.code} (AN TOÀN / BLOCKED)')
    except Exception as ex:
        print(f'{p:25} -> {ex}')

# 4. Check vault assets
print('\n=== 4. VAULT ASSETS INTEGRITY ===')
for asset in ['/vault.data.js?v=2.2.0', '/vault-gate.js?v=2.2.0', '/style.css', '/sw.js']:
    asset_url = url.rstrip('/') + asset
    try:
        req_a = urllib.request.Request(asset_url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req_a) as r_a:
            content = r_a.read()
            print(f'{asset:25} -> HTTP {r_a.status} (Size: {len(content):,} bytes)')
            if 'vault.data.js' in asset:
                text = content.decode('utf-8')
                if 'ciphertext' in text and 'salt' in text and 'iv' in text:
                    print('   [XÁC NHẬN] Dữ liệu két sắt chứa cấu trúc chuẩn AES-GCM (salt, iv, ciphertext)!')
    except Exception as ex:
        print(f'{asset:25} -> ERROR: {ex}')

