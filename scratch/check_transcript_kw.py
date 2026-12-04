import re

with open("CONVERSATION_TRANSCRIPT.md", "r", encoding="utf-8", errors="ignore") as f:
    text = f.read()

keywords = ['trình duyệt', 'đăng nhập', 'session', 'ctrl f5', 'ctrl+f5', 'mini app', 'uoctinhgia', 'vault']
for kw in keywords:
    matches = [m.start() for m in re.finditer(re.escape(kw), text, re.IGNORECASE)]
    print(f"Keyword '{kw}': {len(matches)} matches")

print("\n--- Snippets around 'trình duyệt' or 'ctrl f5' or 'mini app' ---")
for kw in ['mini app', 'ctrl f5', 'trình duyệt']:
    for m in re.finditer(re.escape(kw), text, re.IGNORECASE):
        start = max(0, m.start() - 150)
        end = min(len(text), m.end() + 150)
        print(f"[{kw}]:", text[start:end].replace('\n', ' '))
