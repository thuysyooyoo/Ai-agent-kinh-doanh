import os, glob

brains = glob.glob(r"C:\Users\thuyn\.gemini\antigravity\brain\*\.system_generated\logs\transcript.jsonl")
for b in brains:
    try:
        with open(b, 'r', encoding='utf-8', errors='ignore') as f:
            t = f.read()
            if 'get_secure_sheet_token' in t:
                print("Found in brain:", os.path.basename(os.path.dirname(os.path.dirname(os.path.dirname(b)))))
    except:
        pass
