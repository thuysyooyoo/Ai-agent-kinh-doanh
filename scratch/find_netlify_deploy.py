import glob, json

brains = glob.glob(r"C:\Users\thuyn\.gemini\antigravity\brain\*\.system_generated\logs\transcript.jsonl")
for b in brains:
    try:
        with open(b, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                if 'uoctinhgia.netlify.app' in line:
                    d = json.loads(line)
                    c = str(d.get('content'))
                    print("Found in", b)
                    for l in c.splitlines():
                        if 'netlify' in l.lower() or 'deploy' in l.lower():
                            print("  ", l[:150])
                    break
    except:
        pass
