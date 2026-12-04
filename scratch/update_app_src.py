import re

file_path = "website_test/app.src.js"
with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

# 1. Remove sb-* purge loop
old_purge = """    // Dọn dẹp sạch sẽ toàn bộ token Supabase sb-* khỏi LocalStorage (chuyển sang SessionStorage)
    try {
      for (let i = localStorage.length - 1; i >= 0; i--) {
        const k = localStorage.key(i);
        if (k && k.startsWith('sb-')) {
          const val = localStorage.getItem(k);
          if (val && !sessionStorage.getItem(k)) {
            sessionStorage.setItem(k, val);
          }
          localStorage.removeItem(k);
        }
      }
    } catch (_) {}"""

new_purge = """    // Cho phép lưu token Supabase trong LocalStorage để đồng bộ nhiều trình duyệt và duy trì đăng nhập mobile/mini-app"""

if old_purge in content:
    content = content.replace(old_purge, new_purge)
    print("Replaced sb-* purge loop!")
else:
    # Try normalizing newlines
    old_purge_crlf = old_purge.replace('\n', '\r\n')
    new_purge_crlf = new_purge.replace('\n', '\r\n')
    if old_purge_crlf in content:
        content = content.replace(old_purge_crlf, new_purge_crlf)
        print("Replaced sb-* purge loop (CRLF)!")
    else:
        print("WARNING: old_purge not found!")

# 2. Replace sessionStorage.getItem('eureka_logged_in_user')
# We replace it with: (localStorage.getItem('eureka_logged_in_user') || sessionStorage.getItem('eureka_logged_in_user'))
# But make sure we don't double replace
target_read = "sessionStorage.getItem('eureka_logged_in_user')"
replacement_read = "(localStorage.getItem('eureka_logged_in_user') || sessionStorage.getItem('eureka_logged_in_user'))"

# We should only replace where it's reading, not setting or already replaced
# Count matches
read_matches = content.count(target_read)
print(f"Found {read_matches} occurrences of {target_read}")

content = content.replace(target_read, replacement_read)
print(f"Replaced reads with dual-storage check!")

# 3. In loginForm submit: save to both localStorage and sessionStorage
# Look for sessionStorage.setItem('eureka_logged_in_user', JSON.stringify(user));
old_set_user = "sessionStorage.setItem('eureka_logged_in_user', JSON.stringify(user));"
new_set_user = """localStorage.setItem('eureka_logged_in_user', JSON.stringify(user));
        sessionStorage.setItem('eureka_logged_in_user', JSON.stringify(user));"""

if old_set_user in content:
    content = content.replace(old_set_user, new_set_user)
    print("Updated login user set to dual-storage!")
else:
    old_set_user_crlf = old_set_user.replace('\n', '\r\n')
    new_set_user_crlf = new_set_user.replace('\n', '\r\n')
    if old_set_user_crlf in content:
        content = content.replace(old_set_user_crlf, new_set_user_crlf)
        print("Updated login user set to dual-storage (CRLF)!")
    else:
        print("WARNING: old_set_user not found!")

# 4. In logoutBtn:
old_logout = "sessionStorage.clear();"
new_logout = """localStorage.removeItem('eureka_logged_in_user');
          localStorage.removeItem('eureka_vault_session_token');
          sessionStorage.clear();"""

if old_logout in content:
    content = content.replace(old_logout, new_logout)
    print("Updated logout clear!")
else:
    old_logout_crlf = old_logout.replace('\n', '\r\n')
    new_logout_crlf = new_logout.replace('\n', '\r\n')
    if old_logout_crlf in content:
        content = content.replace(old_logout_crlf, new_logout_crlf)
        print("Updated logout clear (CRLF)!")
    else:
        print("WARNING: old_logout not found!")

# 5. Add app-refresh-btn event handler
refresh_handler = """
    // ── Xử lý nút Làm mới / Tải lại dữ liệu (Dành cho Mobile & Mini App không có phím Ctrl+F5) ──
    const appRefreshBtn = document.getElementById('app-refresh-btn');
    if (appRefreshBtn) {
      appRefreshBtn.addEventListener('click', async () => {
        showToast('Đang làm mới ứng dụng và xóa cache...', 'info');
        try {
          if ('caches' in window) {
            const cacheKeys = await caches.keys();
            await Promise.all(cacheKeys.map(k => caches.delete(k)));
          }
          if ('serviceWorker' in navigator) {
            const regs = await navigator.serviceWorker.getRegistrations();
            for (let r of regs) await r.unregister();
          }
        } catch (_) {}
        setTimeout(() => {
          window.location.reload(true);
        }, 500);
      });
    }
"""
# Insert before initPWA()
if "initPWA();" in content:
    content = content.replace("initPWA();", refresh_handler + "\n    initPWA();")
    print("Added app-refresh-btn handler!")
else:
    print("WARNING: initPWA() not found!")

with open(file_path, "w", encoding="utf-8") as f:
    f.write(content)

print("Done updating website_test/app.src.js")
