import json, glob, os

brains = glob.glob(r"C:\Users\thuyn\.gemini\antigravity\brain\*\.system_generated\logs\transcript.jsonl")
brains = sorted(brains, key=os.path.getmtime, reverse=True)

for b in brains[:10]:
    name = os.path.basename(os.path.dirname(os.path.dirname(os.path.dirname(b))))
    print("="*20, name, "="*20)
    with open(b, 'r', encoding='utf-8') as f:
        for line in f:
            try:
                d = json.loads(line)
                if d.get('type') == 'USER_INPUT':
                    content = d.get('content')
                    print("USER:", content[:200].replace('\n', ' '))
            except:
                pass
