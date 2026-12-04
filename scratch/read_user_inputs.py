import json

log_path = r"C:\Users\thuyn\.gemini\antigravity\brain\9b6f43d9-8425-474a-90de-a402e96db292\.system_generated\logs\transcript.jsonl"

try:
    with open(log_path, 'r', encoding='utf-8') as f:
        for line in f:
            data = json.loads(line)
            if data.get('type') == 'USER_INPUT':
                print(f"--- USER INPUT ({data.get('step_index')}) ---")
                print(data.get('content'))
except Exception as e:
    print("Error:", e)
