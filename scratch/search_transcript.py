import os
import json

log_dir = r'C:\Users\thuyn\.gemini\antigravity\brain\9b6f43d9-8425-474a-90de-a402e96db292\.system_generated\logs'
transcript_path = os.path.join(log_dir, 'transcript.jsonl')

if os.path.exists(transcript_path):
    print("Found transcript.jsonl")
    with open(transcript_path, 'r', encoding='utf-8') as f:
        # Read the lines to see past modifications or values
        # Let's search for "QCVN 16:2023/BXD" or print the first user inputs or system states
        lines = f.readlines()
        print(f"Total lines: {len(lines)}")
        
        # Look for the first step where we inspect the file or look at df.head()
        for idx, line in enumerate(lines):
            try:
                data = json.loads(line)
                # Print steps containing "QCVN 16:2023/BXD" or "check_44_rows.txt" but let's look for early outputs
                content_str = str(data.get('content', ''))
                tool_calls_str = str(data.get('tool_calls', ''))
                if "QCVN 16:2023/BXD" in content_str or "QCVN 16:2023/BXD" in tool_calls_str:
                    print(f"Line {idx} matches!")
            except Exception as e:
                pass
else:
    print("transcript.jsonl not found!")
