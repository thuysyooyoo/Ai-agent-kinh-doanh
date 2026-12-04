"""
Interactive browser login helper for CMS ERK Transport.
Opens a visible browser window so the user can sign in and complete reCAPTCHA manually,
then saves the authenticated cookies to session.json for the MCP server.
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

from cms_client import BASE_URL, CMSClient, DEFAULT_SESSION_FILE


def launch_browser_for_login(playwright_instance):
    """Prefer installed Edge or Chrome so no extra Playwright browser download is required."""
    for channel in ("msedge", "chrome", None):
        try:
            kwargs = {"headless": False}
            if channel:
                kwargs["channel"] = channel
            return playwright_instance.chromium.launch(**kwargs)
        except Exception:
            continue
    raise RuntimeError("Không tìm thấy trình duyệt Edge/Chrome/Chromium để mở màn hình đăng nhập.")


def main(timeout_seconds: int = 300) -> int:
    login_url = f"{BASE_URL}/account/logon"
    print("Đang mở trình duyệt tới:", login_url)
    print("Vui lòng tự nhập tài khoản, mật khẩu và xác nhận reCAPTCHA trên cửa sổ trình duyệt.")

    with sync_playwright() as p:
        browser = launch_browser_for_login(p)
        context = browser.new_context()
        page = context.new_page()
        page.goto(login_url, wait_until="domcontentloaded")

        deadline = time.time() + timeout_seconds
        authenticated = False
        while time.time() < deadline:
            current_url = (page.url or "").lower()
            cookies = context.cookies(BASE_URL)
            has_auth_cookie = any(
                c.get("name") in (".AspNet.ApplicationCookie", "ASP.NET_SessionId")
                and c.get("value")
                for c in cookies
            )
            if (
                current_url.startswith(BASE_URL)
                and "account/logon" not in current_url
                and has_auth_cookie
            ):
                authenticated = True
                break
            time.sleep(1.0)

        if not authenticated:
            print("Hết thời gian chờ đăng nhập. Không lưu cookie.")
            browser.close()
            return 1

        cookies = context.cookies(BASE_URL)
        client = CMSClient(session_file=DEFAULT_SESSION_FILE)
        client.save_cookies(cookies)
        check = client.check_session()
        browser.close()

        if check.get("authenticated"):
            print(f"Đăng nhập thành công! Đã lưu {len(cookies)} cookie vào: {DEFAULT_SESSION_FILE}")
            return 0

        print("Đã lưu cookie nhưng kiểm tra phiên chưa đạt:", check)
        return 1


if __name__ == "__main__":
    sys.exit(main())
