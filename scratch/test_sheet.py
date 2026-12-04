import urllib.request, json

url = 'https://script.google.com/macros/s/AKfycbyE5imHQsGf6eVW_edef4PN87JgF2Z1WizxNUgCX1ut9v2IQ46IZQ4ljamp9MpF0pe_/exec'
sample = {'id': '123456789', 'timestamp': '2026-10-08', 'type': 'LCL', 'totalValue': 100, 'items': [], 'shared': {}}

tests = [
    ('data', {'action': 'save_calculation', 'data': sample}),
    ('calculation', {'action': 'save_calculation', 'calculation': sample}),
    ('entry', {'action': 'save_calculation', 'entry': sample}),
    ('history', {'action': 'save_calculation', 'history': sample}),
    ('all_combined', {'action': 'save_calculation', 'data': sample, 'calculation': sample, 'entry': sample, 'history': sample, 'payload': sample, 'id': '123456789'}),
    ('item', {'action': 'save_calculation', 'item': sample}),
    ('record', {'action': 'save_calculation', 'record': sample}),
    ('flat', {'action': 'save_calculation', **sample})
]

for name, t in tests:
    try:
        data = json.dumps(t).encode('utf-8')
        req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'})
        res = urllib.request.urlopen(req)
        out = res.read().decode('utf-8')
        print(f'{name}: {out}')
    except Exception as e:
        print(f'{name} error: {e}')
