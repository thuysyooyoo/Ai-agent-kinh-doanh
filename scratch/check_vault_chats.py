import json

for bid in ['39d3a8d6-0973-48e0-aaf4-0f5bd96cc443', '5b5f6404-a871-4c10-a0de-83d9ec114177', '80d9850a-9e9d-4cda-9be9-a3f8c2ce67e1']:
    p = f"C:\\Users\\thuyn\\.gemini\\antigravity\\brain\\{bid}\\.system_generated\\logs\\transcript.jsonl"
    with open(p, 'r', encoding='utf-8') as f:
        for line in f:
            d = json.loads(line)
            if d.get('type') == 'USER_INPUT':
                print(f"[{bid}] USER:", d.get('content')[:200])
