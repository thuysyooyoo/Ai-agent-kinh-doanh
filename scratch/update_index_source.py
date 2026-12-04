with open('website_test/index.source.html', 'r', encoding='utf-8') as f:
    text = f.read()

target = '<button id="logout-btn"'
rep = '<button id="app-refresh-btn" class="btn btn-secondary" title="Tải lại / Xóa cache (Dành cho Mobile)" style="padding:4px 8px; font-size:0.75rem; border-color:rgba(255,255,255,0.4); color:#fff; background:transparent;">🔄</button>\n          <button id="logout-btn"'

if target in text:
    text = text.replace(target, rep)
    with open('website_test/index.source.html', 'w', encoding='utf-8') as f:
        f.write(text)
    print('Updated index.source.html!')
else:
    print('Target not found')
