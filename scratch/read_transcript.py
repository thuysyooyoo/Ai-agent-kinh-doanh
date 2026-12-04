import json

log_path = r"C:\Users\thuyn\.gemini\antigravity\brain\9b6f43d9-8425-474a-90de-a402e96db292\.system_generated\logs\transcript.jsonl"

try:
    with open(log_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    print(f"Total lines in transcript: {len(lines)}")
    for i in range(min(15, len(lines))):
        data = json.loads(lines[i])
        print(f"Line {i}: source={data.get('source')}, type={data.get('type')}, status={data.get('status')}")
except Exception as e:
    print("Error:", e)
