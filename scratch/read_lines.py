import os
import json

log_dir = r'C:\Users\thuyn\.gemini\antigravity\brain\9b6f43d9-8425-474a-90de-a402e96db292\.system_generated\logs'
transcript_path = os.path.join(log_dir, 'transcript.jsonl')

with open(transcript_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Let's inspect line 128 (0-indexed: 128)
print("=== LINE 128 ===")
data = json.loads(lines[128])
print(json.dumps(data, indent=2, ensure_ascii=False)[:3000])

print("\n=== LINE 138 ===")
data = json.loads(lines[138])
print(json.dumps(data, indent=2, ensure_ascii=False)[:3000])
