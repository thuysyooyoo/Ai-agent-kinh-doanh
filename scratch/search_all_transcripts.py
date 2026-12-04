import os, glob, json

brains = glob.glob(r"C:\Users\thuyn\.gemini\antigravity\brain\*\.system_generated\logs\transcript.jsonl")
for b in brains:
    try:
        with open(b, 'r', encoding='utf-8', errors='ignore') as f:
            for lno, line in enumerate(f):
                for kw in ['1 trình duyệt', 'một trình duyệt', 'ctrl f5', 'ctrl+f5', 'mini app', 'đăng nhập 1']:
                    if kw in line.lower():
                        d = json.loads(line)
                        src = d.get('source')
                        t = d.get('type')
                        content = str(d.get('content'))[:200].replace('\n', ' ')
                        print(f"[{kw}] in {os.path.basename(os.path.dirname(os.path.dirname(os.path.dirname(b))))} (line {lno}, {src}, {t}): {content}")
    except Exception as e:
        pass
