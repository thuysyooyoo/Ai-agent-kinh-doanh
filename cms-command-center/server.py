"""Eureka Command Center — Local ASGI Server (Starlette + Uvicorn on 127.0.0.1:8787)."""

from __future__ import annotations

import asyncio
import hmac
import json
import os
import secrets
import sys
import threading
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List

import uvicorn
from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.middleware.cors import CORSMiddleware
from starlette.requests import Request
from starlette.responses import FileResponse, HTMLResponse, JSONResponse, StreamingResponse
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from services import antigravity_service as agy_svc
from services import cms_service as cms_svc
from services import job_store
from services import kinhdoanh_actions as kd_act
from services import marketing_actions as mkt_act
from services import python_actions as py_act
from services import quantri_actions as qt_act

VN_TZ = timezone(timedelta(hours=7))
STATIC_DIR = BASE_DIR / "static"
DOWNLOADS_DIR = Path.home() / "Downloads"
ALLOWED_DOWNLOAD_EXTS = {".csv", ".xlsx", ".xls", ".md", ".txt", ".json"}
SIDECAR_DIR = Path(r"C:\Users\thuyn\.gemini\config\sidecars")
BRIDGE_TOKEN_FILE = BASE_DIR / "data" / "bridge_token.json"
APP_CONFIG_FILE = BASE_DIR / "data" / "app_config.json"
LOCAL_ORIGINS = {"http://127.0.0.1:8787", "http://localhost:8787"}


def _load_app_config() -> Dict[str, Any]:
    if APP_CONFIG_FILE.exists():
        try:
            d = json.loads(APP_CONFIG_FILE.read_text(encoding="utf-8"))
            if isinstance(d, dict):
                return d
        except Exception:
            pass
    return {"quotation_url": ""}


def _save_app_config(patch: Dict[str, Any]) -> Dict[str, Any]:
    cur = _load_app_config()
    cur.update(patch)
    APP_CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
    APP_CONFIG_FILE.write_text(json.dumps(cur, ensure_ascii=False, indent=2), encoding="utf-8")
    return cur


def _ensure_bridge_token() -> str:
    BRIDGE_TOKEN_FILE.parent.mkdir(parents=True, exist_ok=True)
    if BRIDGE_TOKEN_FILE.exists():
        try:
            d = json.loads(BRIDGE_TOKEN_FILE.read_text(encoding="utf-8"))
            tok = str(d.get("token") or "").strip()
            if len(tok) >= 24:
                return tok
        except Exception:
            pass
    tok = secrets.token_urlsafe(32)
    BRIDGE_TOKEN_FILE.write_text(
        json.dumps({"token": tok, "created_at": datetime.now(VN_TZ).isoformat()}, indent=2),
        encoding="utf-8",
    )
    return tok


BRIDGE_TOKEN = _ensure_bridge_token()


def _is_direct_local_request(request: Request) -> bool:
    """True only when accessed directly on localhost without Cloudflare/proxy headers or external Origin."""
    client_host = (request.client.host if request.client else "") or ""
    if client_host not in ("127.0.0.1", "::1"):
        return False
    hdrs = request.headers
    if hdrs.get("cf-connecting-ip") or hdrs.get("cf-ray") or hdrs.get("x-forwarded-for"):
        return False
    origin = (hdrs.get("origin") or "").strip().rstrip("/")
    if origin and origin not in LOCAL_ORIGINS:
        return False
    return True


class BridgeAuthMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request = Request(scope, receive=receive)
        path = request.url.path
        if request.method == "OPTIONS" or not path.startswith("/api/"):
            await self.app(scope, receive, send)
            return

        if _is_direct_local_request(request):
            await self.app(scope, receive, send)
            return

        # Remote / Tunnel / External-origin request MUST present a valid Bridge Token
        hdr_tok = (request.headers.get("x-bridge-token") or "").strip()
        auth_hdr = (request.headers.get("authorization") or "").strip()
        if not hdr_tok and auth_hdr.lower().startswith("bearer "):
            hdr_tok = auth_hdr[7:].strip()

        q_tok = (request.query_params.get("token") or "").strip()
        allow_query = (
            path == "/api/events"
            or path.startswith("/api/reports/file/")
            or path == "/api/downloads/file"
        )
        candidate = hdr_tok or (q_tok if allow_query else "")
        if not candidate or not hmac.compare_digest(candidate, BRIDGE_TOKEN):
            resp = JSONResponse(
                {"ok": False, "error": "Unauthorized: Thiếu hoặc sai Bridge Token."},
                status_code=401,
            )
            await resp(scope, receive, send)
            return

        await self.app(scope, receive, send)


async def _read_json(request: Request) -> Dict[str, Any]:
    try:
        body = await request.json()
        return body if isinstance(body, dict) else {}
    except Exception:
        return {}


async def index_page(request: Request):
    index_file = STATIC_DIR / "index.html"
    if not index_file.exists():
        return HTMLResponse("<h1>Eureka Command Center UI missing</h1>", status_code=500)
    return FileResponse(str(index_file), media_type="text/html; charset=utf-8")


async def api_health(request: Request):
    def _gather():
        sess_info = cms_svc.check_all_sessions()
        sidecars = agy_svc.list_sidecar_automations()
        win_tasks = agy_svc.list_windows_tasks()
        jobs = job_store.list_jobs(limit=50)
        agy_svc.sync_running_agentapi_jobs(jobs, job_store.update_job)
        jobs = job_store.list_jobs(limit=50)

        running_count = sum(1 for s in sidecars if s["ui_state"] == "running") + sum(
            1 for j in jobs if j.get("status") == "RUNNING"
        )
        error_count = sum(1 for s in sidecars if s["ui_state"] in ("warning", "error")) + sum(
            1 for w in win_tasks if w.get("ui_state") == "error"
        )
        return {
            "ok": True,
            "server_time_vn": datetime.now(VN_TZ).strftime("%d/%m/%Y %H:%M:%S"),
            "agentapi_available": agy_svc.AGENTAPI_BAT.exists(),
            "cms_sessions": sess_info,
            "active_write_job": job_store.get_active_write_job(),
            "stats": {
                "sidecars_total": len(sidecars),
                "windows_tasks_total": len(win_tasks),
                "running_jobs": running_count,
                "alerts_count": error_count,
            },
        }

    data = await asyncio.to_thread(_gather)
    return JSONResponse(data)


async def api_integrations_status(request: Request):
    force = str(request.query_params.get("force") or "").strip().lower() in ("1", "true", "yes")

    def _check():
        outlook = kd_act.check_outlook_status()
        notebooklm = kd_act.check_notebooklm_status(force=force)
        return {
            "ok": True,
            "outlook": outlook,
            "notebooklm": notebooklm,
            "checked_at": datetime.now(VN_TZ).strftime("%d/%m/%Y %H:%M:%S"),
        }

    data = await asyncio.to_thread(_check)
    return JSONResponse(data)


async def api_get_config(request: Request):
    cfg = await asyncio.to_thread(_load_app_config)
    return JSONResponse({"ok": True, **cfg})


async def api_save_config(request: Request):
    body = await _read_json(request)
    q_url = str(body.get("quotation_url") or "").strip()
    if q_url and not (q_url.startswith("https://") or q_url.startswith("http://")):
        return JSONResponse({"ok": False, "error": "URL trang báo giá phải bắt đầu bằng https:// hoặc http://"}, status_code=400)
    cfg = await asyncio.to_thread(_save_app_config, {"quotation_url": q_url})
    return JSONResponse({"ok": True, **cfg})


async def api_nlm_login(request: Request):
    try:
        res = await asyncio.to_thread(kd_act.launch_nlm_login)
        return JSONResponse(res, status_code=200 if res.get("ok") else 400)
    except Exception as exc:
        return JSONResponse({"ok": False, "error": str(exc)}, status_code=500)


async def api_nlm_cookie(request: Request):
    body = await _read_json(request)
    cookie = str(body.get("cookie") or "").strip()
    if not cookie:
        return JSONResponse({"ok": False, "error": "Vui lòng dán chuỗi Cookie NotebookLM."}, status_code=400)
    try:
        res = await asyncio.to_thread(kd_act.save_nlm_cookie, cookie)
        return JSONResponse(res, status_code=200 if res.get("ok") else 400)
    except Exception as exc:
        return JSONResponse({"ok": False, "error": str(exc)}, status_code=500)


async def api_outlook_email_body(request: Request):
    body = await _read_json(request)
    entry_id = str(body.get("entry_id") or "").strip()
    if not entry_id:
        return JSONResponse({"ok": False, "error": "Thiếu entry_id."}, status_code=400)
    try:
        res = await asyncio.to_thread(kd_act.get_outlook_email_body, entry_id)
        return JSONResponse(res)
    except Exception as exc:
        return JSONResponse({"ok": False, "error": str(exc)}, status_code=400)


async def api_outlook_open_email(request: Request):
    body = await _read_json(request)
    entry_id = str(body.get("entry_id") or "").strip()
    if not entry_id:
        return JSONResponse({"ok": False, "error": "Thiếu entry_id."}, status_code=400)
    try:
        res = await asyncio.to_thread(kd_act.open_outlook_email, entry_id)
        return JSONResponse(res)
    except Exception as exc:
        return JSONResponse({"ok": False, "error": str(exc)}, status_code=400)


async def api_set_cookie(request: Request):
    body = await _read_json(request)
    cookie = str(body.get("cookie") or "").strip()
    if not cookie:
        return JSONResponse({"ok": False, "error": "Vui lòng dán chuỗi Cookie CMS."}, status_code=400)
    res = await asyncio.to_thread(cms_svc.sync_session_cookie, cookie)
    return JSONResponse(res, status_code=200 if res.get("ok") else 400)


def _launch_agentapi_job(
    action_id: str,
    title: str,
    mode: str,
    params: Dict[str, Any],
    prompt: str,
    model: str = "flash",
    hold_write_lock: bool = False,
) -> Dict[str, Any]:
    job = job_store.create_job(
        action_id=action_id,
        title=title,
        mode=mode,
        engine="agentapi",
        params=params,
    )
    if hold_write_lock and not job_store.acquire_cms_write_lock(job["job_id"]):
        job_store.update_job(
            job["job_id"],
            status="ERROR",
            error="Đang có một lệnh GHI CMS khác đang chạy. Vui lòng đợi hoàn tất rồi thử lại.",
        )
        return job_store.get_job(job["job_id"]) or job

    tagged_title = f"[CMD {job['job_id']}] {title}"

    def _on_done(info: Dict[str, Any]):
        if hold_write_lock:
            job_store.release_cms_write_lock(job["job_id"])
        cid = info.get("conversation_id") or ""
        rc = info.get("returncode", 0)
        if rc != 0 and not cid:
            job_store.update_job(
                job["job_id"],
                status="ERROR",
                error=info.get("stderr") or info.get("stdout") or f"agentapi exited with {rc}",
            )
        else:
            # Keep RUNNING until conversation_summaries.db shows IDLE, or mark DONE if already IDLE
            job_store.update_job(
                job["job_id"],
                conversation_id=cid,
                summary=f"Đã khởi chạy phiên Antigravity ({cid or tagged_title}).",
            )
            agy_svc.sync_running_agentapi_jobs([job_store.get_job(job["job_id"]) or job], job_store.update_job)

    agy_svc.spawn_agentapi_conversation(
        title=tagged_title,
        prompt=prompt,
        model=model,
        on_complete=_on_done,
    )
    return job


def _launch_python_job(
    action_id: str,
    title: str,
    mode: str,
    params: Dict[str, Any],
    worker_fn,
    hold_write_lock: bool = False,
) -> Dict[str, Any]:
    """Run a direct Python background job with progress tracking and optional CMS write lock."""
    job = job_store.create_job(
        action_id=action_id,
        title=title,
        mode=mode,
        engine="python",
        params=params,
    )
    if hold_write_lock and not job_store.acquire_cms_write_lock(job["job_id"]):
        job_store.update_job(
            job["job_id"],
            status="ERROR",
            error="Đang có một lệnh GHI CMS khác đang chạy. Vui lòng đợi hoàn tất rồi thử lại.",
        )
        return job_store.get_job(job["job_id"]) or job

    job_id = job["job_id"]

    def _on_progress(msg: str) -> None:
        job_store.update_job(job_id, summary=msg)

    def _runner() -> None:
        try:
            res = worker_fn(_on_progress)
            if not isinstance(res, dict):
                res = {"ok": True, "data": res}
            if res.get("ok") is False and action_id in ("sync-onedrive-done", "clean-status9-eta"):
                err = res.get("message") or res.get("error") or "Thao tác thất bại"
                job_store.update_job(job_id, status="ERROR", error=err, result=res)
                return

            files: List[str] = []
            if res.get("csv_file"):
                files.append(str(res["csv_file"]))
            summary = str(res.get("summary") or "Hoàn tất xử lý bằng Python.")
            confirm_meta = res.pop("_confirm_issue", None)
            if isinstance(confirm_meta, dict):
                tok = job_store.issue_confirm_token(
                    confirm_meta["action_id"],
                    confirm_meta["params"],
                    summary=summary,
                )
                res["confirm_token"] = tok
            job_store.update_job(job_id, status="DONE", summary=summary, result=res, files=files)
        except Exception as exc:
            job_store.update_job(job_id, status="ERROR", error=str(exc))
        finally:
            if hold_write_lock:
                job_store.release_cms_write_lock(job_id)

    threading.Thread(target=_runner, daemon=True).start()
    return job


async def api_run_action(request: Request):
    action_id = request.path_params.get("action_id", "")
    body = await _read_json(request)

    # --- 1. READ: Shop phát hàng > N tháng có Debit ---
    if action_id == "shop-shipped-overdue":
        months = int(body.get("months") or 2)
        job = job_store.create_job(
            action_id=action_id,
            title=f"Quét Shop phát hàng > {months} tháng có Debit",
            mode="READ",
            engine="direct",
            params={"months": months},
        )
        try:
            res = await asyncio.to_thread(cms_svc.scan_shop_shipped_overdue, months)
            files = [res["csv_file"]] if res.get("csv_file") else []
            summary = (
                f"Tổng trạng thái 7: {res['total_status7']} đơn | "
                f"Quá {months} tháng: {res['overdue_count']} đơn | "
                f"Có Debit > 0: {res['has_debit_count']} đơn (Còn nợ: {res['unpaid_count']} đơn, "
                f"dư nợ {res['sum_remain']:,.0f} đ)."
            )
            updated = job_store.update_job(job["job_id"], status="DONE", summary=summary, result=res, files=files)
            return JSONResponse({"ok": True, "job": updated, "result": res})
        except Exception as exc:
            updated = job_store.update_job(job["job_id"], status="ERROR", error=str(exc))
            return JSONResponse({"ok": False, "error": str(exc), "job": updated}, status_code=500)

    # --- 2. READ: Customer Awards 2026 (4 hạng mục via Direct Python) ---
    if action_id == "customer-awards":
        aw_mode = str(body.get("mode") or "ranking").strip()
        force_refresh = bool(body.get("force_refresh", False))
        today_str = datetime.now(VN_TZ).strftime("%d/%m/%Y")

        if aw_mode == "top_week":
            from_d = str(body.get("from_date") or "").strip()
            to_d = str(body.get("to_date") or today_str).strip()
            if not from_d:
                return JSONResponse({"ok": False, "error": "Vui lòng nhập Từ ngày (dd/MM/yyyy) cho Top Tuần."}, status_code=400)
            title = f"Customer Awards — Top Tuần ({from_d} -> {to_d})"
            params = {"mode": aw_mode, "from_date": from_d, "to_date": to_d, "force_refresh": force_refresh}
        elif aw_mode == "milestone":
            from_d = str(body.get("from_date") or "").strip()
            to_d = str(body.get("to_date") or today_str).strip()
            min_ord = max(1, int(body.get("min_orders") or 2))
            note = str(body.get("milestone_note") or "").strip()
            if not from_d:
                return JSONResponse({"ok": False, "error": "Vui lòng nhập Từ ngày cho Nhiệm vụ Chặng."}, status_code=400)
            title = f"Customer Awards — Nhiệm vụ Chặng >= {min_ord} đơn ({from_d} -> {to_d})"
            params = {"mode": aw_mode, "from_date": from_d, "to_date": to_d, "min_orders": min_ord, "milestone_note": note, "force_refresh": force_refresh}
        elif aw_mode == "month_completed":
            month_check = str(body.get("month_check") or datetime.now(VN_TZ).strftime("%m/%Y")).strip()
            title = f"Customer Awards — Đơn hoàn thành tháng {month_check} (đặt từ 01/10/2026)"
            params = {"mode": aw_mode, "month_check": month_check, "force_refresh": force_refresh}
        else:
            complete_to = str(body.get("complete_to_date") or today_str).strip()
            title = f"Customer Awards — Bảng Xếp Hạng tổng (đến {complete_to})"
            params = {"mode": "ranking", "complete_to_date": complete_to, "force_refresh": force_refresh}

        job = _launch_python_job(
            action_id=action_id,
            title=title,
            mode="READ",
            params=params,
            worker_fn=lambda prog, m=aw_mode, p=params: py_act.run_customer_awards(m, p, on_progress=prog),
        )
        return JSONResponse({"ok": True, "async": True, "engine": "python", "job": job})

    # --- 3. READ: Hàng nhập kho hôm nay ---
    if action_id == "inbound-today":
        date_str = str(body.get("date") or "").strip()
        job = job_store.create_job(
            action_id=action_id,
            title=f"Hàng nhập kho ({date_str or 'Hôm nay'})",
            mode="READ",
            engine="direct",
            params={"date": date_str},
        )
        try:
            res = await asyncio.to_thread(cms_svc.get_inbound_today, date_str)
            summary = (
                f"Ngày {res['date']}: {res['total_record']} mã kiện / {res['total_package']} kiện | "
                f"{res['total_weight_kg']:,.2f} kg | {res['total_volume_m3']:,.4f} m³."
            )
            updated = job_store.update_job(job["job_id"], status="DONE", summary=summary, result=res)
            return JSONResponse({"ok": True, "job": updated, "result": res})
        except Exception as exc:
            updated = job_store.update_job(job["job_id"], status="ERROR", error=str(exc))
            return JSONResponse({"ok": False, "error": str(exc), "job": updated}, status_code=500)

    # --- 4. DAILY NOTE: Ghi nhật ký công việc / cuộc sống ---
    if action_id == "daily-note":
        title_note = str(body.get("title") or "").strip()
        content = str(body.get("content") or "").strip()
        lesson = str(body.get("lesson") or "").strip()
        use_agy = bool(body.get("use_antigravity", True))
        if not content:
            return JSONResponse({"ok": False, "error": "Vui lòng nhập nội dung ghi chú trong ngày."}, status_code=400)

        if not use_agy:
            job = job_store.create_job(
                action_id=action_id,
                title=f"Lưu nhanh Daily Note: {title_note or 'Hôm nay'}",
                mode="READ",
                engine="direct",
                params={"title": title_note},
            )
            try:
                res = await asyncio.to_thread(cms_svc.save_daily_note_direct, title_note, content, lesson)
                summary = f"Đã lưu trực tiếp vào {res['file_path']} dưới mục Ngày {res['date']}."
                updated = job_store.update_job(job["job_id"], status="DONE", summary=summary, result=res)
                return JSONResponse({"ok": True, "job": updated, "result": res})
            except Exception as exc:
                updated = job_store.update_job(job["job_id"], status="ERROR", error=str(exc))
                return JSONResponse({"ok": False, "error": str(exc), "job": updated}, status_code=500)

        today_str = datetime.now(VN_TZ).strftime("%d/%m/%Y")
        prompt = (
            f"Chị Thúy vừa gửi ghi chú Nhật ký ngày {today_str} từ Eureka Command Center.\n"
            f"- Tiêu đề gợi ý: {title_note or '(Tự đặt tiêu đề ngắn gọn đúng ý)'}\n"
            f"- Nội dung thô: {content}\n"
            f"- Bài học / ghi chú thêm: {lesson or '(Tự đúc kết ngắn gọn góc nhìn quản trị Eureka nếu phù hợp, giữ nguyên sự thật không bịa)'}\n\n"
            f"Hãy đọc cấu trúc hiện có của file D:\\AI AGENT THUY\\AI branding\\scratch\\daily_notes.md, "
            f"biên tập gọn gàng tự nhiên và CHÈN thêm câu chuyện này vào đúng mục `## Ngày {today_str}` "
            f"(tạo mục `## Ngày {today_str}` ngay dưới phần hướng dẫn đầu file nếu chưa có; TUYỆT ĐỐI không xóa dữ liệu các ngày trước). "
            f"Trả về xác nhận đã lưu và tóm tắt nội dung vừa ghi."
        )
        job = _launch_agentapi_job(
            action_id=action_id,
            title=f"Lưu Daily Notes ({today_str}): {title_note or content[:36]}",
            mode="READ",
            params={"title": title_note, "date": today_str},
            prompt=prompt,
            model="flash",
        )
        return JSONResponse({"ok": True, "async": True, "job": job})

    # --- 5. READ: Tra cứu 360° Mã KH (6 chỉ số trọng tâm) ---
    if action_id == "customer-360":
        code = str(body.get("customer_code") or "").strip().upper()
        if not code:
            return JSONResponse({"ok": False, "error": "Vui lòng nhập Mã khách hàng."}, status_code=400)
        job = job_store.create_job(
            action_id=action_id,
            title=f"Tra cứu 360° KH {code}",
            mode="READ",
            engine="direct",
            params={"customer_code": code},
        )
        try:
            res = await asyncio.to_thread(cms_svc.get_customer_360, code)
            vr = res.get("vip_revenue") or {}
            pw = res.get("pause_warning") or {}
            summary = (
                f"KH {code} ({res.get('full_name') or '-'}) | VIP thực: {vr.get('vip_real', 'N/A')} | "
                f"DT tính VIP: {vr.get('total_revenue_now', 0):,.0f} đ | "
                f"Công nợ: {res.get('current_debt_vnd', 0):,.0f} đ ({res.get('overdue_debt_count', 0)} đơn quá hạn) | "
                f"{pw.get('message', '')}"
            )
            updated = job_store.update_job(job["job_id"], status="DONE", summary=summary, result=res)
            return JSONResponse({"ok": True, "job": updated, "result": res})
        except Exception as exc:
            updated = job_store.update_job(job["job_id"], status="ERROR", error=str(exc))
            return JSONResponse({"ok": False, "error": str(exc), "job": updated}, status_code=500)

    # --- 6. READ: Tổng hợp LN Debit & % Tỷ suất LN/DT (Direct Python, KHÔNG lấy Dashboard) ---
    if action_id == "profit-vip-ytd":
        now_vn = datetime.now(VN_TZ)
        year = int(body.get("year") or now_vn.year)
        to_month = int(body.get("to_month") or now_vn.month)
        force_refresh = bool(body.get("force_refresh", False))
        job = _launch_python_job(
            action_id=action_id,
            title=f"Tổng hợp LN Debit & % Tỷ suất LN/DT ({year} đến T{to_month:02d})",
            mode="READ",
            params={"year": year, "to_month": to_month, "force_refresh": force_refresh},
            worker_fn=lambda prog, y=year, tm=to_month, fr=force_refresh: py_act.run_profit_debit_ytd(y, tm, force_refresh=fr, on_progress=prog),
        )
        return JSONResponse({"ok": True, "async": True, "engine": "python", "job": job})

    # --- 7. WRITE (2-STEP): Đồng bộ ổ DONE OneDrive -> TT 16 & 10 ---
    if action_id == "sync-onedrive-done":
        mode = str(body.get("mode") or "dry_run").strip().lower()
        lookback_months = int(body.get("lookback_months") or 2)
        send_tg = bool(body.get("send_telegram", True))

        if mode == "dry_run":
            job = job_store.create_job(
                action_id=action_id,
                title=f"[Dry-Run] Đối chiếu DONE OneDrive ({lookback_months} tháng)",
                mode="DRY_RUN",
                engine="direct",
                params={"lookback_months": lookback_months, "send_telegram": send_tg},
            )
            try:
                res = await asyncio.to_thread(cms_svc.run_sync_onedrive_done, lookback_months, True, False)
                if not res.get("ok"):
                    err = res.get("message") or res.get("error") or "Dry-run thất bại"
                    updated = job_store.update_job(job["job_id"], status="ERROR", error=err, result=res)
                    return JSONResponse({"ok": False, "error": err, "job": updated, "result": res}, status_code=400)

                s = res.get("summary") or {}
                summary = (
                    f"Quét {s.get('onedrive_total_orders', 0)} đơn DONE: "
                    f"Sẽ chuyển Kho→16: {s.get('warehouse_moved_to_16', 0)} | "
                    f"Chuyển ĐH→10: {s.get('order_moved_to_10', 0)} | "
                    f"Loại xe nhiều TK: {s.get('excluded_multi_declaration', 0)} | "
                    f"DEBIT=0đ: {s.get('zero_debit_warnings', 0)}."
                )
                token = job_store.issue_confirm_token(
                    action_id,
                    {"lookback_months": lookback_months, "send_telegram": send_tg},
                    summary=summary,
                )
                updated = job_store.update_job(job["job_id"], status="DONE", summary=summary, result=res)
                return JSONResponse({"ok": True, "mode": "dry_run", "confirm_token": token, "job": updated, "result": res})
            except Exception as exc:
                updated = job_store.update_job(job["job_id"], status="ERROR", error=str(exc))
                return JSONResponse({"ok": False, "error": str(exc), "job": updated}, status_code=500)

        elif mode == "execute":
            token = str(body.get("confirm_token") or "")
            verified = job_store.consume_confirm_token(token, action_id)
            if not verified:
                return JSONResponse(
                    {
                        "ok": False,
                        "error": "Bắt buộc chạy Dry-Run (Xem trước) trước khi xác nhận Ghi lên CMS (confirm_token không hợp lệ hoặc đã hết hạn).",
                    },
                    status_code=400,
                )
            p = verified["params"]

            def _exec_done(prog, params=p):
                prog("Đang đối chiếu & cập nhật trạng thái CMS bằng Python...")
                res = cms_svc.run_sync_onedrive_done(
                    params["lookback_months"],
                    dry_run=False,
                    send_telegram=params.get("send_telegram", True),
                )
                s = res.get("summary") or {}
                res["summary"] = (
                    f"Đã đối chiếu {s.get('onedrive_total_orders', 0)} đơn DONE: "
                    f"Chuyển Kho->16: {s.get('warehouse_moved_to_16', 0)} | "
                    f"Chuyển ĐH->10: {s.get('order_moved_to_10', 0)} | "
                    f"Loại xe nhiều TK: {s.get('excluded_multi_declaration', 0)} | "
                    f"DEBIT=0đ: {s.get('zero_debit_warnings', 0)}."
                )
                return res

            job = _launch_python_job(
                action_id=action_id,
                title=f"[CHẠY THẬT] Đối chiếu DONE OneDrive -> CMS ({p['lookback_months']} tháng)",
                mode="WRITE",
                params=p,
                worker_fn=_exec_done,
                hold_write_lock=True,
            )
            if job.get("status") == "ERROR":
                return JSONResponse({"ok": False, "error": job.get("error"), "job": job}, status_code=409)
            return JSONResponse({"ok": True, "async": True, "engine": "python", "mode": "execute", "job": job})

    # --- 8. WRITE (2-STEP): Dọn TT 9 quá ETA -> TT 16 ---
    if action_id == "clean-status9-eta":
        mode = str(body.get("mode") or "dry_run").strip().lower()
        send_tg = bool(body.get("send_telegram", False))

        if mode == "dry_run":
            job = job_store.create_job(
                action_id=action_id,
                title="[Dry-Run] Dọn Trạng thái 9 quá ETA → 16",
                mode="DRY_RUN",
                engine="direct",
                params={"send_telegram": send_tg},
            )
            try:
                res = await asyncio.to_thread(cms_svc.run_clean_status9_eta, True, False)
                if not res.get("ok"):
                    err = res.get("message") or res.get("error") or "Dry-run thất bại"
                    updated = job_store.update_job(job["job_id"], status="ERROR", error=err, result=res)
                    return JSONResponse({"ok": False, "error": err, "job": updated, "result": res}, status_code=400)
                s = res.get("summary") or {}
                summary = (
                    f"TT9 quá hạn ETA: {s.get('overdue_orders', 0)} đơn | "
                    f"Sẽ chuyển 16: {s.get('moved_to_16', 0)} | "
                    f"Loại xe nhiều TK: {s.get('excluded_multi_declaration', 0)}."
                )
                token = job_store.issue_confirm_token(action_id, {"send_telegram": send_tg}, summary=summary)
                updated = job_store.update_job(job["job_id"], status="DONE", summary=summary, result=res)
                return JSONResponse({"ok": True, "mode": "dry_run", "confirm_token": token, "job": updated, "result": res})
            except Exception as exc:
                updated = job_store.update_job(job["job_id"], status="ERROR", error=str(exc))
                return JSONResponse({"ok": False, "error": str(exc), "job": updated}, status_code=500)

        elif mode == "execute":
            token = str(body.get("confirm_token") or "")
            verified = job_store.consume_confirm_token(token, action_id)
            if not verified:
                return JSONResponse(
                    {
                        "ok": False,
                        "error": "Bắt buộc chạy Dry-Run (Xem trước) trước khi xác nhận Ghi lên CMS.",
                    },
                    status_code=400,
                )
            p = verified["params"]

            def _exec_tt9(prog, params=p):
                prog("Đang tạo phiếu giao & chuyển TT9 quá ETA sang 16 bằng Python...")
                res = cms_svc.run_clean_status9_eta(
                    dry_run=False,
                    send_telegram=params.get("send_telegram", False),
                )
                s = res.get("summary") or {}
                res["summary"] = (
                    f"TT9 quá hạn ETA: {s.get('overdue_orders', 0)} đơn | "
                    f"Đã chuyển 16: {s.get('moved_to_16', 0)} | "
                    f"Loại xe nhiều TK: {s.get('excluded_multi_declaration', 0)}."
                )
                return res

            job = _launch_python_job(
                action_id=action_id,
                title="[CHẠY THẬT] Dọn Trạng thái 9 quá ETA -> 16",
                mode="WRITE",
                params=p,
                worker_fn=_exec_tt9,
                hold_write_lock=True,
            )
            if job.get("status") == "ERROR":
                return JSONResponse({"ok": False, "error": job.get("error"), "job": job}, status_code=409)
            return JSONResponse({"ok": True, "async": True, "engine": "python", "mode": "execute", "job": job})

    # --- 9. WRITE (2-STEP): Nâng hạng gói VIP+1 (Direct Python) ---
    if action_id == "upgrade-vip-plus1":
        mode = str(body.get("mode") or "dry_run").strip().lower()
        csv_name = str(body.get("csv_file") or "").strip()
        target_month = str(body.get("target_month") or "").strip()

        if mode == "dry_run":
            if not csv_name or not target_month:
                return JSONResponse(
                    {"ok": False, "error": "Vui lòng chọn tên file CSV danh sách KH (trong Downloads) và Tháng hiệu lực (vd: 12/2026)."},
                    status_code=400,
                )
            csv_path = (DOWNLOADS_DIR / Path(csv_name).name).resolve()
            if not csv_path.exists():
                return JSONResponse({"ok": False, "error": f"Không tìm thấy file {csv_path}"}, status_code=404)

            def _vip_dry(prog, cp=csv_path, tm=target_month):
                res = py_act.run_vip_upgrade_dry_run(cp, tm, on_progress=prog)
                res["_confirm_issue"] = {
                    "action_id": "upgrade-vip-plus1",
                    "params": {"csv_path": str(cp), "target_month": tm, "plan_rows": res.get("plan_rows") or []},
                }
                return res

            job = _launch_python_job(
                action_id=action_id,
                title=f"[Dry-Run] Nâng VIP+1 ({csv_path.name} · {target_month})",
                mode="DRY_RUN",
                params={"csv_path": str(csv_path), "target_month": target_month},
                worker_fn=_vip_dry,
            )
            return JSONResponse({"ok": True, "async": True, "engine": "python", "mode": "dry_run", "job": job})

        elif mode == "execute":
            token = str(body.get("confirm_token") or "")
            verified = job_store.consume_confirm_token(token, action_id)
            if not verified:
                return JSONResponse(
                    {"ok": False, "error": "Bắt buộc chạy Dry-Run VIP+1 trước khi xác nhận Ghi lên CMS."},
                    status_code=400,
                )
            p = verified["params"]
            job = _launch_python_job(
                action_id=action_id,
                title=f"[CHẠY THẬT] Nâng VIP+1 ({Path(p['csv_path']).name} · {p['target_month']})",
                mode="WRITE",
                params={"csv_path": p["csv_path"], "target_month": p["target_month"]},
                worker_fn=lambda prog, pr=p.get("plan_rows") or [], tm=p["target_month"]: py_act.run_vip_upgrade_execute(pr, tm, on_progress=prog),
                hold_write_lock=True,
            )
            if job.get("status") == "ERROR":
                return JSONResponse({"ok": False, "error": job.get("error"), "job": job}, status_code=409)
            return JSONResponse({"ok": True, "async": True, "engine": "python", "mode": "execute", "job": job})

    # --- 10. READ: Báo giá nhanh LCL / FCL (Direct Python) ---
    if action_id == "quick-quote":
        q_type = str(body.get("quote_type") or "LCL").strip().upper()
        job = job_store.create_job(
            action_id=action_id,
            title=f"Báo giá nhanh ({q_type})",
            mode="READ",
            engine="python",
            params=body,
        )
        try:
            res = await asyncio.to_thread(kd_act.run_quick_quote, body)
            updated = job_store.update_job(job["job_id"], status="DONE", summary=res.get("summary") or "Đã tính báo giá.", result=res)
            return JSONResponse({"ok": True, "engine": "python", "job": updated, "result": res})
        except Exception as exc:
            updated = job_store.update_job(job["job_id"], status="ERROR", error=str(exc))
            return JSONResponse({"ok": False, "error": str(exc), "job": updated}, status_code=400)

    # --- 11. READ: Lọc mail tiềm năng Outlook Classic (Direct Python COM) ---
    if action_id == "outlook-leads":
        acc = str(body.get("account") or "thuyn@erktransport.com").strip()
        o_mode = "all" if str(body.get("mode") or "weekly").strip().lower() == "all" else "weekly"
        days = max(1, min(365, int(body.get("days") or 7)))
        merge_excel = bool(body.get("merge_excel", True))
        filter_source = "all_inbox" if str(body.get("filter_source") or "support_group").strip().lower() == "all_inbox" else "support_group"
        label = "Toàn bộ Inbox" if o_mode == "all" else f"{days} ngày gần nhất"
        src_lbl = "support@erktransport.com" if filter_source == "support_group" else "Toàn bộ hộp thư"
        job = _launch_python_job(
            action_id=action_id,
            title=f"Lọc Outlook ({src_lbl} · {label})",
            mode="READ",
            params={"account": acc, "mode": o_mode, "days": days, "merge_excel": merge_excel, "filter_source": filter_source},
            worker_fn=lambda prog, a=acc, m=o_mode, d=days, me=merge_excel, fs=filter_source: kd_act.run_outlook_leads(
                account=a, mode=m, days=d, merge_excel=me, filter_source=fs, on_progress=prog
            ),
        )
        return JSONResponse({"ok": True, "async": True, "engine": "python", "job": job})

    # --- 12. READ: Tra cứu chính sách XNK & Mã HS (Python nội bộ / NotebookLM) ---
    if action_id == "xnk-lookup":
        x_mode = "notebooklm" if str(body.get("mode") or "local").strip().lower() == "notebooklm" else "local"
        q_txt = str(body.get("question") or body.get("query") or body.get("hs_code") or "").strip()
        if not q_txt:
            return JSONResponse({"ok": False, "error": "Vui lòng nhập Tên hàng hóa, Mã HS hoặc Câu hỏi tra cứu."}, status_code=400)
        title = (
            f"Tra cứu NotebookLM: {q_txt[:48]}"
            if x_mode == "notebooklm"
            else f"Tra cứu Chính sách XNK nội bộ: {q_txt[:48]}"
        )
        job = _launch_python_job(
            action_id=action_id,
            title=title,
            mode="READ",
            params=body,
            worker_fn=lambda prog, p=body: kd_act.run_xnk_lookup(p, on_progress=prog),
        )
        return JSONResponse({"ok": True, "async": True, "engine": "python", "job": job})

    # --- 13. READ: Pre-Doc Check CMS (Đơn đã chốt thông tin chưa vào TK/Lô/Xe) ---
    if action_id == "pre-doc-check":
        scope = "before_export" if str(body.get("scope") or "").strip().lower() == "before_export" else "china_pending"
        inc_car = bool(body.get("include_has_car_no_file", False))
        job = _launch_python_job(
            action_id=action_id,
            title="Pre-Doc Check CMS (Đơn đã chốt chưa vào tờ khai/lô/xe)",
            mode="READ",
            params={"scope": scope, "include_has_car_no_file": inc_car},
            worker_fn=lambda prog, sc=scope, ic=inc_car: kd_act.run_pre_doc_check(
                scope=sc, include_has_car_no_file=ic, on_progress=prog
            ),
        )
        return JSONResponse({"ok": True, "async": True, "engine": "python", "job": job})

    # --- 14. WRITE: Cập nhật 1 mục hàng Pre-Doc Check trực tiếp lên CMS ---
    if action_id == "pre-doc-update-item":
        product_id = int(body.get("product_id") or 0)
        order_id = int(body.get("order_id") or 0)
        order_code = str(body.get("order_code") or "").strip()
        updates = body.get("updates")
        if product_id <= 0 or not isinstance(updates, dict) or not updates:
            return JSONResponse({"ok": False, "error": "Thiếu product_id hoặc trường cập nhật hợp lệ."}, status_code=400)
        job = job_store.create_job(
            action_id=action_id,
            title=f"Cập nhật Pre-Doc đơn {order_code or order_id} (ID {product_id})",
            mode="WRITE",
            engine="python",
            params={"product_id": product_id, "order_id": order_id, "order_code": order_code, "updates": updates},
        )
        try:
            res = await asyncio.to_thread(kd_act.update_predoc_item, product_id, order_id, order_code, updates)
            updated = job_store.update_job(job["job_id"], status="DONE", summary=res.get("summary") or "Đã cập nhật CMS.", result=res)
            return JSONResponse({"ok": True, "engine": "python", "job": updated, "result": res})
        except Exception as exc:
            updated = job_store.update_job(job["job_id"], status="ERROR", error=str(exc))
            return JSONResponse({"ok": False, "error": str(exc), "job": updated}, status_code=400)

    # --- 15. READ (Chặng 3): Hiệu quả kênh Marketing (Meta API + CMS + Excel) ---
    if action_id == "marketing-channels":
        now_vn = datetime.now(VN_TZ)
        month = max(1, min(12, int(body.get("month") or now_vn.month)))
        year = max(2024, min(2030, int(body.get("year") or now_vn.year)))
        job = _launch_python_job(
            action_id=action_id,
            title=f"Hiệu quả kênh Marketing (T{month:02d}/{year})",
            mode="READ",
            params={"month": month, "year": year},
            worker_fn=lambda prog, m=month, y=year: mkt_act.run_marketing_channels(month=m, year=y, on_progress=prog),
        )
        return JSONResponse({"ok": True, "async": True, "engine": "python", "job": job})

    # --- 16. READ (Chặng 3): Phễu contact L0 -> L1 ---
    if action_id == "marketing-funnel":
        now_vn = datetime.now(VN_TZ)
        from_date = str(body.get("from_date") or "").strip() or (now_vn - timedelta(days=90)).strftime("%d/%m/%Y")
        to_date = str(body.get("to_date") or "").strip() or now_vn.strftime("%d/%m/%Y")
        channel = str(body.get("channel") or "ALL").strip() or "ALL"
        sale = str(body.get("sale") or "").strip()
        pkd = str(body.get("pkd") or "ALL").strip() or "ALL"
        force_refresh = bool(body.get("force_refresh", False))
        job = _launch_python_job(
            action_id=action_id,
            title=f"Phễu contact L0 -> L1 ({from_date} - {to_date})",
            mode="READ",
            params={"from_date": from_date, "to_date": to_date, "channel": channel, "sale": sale, "pkd": pkd, "force_refresh": force_refresh},
            worker_fn=lambda prog, fd=from_date, td=to_date, ch=channel, sl=sale, p=pkd, fr=force_refresh: mkt_act.run_marketing_funnel(
                from_date=fd, to_date=td, channel_filter=ch, sale_filter=sl, pkd_filter=p, force_refresh=fr, on_progress=prog
            ),
        )
        return JSONResponse({"ok": True, "async": True, "engine": "python", "job": job})

    # --- 17. READ (Chặng 3): Xếp hạng Sale chốt từ L0 ---
    if action_id == "marketing-sale-ranking":
        now_vn = datetime.now(VN_TZ)
        from_date = str(body.get("from_date") or "").strip() or (now_vn - timedelta(days=90)).strftime("%d/%m/%Y")
        to_date = str(body.get("to_date") or "").strip() or now_vn.strftime("%d/%m/%Y")
        min_l0 = max(1, int(body.get("min_l0") or 1))
        pkd = str(body.get("pkd") or "ALL").strip() or "ALL"
        force_refresh = bool(body.get("force_refresh", False))
        job = _launch_python_job(
            action_id=action_id,
            title=f"Xếp hạng Sale chốt từ L0 ({from_date} - {to_date})",
            mode="READ",
            params={"from_date": from_date, "to_date": to_date, "min_l0": min_l0, "pkd": pkd, "force_refresh": force_refresh},
            worker_fn=lambda prog, fd=from_date, td=to_date, ml=min_l0, p=pkd, fr=force_refresh: mkt_act.run_marketing_sale_ranking(
                from_date=fd, to_date=td, min_l0=ml, pkd_filter=p, force_refresh=fr, on_progress=prog
            ),
        )
        return JSONResponse({"ok": True, "async": True, "engine": "python", "job": job})

    # --- 18. READ (Chặng 3): KPI & Đánh giá P3 Marketing (Hằng, Linh, Hương) ---
    if action_id == "marketing-p3":
        now_vn = datetime.now(VN_TZ)
        month = max(1, min(12, int(body.get("month") or 11)))
        year = max(2024, min(2030, int(body.get("year") or now_vn.year)))
        force_refresh = bool(body.get("force_refresh", False))
        job = _launch_python_job(
            action_id=action_id,
            title=f"KPI & Đánh giá P3 Marketing (T{month:02d}/{year})",
            mode="READ",
            params={"month": month, "year": year, "force_refresh": force_refresh},
            worker_fn=lambda prog, m=month, y=year, fr=force_refresh: mkt_act.run_marketing_p3(
                month=m, year=y, force_refresh=fr, on_progress=prog
            ),
        )
        return JSONResponse({"ok": True, "async": True, "engine": "python", "job": job})

    # --- 19. READ (Chặng 4): Nhân sự & Đánh giá P3 PKD ---
    if action_id == "quantri-p3-pkd":
        now_vn = datetime.now(VN_TZ)
        month = max(1, min(12, int(body.get("month") or 11)))
        year = max(2024, min(2030, int(body.get("year") or now_vn.year)))
        pkd = str(body.get("pkd") or "ALL").strip() or "ALL"
        force_refresh = bool(body.get("force_refresh", False))
        job = _launch_python_job(
            action_id=action_id,
            title=f"Nhân sự & Đánh giá P3 PKD [{pkd}] (T{month:02d}/{year})",
            mode="READ",
            params={"month": month, "year": year, "pkd": pkd, "force_refresh": force_refresh},
            worker_fn=lambda prog, m=month, y=year, p=pkd, fr=force_refresh: qt_act.run_quantri_p3_pkd(
                month=m, year=y, pkd_filter=p, force_refresh=fr, on_progress=prog
            ),
        )
        return JSONResponse({"ok": True, "async": True, "engine": "python", "job": job})

    # --- 20. READ (Chặng 4): Báo cáo năm format v22 & Xuất Excel đa sheet ---
    if action_id == "quantri-report-v22":
        now_vn = datetime.now(VN_TZ)
        year = max(2024, min(2030, int(body.get("year") or now_vn.year)))
        to_month = max(1, min(12, int(body.get("to_month") or now_vn.month)))
        pkd = str(body.get("pkd") or "ALL").strip() or "ALL"
        force_refresh = bool(body.get("force_refresh", False))
        job = _launch_python_job(
            action_id=action_id,
            title=f"Báo cáo năm format v22 [{pkd}] (T01-T{to_month:02d}/{year})",
            mode="READ",
            params={"year": year, "to_month": to_month, "pkd": pkd, "force_refresh": force_refresh},
            worker_fn=lambda prog, y=year, tm=to_month, p=pkd, fr=force_refresh: qt_act.run_quantri_report_v22(
                year=y, to_month=tm, pkd_filter=p, force_refresh=fr, on_progress=prog
            ),
        )
        return JSONResponse({"ok": True, "async": True, "engine": "python", "job": job})

    return JSONResponse({"ok": False, "error": f"Không hỗ trợ action '{action_id}'."}, status_code=404)


async def api_automations(request: Request):
    def _load():
        sidecars = agy_svc.list_sidecar_automations()
        win_tasks = agy_svc.list_windows_tasks()
        return {"ok": True, "sidecars": sidecars, "windows_tasks": win_tasks}

    data = await asyncio.to_thread(_load)
    return JSONResponse(data)


async def api_conversation_detail(request: Request):
    cid = str(request.path_params.get("cid") or "").strip()
    if not cid:
        return JSONResponse({"ok": False, "error": "Thiếu conversation_id"}, status_code=400)
    data = await asyncio.to_thread(agy_svc.get_conversation_detail, cid)
    return JSONResponse(data, status_code=200 if data.get("ok") else 404)


async def api_run_sidecar_now(request: Request):
    sc_name = str(request.path_params.get("name") or "").strip()
    if not sc_name or "/" in sc_name or "\\" in sc_name or ".." in sc_name:
        return JSONResponse({"ok": False, "error": "Tên sidecar không hợp lệ."}, status_code=400)
    sc_file = SIDECAR_DIR / sc_name / "sidecar.json"
    if not sc_file.exists():
        return JSONResponse({"ok": False, "error": f"Không tìm thấy sidecar '{sc_name}'."}, status_code=404)

    data = json.loads(sc_file.read_text(encoding="utf-8"))
    args = data.get("args") or []
    prompt = args[-1] if args else ""
    if not prompt:
        return JSONResponse({"ok": False, "error": "Sidecar không có prompt thực thi."}, status_code=400)

    display_name = data.get("display_name") or sc_name
    is_write = sc_name == "eureka-cms-kho-hang-tuan"
    job = _launch_agentapi_job(
        action_id=f"sidecar:{sc_name}",
        title=f"Chạy ngay Automation: {display_name}",
        mode="WRITE" if is_write else "READ",
        params={"sidecar": sc_name},
        prompt=prompt,
        model="flash",
        hold_write_lock=is_write,
    )
    if job.get("status") == "ERROR":
        return JSONResponse({"ok": False, "error": job.get("error"), "job": job}, status_code=409)
    return JSONResponse({"ok": True, "async": True, "job": job})


async def api_run_wintask_now(request: Request):
    body = await _read_json(request)
    task_name = str(body.get("task_name") or "").strip()
    job = job_store.create_job(
        action_id="wintask",
        title=f"Chạy Windows Task: {task_name}",
        mode="READ",
        engine="schtasks",
        params={"task_name": task_name},
    )
    try:
        res = await asyncio.to_thread(agy_svc.run_windows_task_now, task_name)
        if res.get("ok"):
            updated = job_store.update_job(job["job_id"], status="DONE", summary=res.get("output") or "Đã kích hoạt Task.", result=res)
            return JSONResponse({"ok": True, "job": updated, "result": res})
        updated = job_store.update_job(job["job_id"], status="ERROR", error=res.get("output") or "Lỗi schtasks")
        return JSONResponse({"ok": False, "error": updated["error"], "job": updated}, status_code=400)
    except Exception as exc:
        updated = job_store.update_job(job["job_id"], status="ERROR", error=str(exc))
        return JSONResponse({"ok": False, "error": str(exc), "job": updated}, status_code=400)


async def api_jobs(request: Request):
    mode = request.query_params.get("mode", "all")

    def _load():
        jobs = job_store.list_jobs(mode_filter=mode, limit=80)
        agy_svc.sync_running_agentapi_jobs(jobs, job_store.update_job)
        return job_store.list_jobs(mode_filter=mode, limit=80)

    items = await asyncio.to_thread(_load)
    return JSONResponse({"ok": True, "jobs": items})


async def api_job_detail(request: Request):
    jid = request.path_params.get("job_id", "")

    def _load():
        j = job_store.get_job(jid)
        if j and j.get("status") == "RUNNING" and j.get("engine") == "agentapi":
            agy_svc.sync_running_agentapi_jobs([j], job_store.update_job)
            j = job_store.get_job(jid)
        return j

    job = await asyncio.to_thread(_load)
    if not job:
        return JSONResponse({"ok": False, "error": "Không tìm thấy job"}, status_code=404)
    return JSONResponse({"ok": True, "job": job})


async def api_downloads(request: Request):
    def _scan():
        items: List[Dict[str, Any]] = []
        roots = [DOWNLOADS_DIR, DOWNLOADS_DIR / "cms_erk_exports"]
        seen = set()
        for r in roots:
            if not r.exists():
                continue
            for p in r.iterdir():
                if not p.is_file():
                    continue
                if p.suffix.lower() not in ALLOWED_DOWNLOAD_EXTS:
                    continue
                if p.name.startswith("~$"):
                    continue
                key = str(p.resolve())
                if key in seen:
                    continue
                seen.add(key)
                st = p.stat()
                rel = p.relative_to(DOWNLOADS_DIR).as_posix()
                items.append(
                    {
                        "name": p.name,
                        "rel_path": rel,
                        "size_bytes": st.st_size,
                        "modified_ts": st.st_mtime,
                        "modified_vn": datetime.fromtimestamp(st.st_mtime, tz=VN_TZ).strftime("%d/%m/%Y %H:%M"),
                    }
                )
        items.sort(key=lambda x: x["modified_ts"], reverse=True)
        return items[:60]

    files = await asyncio.to_thread(_scan)
    return JSONResponse({"ok": True, "files": files})


async def api_download_file(request: Request):
    rel = str(request.query_params.get("name") or "").strip().lstrip("/\\")
    if not rel or ".." in rel:
        return JSONResponse({"ok": False, "error": "Tên file không hợp lệ."}, status_code=400)
    base_resolved = DOWNLOADS_DIR.resolve()
    target = (DOWNLOADS_DIR / rel).resolve()
    if base_resolved not in target.parents:
        return JSONResponse({"ok": False, "error": "Đường dẫn bị từ chối."}, status_code=403)
    if not target.is_file() or target.suffix.lower() not in ALLOWED_DOWNLOAD_EXTS:
        return JSONResponse({"ok": False, "error": "Không tìm thấy file hợp lệ."}, status_code=404)
    return FileResponse(str(target), filename=target.name)


async def api_reports(request: Request):
    category = str(request.query_params.get("category") or "all").strip().lower()
    query = str(request.query_params.get("q") or "").strip().lower()

    def _gather():
        jobs = job_store.list_jobs(limit=100)
        items = agy_svc.collect_all_report_files(jobs)
        if category and category != "all":
            items = [x for x in items if x.get("category") == category]
        if query:
            items = [
                x
                for x in items
                if query in x["name"].lower()
                or query in x["source_label"].lower()
                or query in x["folder_hint"].lower()
            ]
        return items

    files = await asyncio.to_thread(_gather)
    return JSONResponse({"ok": True, "files": files})


async def api_report_file_download(request: Request):
    fid = str(request.path_params.get("file_id") or "").strip()
    target = await asyncio.to_thread(agy_svc.resolve_report_file, fid)
    if not target:
        return JSONResponse({"ok": False, "error": "Không tìm thấy file báo cáo hợp lệ."}, status_code=404)
    return FileResponse(str(target), filename=target.name)


async def api_report_file_open(request: Request):
    if not _is_direct_local_request(request):
        return JSONResponse(
            {"ok": False, "error": "Không thể mở cửa sổ file từ xa qua Tunnel. Vui lòng dùng nút Tải."},
            status_code=403,
        )
    fid = str(request.path_params.get("file_id") or "").strip()
    target = await asyncio.to_thread(agy_svc.resolve_report_file, fid)
    if not target:
        return JSONResponse({"ok": False, "error": "Không tìm thấy file báo cáo hợp lệ."}, status_code=404)
    try:
        os.startfile(str(target))
        return JSONResponse({"ok": True, "opened": target.name})
    except Exception as exc:
        return JSONResponse({"ok": False, "error": str(exc)}, status_code=500)


async def api_bridge_info(request: Request):
    if not _is_direct_local_request(request):
        return JSONResponse({"ok": False, "error": "Chỉ xem được Bridge Token từ localhost trực tiếp."}, status_code=403)
    return JSONResponse({"ok": True, "token": BRIDGE_TOKEN})


async def api_fingerprint(request: Request):
    info = await asyncio.to_thread(agy_svc.get_antigravity_fingerprint)
    return JSONResponse(
        {
            "ok": True,
            "fingerprint": info["fingerprint"],
            "running_cids": info["running_cids"],
            "running_count": info["running_count"],
            "server_time_vn": datetime.now(VN_TZ).strftime("%d/%m/%Y %H:%M:%S"),
        }
    )


async def api_events(request: Request):
    """Server-Sent Events (SSE) stream pushing Antigravity DB & job updates in real time."""

    async def event_stream():
        last_fp = None
        last_ping = asyncio.get_event_loop().time()
        try:
            init_info = await asyncio.to_thread(agy_svc.get_antigravity_fingerprint)
            last_fp = init_info["fingerprint"]
            payload = json.dumps(
                {
                    "server_time_vn": datetime.now(VN_TZ).strftime("%d/%m/%Y %H:%M:%S"),
                    "running_cids": init_info["running_cids"],
                    "running_count": init_info["running_count"],
                },
                ensure_ascii=False,
            )
            yield ":" + (" " * 4096) + "\n\nretry: 3000\n\n"
            yield f"event: connected\ndata: {payload}\n\n"

            while True:
                if await request.is_disconnected():
                    break
                await asyncio.sleep(1.5)
                if await request.is_disconnected():
                    break

                info = await asyncio.to_thread(agy_svc.get_antigravity_fingerprint)
                now_loop = asyncio.get_event_loop().time()
                if info["fingerprint"] != last_fp:
                    last_fp = info["fingerprint"]
                    # Sync any running web jobs when DB changes
                    await asyncio.to_thread(
                        agy_svc.sync_running_agentapi_jobs,
                        job_store.list_jobs(limit=50),
                        job_store.update_job,
                    )
                    upd_payload = json.dumps(
                        {
                            "changed": True,
                            "server_time_vn": datetime.now(VN_TZ).strftime("%d/%m/%Y %H:%M:%S"),
                            "running_cids": info["running_cids"],
                            "running_count": info["running_count"],
                        },
                        ensure_ascii=False,
                    )
                    yield f"event: antigravity_update\ndata: {upd_payload}\n\n"
                    last_ping = now_loop
                elif now_loop - last_ping >= 12.0:
                    ping_payload = json.dumps(
                        {
                            "server_time_vn": datetime.now(VN_TZ).strftime("%d/%m/%Y %H:%M:%S"),
                            "running_count": info["running_count"],
                        },
                        ensure_ascii=False,
                    )
                    yield f"event: ping\ndata: {ping_payload}\n\n"
                    last_ping = now_loop
        except asyncio.CancelledError:
            return

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache, no-transform",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
            "Content-Encoding": "identity",
        },
    )


async def api_send_telegram(request: Request):
    body = await _read_json(request)
    text = str(body.get("text") or "").strip()
    attach_rel = str(body.get("attach_file") or "").strip()
    file_id = str(body.get("file_id") or "").strip()
    if not text:
        return JSONResponse({"ok": False, "error": "Nội dung gửi Telegram đang trống."}, status_code=400)

    attach_path = None
    if file_id:
        rp = await asyncio.to_thread(agy_svc.resolve_report_file, file_id)
        if rp:
            attach_path = str(rp)
    elif attach_rel and ".." not in attach_rel:
        cand = (DOWNLOADS_DIR / attach_rel).resolve()
        if DOWNLOADS_DIR.resolve() in cand.parents and cand.is_file():
            attach_path = str(cand)

    res = await asyncio.to_thread(cms_svc.send_telegram_report, text, attach_path)
    return JSONResponse(res, status_code=200 if res.get("ok") else 500)


async def api_library_list(request: Request):
    q = str(request.query_params.get("q") or "").strip()
    cat = str(request.query_params.get("category") or "ALL").strip() or "ALL"
    data = await asyncio.to_thread(qt_act.list_pkd_library, q, cat)
    return JSONResponse(data)


async def api_library_read(request: Request):
    doc_id = str(request.path_params.get("doc_id") or "").strip()
    data = await asyncio.to_thread(qt_act.read_pkd_library_doc, doc_id)
    return JSONResponse(data, status_code=200 if data.get("ok") else 404)


async def api_library_download(request: Request):
    doc_id = str(request.path_params.get("doc_id") or "").strip()
    resolved = await asyncio.to_thread(qt_act.resolve_pkd_library_path, doc_id)
    if not resolved:
        return JSONResponse({"ok": False, "error": "Không tìm thấy tài liệu."}, status_code=404)
    fp, _entry = resolved
    return FileResponse(
        path=str(fp),
        filename=fp.name,
        headers={
            "Cache-Control": "no-store",
            "Content-Encoding": "identity",
        },
    )


routes = [
    Route("/", index_page, methods=["GET"]),
    Route("/api/health", api_health, methods=["GET"]),
    Route("/api/config", api_get_config, methods=["GET"]),
    Route("/api/config", api_save_config, methods=["POST"]),
    Route("/api/integrations/status", api_integrations_status, methods=["GET"]),
    Route("/api/integrations/nlm-login", api_nlm_login, methods=["POST"]),
    Route("/api/integrations/nlm-cookie", api_nlm_cookie, methods=["POST"]),
    Route("/api/outlook/email-body", api_outlook_email_body, methods=["POST"]),
    Route("/api/outlook/open-email", api_outlook_open_email, methods=["POST"]),
    Route("/api/bridge-info", api_bridge_info, methods=["GET"]),
    Route("/api/fingerprint", api_fingerprint, methods=["GET"]),
    Route("/api/events", api_events, methods=["GET"]),
    Route("/api/cms/cookie", api_set_cookie, methods=["POST"]),
    Route("/api/actions/{action_id}", api_run_action, methods=["POST"]),
    Route("/api/library/list", api_library_list, methods=["GET"]),
    Route("/api/library/read/{doc_id}", api_library_read, methods=["GET"]),
    Route("/api/library/download/{doc_id}", api_library_download, methods=["GET"]),
    Route("/api/automations", api_automations, methods=["GET"]),
    Route("/api/automations/sidecar/{name}/run", api_run_sidecar_now, methods=["POST"]),
    Route("/api/automations/wintask/run", api_run_wintask_now, methods=["POST"]),
    Route("/api/conversations/{cid}", api_conversation_detail, methods=["GET"]),
    Route("/api/jobs", api_jobs, methods=["GET"]),
    Route("/api/jobs/{job_id}", api_job_detail, methods=["GET"]),
    Route("/api/reports", api_reports, methods=["GET"]),
    Route("/api/reports/file/{file_id}", api_report_file_download, methods=["GET"]),
    Route("/api/reports/open/{file_id}", api_report_file_open, methods=["POST"]),
    Route("/api/downloads", api_downloads, methods=["GET"]),
    Route("/api/downloads/file", api_download_file, methods=["GET"]),
    Route("/api/telegram/send", api_send_telegram, methods=["POST"]),
    Mount("/static", app=StaticFiles(directory=str(STATIC_DIR)), name="static"),
]

middleware = [
    Middleware(
        CORSMiddleware,
        allow_origins=["https://erkcheck.netlify.app", "http://127.0.0.1:8787", "http://localhost:8787"],
        allow_origin_regex=r"^https://[a-z0-9-]+\.netlify\.app$",
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["Content-Type", "X-Bridge-Token", "Authorization"],
    ),
    Middleware(BridgeAuthMiddleware),
]

app = Starlette(debug=False, routes=routes, middleware=middleware)


if __name__ == "__main__":
    host = os.environ.get("EUREKA_CMD_HOST", "127.0.0.1")
    port = int(os.environ.get("EUREKA_CMD_PORT", "8787"))
    uvicorn.run(app, host=host, port=port, log_level="info")
