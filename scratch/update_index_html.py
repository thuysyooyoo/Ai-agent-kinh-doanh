with open('website_test/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

# Add button
old_error_div = """        <div id="login-error-msg" style="color:var(--danger); font-size:0.8rem; font-weight:600; text-align:center; margin-top:12px; display:none;">
          Tên đăng nhập hoặc mật khẩu không chính xác!
        </div>"""

new_error_div = """        <div id="login-error-msg" style="color:var(--danger); font-size:0.8rem; font-weight:600; text-align:center; margin-top:12px; display:none;">
          Tên đăng nhập hoặc mật khẩu không chính xác!
        </div>
        <div style="text-align:center; margin-top:16px;">
          <button type="button" id="btn-force-refresh" style="background:none; border:none; color:var(--text-muted, #888); font-size:0.8rem; cursor:pointer; text-decoration:underline; padding:6px 12px;">
            🔄 Tải lại dữ liệu mới nhất (Xóa cache điện thoại)
          </button>
        </div>"""

if old_error_div in text:
    text = text.replace(old_error_div, new_error_div)
    print("Added btn-force-refresh to index.html!")
else:
    old_error_div_crlf = old_error_div.replace('\n', '\r\n')
    new_error_div_crlf = new_error_div.replace('\n', '\r\n')
    if old_error_div_crlf in text:
        text = text.replace(old_error_div_crlf, new_error_div_crlf)
        print("Added btn-force-refresh to index.html (CRLF)!")
    else:
        print("WARNING: old_error_div not found!")

# Bump versions
text = text.replace('style.css?v=2.2.4', 'style.css?v=2.2.5')
text = text.replace('vault.data.js?v=2.2.4', 'vault.data.js?v=2.2.5')
text = text.replace('vault-gate.js?v=2.2.4', 'vault-gate.js?v=2.2.5')

with open('website_test/index.html', 'w', encoding='utf-8') as f:
    f.write(text)

print("Updated website_test/index.html!")
