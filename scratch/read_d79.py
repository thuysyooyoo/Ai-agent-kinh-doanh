import json

path = r"C:\Users\thuyn\.gemini\antigravity\brain\d79aac52-3ab8-4842-8b3c-0911602fd532\.system_generated\logs\transcript.jsonl"
with open(path, 'r', encoding='utf-8') as f:
    for line in f:
        d = json.loads(line)
        typ = d.get('type')
        if typ == 'USER_INPUT':
            print("USER INPUT:", d.get('content'))
        elif typ == 'PLANNER_RESPONSE':
            thinking = d.get('thinking', '')
            content = d.get('content', '')
            for kw in ['trình duyệt', 'ctrl', 'f5', '1 trình duyệt', 'thiết bị', 'session']:
                if kw in content.lower():
                    print(f"ASSISTANT mentioned '{kw}':", content[:300].replace('\n', ' '))
                    break
