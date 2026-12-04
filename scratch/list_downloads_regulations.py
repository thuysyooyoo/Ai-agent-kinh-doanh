import os

downloads_dir = r"C:\Users\thuyn\Downloads"
files = os.listdir(downloads_dir)

target_names = [
    "thong_tu", "nghi_dinh", "quyet_dinh", "tcvn", "qcvn", "luat", "2026", "2025", "2024", "33_2026", "41-2026", "49_2026", "28_2026"
]

found = []
for f in files:
    f_lower = f.lower()
    for target in target_names:
        if target in f_lower:
            found.append(f)
            break

print("--- FILES FOUND IN DOWNLOADS ---")
for f in sorted(list(set(found))):
    print(f)
