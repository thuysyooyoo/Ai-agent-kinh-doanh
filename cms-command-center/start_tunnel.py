"""1-click launcher: ensures local Command Center is up, starts Cloudflare Quick Tunnel, prints & sends Magic Link."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import quote

import requests

BASE_DIR = Path(__file__).resolve().parent
PYTHON_EXE = Path(sys.executable)
CLOUDFLARED_EXE = Path(r"C:\Users\thuyn\.gemini\antigravity\bin\cloudflared.exe")
SERVER_PY = BASE_DIR / "server.py"
TOKEN_FILE = BASE_DIR / "data" / "bridge_token.json"
NETLIFY_URL = "https://erkcheck.netlify.app"
LOCAL_BASE = "http://127.0.0.1:8787"

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))


def ensure_local_server() -> None:
    try:
        r = requests.get(f"{LOCAL_BASE}/api/bridge-info", timeout=2)
        if r.status_code == 200:
            return
    except Exception:
        pass
    print("[1/3] Dang khoi dong Eureka Command Center (127.0.0.1:8787)...")
    subprocess.Popen(
        [str(PYTHON_EXE), str(SERVER_PY)],
        cwd=str(BASE_DIR),
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    for _ in range(20):
        time.sleep(0.5)
        try:
            if requests.get(f"{LOCAL_BASE}/api/bridge-info", timeout=2).status_code == 200:
                return
        except Exception:
            pass
    raise RuntimeError("Khong khoi dong duoc server.py tren 127.0.0.1:8787")


def get_bridge_token() -> str:
    try:
        r = requests.get(f"{LOCAL_BASE}/api/bridge-info", timeout=3)
        if r.status_code == 200:
            return r.json()["token"]
    except Exception:
        pass
    if TOKEN_FILE.exists():
        return json.loads(TOKEN_FILE.read_text(encoding="utf-8"))["token"]
    raise RuntimeError("Khong doc duoc Bridge Token.")


def main() -> None:
    if not CLOUDFLARED_EXE.exists():
        raise FileNotFoundError(f"Thieu {CLOUDFLARED_EXE}")

    ensure_local_server()
    token = get_bridge_token()

    print("[2/3] Dang mo duong ham Cloudflare Tunnel toi 127.0.0.1:8787...")
    proc = subprocess.Popen(
        [str(CLOUDFLARED_EXE), "tunnel", "--url", LOCAL_BASE, "--no-autoupdate"],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
    )

    tunnel_url = ""
    pat = re.compile(r"https://[a-z0-9-]+\.trycloudflare\.com", re.I)
    assert proc.stdout is not None
    try:
        for line in proc.stdout:
            m = pat.search(line)
            if m and not tunnel_url:
                tunnel_url = m.group(0).rstrip("/")
                magic_link = f"{NETLIFY_URL}/#bridge={quote(tunnel_url, safe='')}&token={quote(token, safe='')}"
                print("\n" + "=" * 72)
                print("  KET NOI REMOTE SAN SANG!")
                print(f"  Tunnel URL : {tunnel_url}")
                print(f"  Magic Link : {magic_link}")
                print("=" * 72)
                print("  (Giu cua so nay mo khi ban dang dung tu xa tren erkcheck.netlify.app)\n")
                try:
                    from services import cms_service as cms_svc

                    cms_svc.send_telegram_report(
                        f"🔗 [Eureka Command Center Remote]\n\n"
                        f"Link ket noi 1-click vao erkcheck.netlify.app:\n{magic_link}\n\n"
                        f"Tunnel: {tunnel_url}"
                    )
                    print("[3/3] Da gui Magic Link sang Telegram Bot cua ban!")
                except Exception as exc:
                    print(f"[CANH BAO] Khong gui duoc Telegram: {exc}")
    except KeyboardInterrupt:
        print("\nDang dong Cloudflare Tunnel...")
        proc.terminate()


if __name__ == "__main__":
    main()
