import os

search_terms = [
    'trình duyệt',
    'session',
    'single',
    'duy nhất',
    'chặn',
    'ctrl f5',
    'f5',
    'token',
    'kick',
    'logout',
    'active'
]

results = []
for root, dirs, files in os.walk('.'):
    if '.git' in dirs:
        dirs.remove('.git')
    for f in files:
        if f.endswith(('.js', '.html', '.md', '.sql', '.py', '.txt')):
            path = os.path.join(root, f)
            try:
                with open(path, 'r', encoding='utf-8', errors='ignore') as fp:
                    for lno, line in enumerate(fp, 1):
                        low = line.lower()
                        for st in ['trình duyệt khác', '1 trình duyệt', 'một trình duyệt', 'chặn', 'ctrl f5', 'ctrl+f5', 'single session', 'active_session', 'session_id', 'chỉ được']:
                            if st in low:
                                results.append((path, lno, line.strip()))
            except:
                pass

for r in results:
    print(f"{r[0]}:{r[1]} -> {r[2]}")
