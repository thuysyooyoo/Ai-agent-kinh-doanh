with open("website_test/app.src.js", "r", encoding="utf-8") as f:
    for i, line in enumerate(f, 1):
        if 'eureka_logged_in_user' in line:
            print(f"L{i}: {line.strip()}")
