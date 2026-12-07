"""Direct Python engines for Chặng 3 (Marketing): Channels, L0->L1 Funnel, Sale Ranking, P3 Marketing."""

from __future__ import annotations

import calendar
import csv
import re
import statistics
import sys
import threading
import time
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

import openpyxl
import requests

VN_TZ = timezone(timedelta(hours=7))
BASE_DIR = Path(__file__).resolve().parent.parent
AI_AGENT2_ENV = Path(r"D:\AI AGENT THUY\AI Agent 2\.env")
MKT_2026_DIR = Path(
    r"C:\Users\thuyn\OneDrive - EUREKA TRADE AND IMPORT EXPORT COMPANY LIMITED\Phòng Marketing - Eureka - Marketing - Eureka\1. Báo cáo Marketing\BÁO CÁO 2026"
)
DOWNLOADS_DIR = Path.home() / "Downloads"
META_GRAPH_URL = "https://graph.facebook.com/v19.0"

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from services import cms_service as cms_svc

SOURCE_LABELS: Dict[int, str] = {
    0: "Lead Facebook",
    1: "Tin nhắn Facebook",
    2: "Khách hàng hệ thống",
    3: "Không xác định",
    4: "Comment Facebook",
    5: "Hotline",
    6: "Zalo",
    7: "Google Ads",
    8: "TikTok",
    9: "YouTube",
    10: "GG Map",
    11: "Webinar",
    12: "Hội chợ/triển lãm",
}

CMS_STATUS_LABELS: Dict[int, str] = {
    0: "L0. Raw Data",
    1: "L1. Sale KH mới",
    2: "L2. Đang sử dụng DV",
    3: "L3. Tạm dừng/Chưa đi",
    4: "L4. Resale",
    5: "L5. Hạn chế/Xóa",
}

_FUNNEL_LOCK = threading.Lock()
_FUNNEL_CACHE: Dict[Tuple[str, str], Dict[str, Any]] = {}
_FUNNEL_TTL_SEC = 60.0

_EMOJI_RE = re.compile(
    "[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0000FE00-\U0000FE0F\u200d]+",
    flags=re.UNICODE,
)


def _strip_emoji(text: Any) -> str:
    return _EMOJI_RE.sub("", str(text or "")).strip()


def _safe_float(val: Any, default: float = 0.0) -> float:
    if val is None or val == "":
        return default
    if isinstance(val, (int, float)):
        return float(val)
    s = str(val).strip().replace(",", "").replace(" ", "")
    if not s or s in ("-", "--") or s.startswith("#"):
        return default
    try:
        return float(s)
    except Exception:
        return default


def _source_to_channel(src_id: Any) -> str:
    try:
        sid = int(src_id)
    except Exception:
        return "Chưa gắn nguồn"
    if sid in (0, 1, 4):
        return "Facebook"
    if sid == 6:
        return "Zalo"
    if sid == 8:
        return "TikTok"
    if sid == 9:
        return "YouTube"
    if sid in (7, 10):
        return "Google / Map"
    if sid == 5:
        return "Hotline"
    if sid in (11, 12):
        return "Webinar / Sự kiện"
    if sid == 2:
        return "Hệ thống"
    return "Chưa gắn nguồn"


def _parse_ms_date(val: Any) -> Optional[datetime]:
    if not val:
        return None
    m = re.search(r"(-?\d+)", str(val))
    if not m:
        return None
    try:
        ms = int(m.group(1))
        return datetime.fromtimestamp(ms / 1000.0, tz=VN_TZ)
    except Exception:
        return None


def _parse_vn_date(s: str, default: Optional[datetime] = None) -> datetime:
    txt = str(s or "").strip()
    if not txt:
        if default is not None:
            return default
        return datetime.now(VN_TZ)
    for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y"):
        try:
            dt = datetime.strptime(txt, fmt)
            return dt.replace(tzinfo=VN_TZ)
        except ValueError:
            pass
    if default is not None:
        return default
    raise ValueError(f"Định dạng ngày không hợp lệ: '{txt}' (cần dd/MM/yyyy).")


def _norm_phone_code(val: Any) -> str:
    digits = re.sub(r"\D+", "", str(val or ""))
    if not digits:
        return ""
    if digits.startswith("84") and len(digits) > 9:
        digits = digits[2:]
    if digits.startswith("0") and len(digits) > 8:
        digits = digits[1:]
    return digits


def _load_env_file(path: Path) -> Dict[str, str]:
    out: Dict[str, str] = {}
    if not path.exists():
        return out
    try:
        for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
            s = line.strip()
            if not s or s.startswith("#") or "=" not in s:
                continue
            k, _, v = s.partition("=")
            key = k.strip()
            val = v.strip().strip('"').strip("'")
            if key and val:
                out[key] = val
    except Exception:
        pass
    return out


def _get_cms_client():
    erk_mod = cms_svc.get_erk_module()
    client = erk_mod.CMSClient()
    st = client.check_session()
    if not st.get("authenticated"):
        raise RuntimeError(
            "Phiên CMS đã hết hạn hoặc chưa đăng nhập. Vui lòng bấm 'Cập nhật Cookie CMS' ở thanh trên."
        )
    return client


# ---------------------------------------------------------------------------
# Shared CMS L0 -> L1 Dataset Fetcher
# ---------------------------------------------------------------------------

def _fetch_l0_l1_dataset(
    from_date: str,
    to_date: str,
    force_refresh: bool = False,
    on_progress: Optional[Callable[[str], None]] = None,
) -> Dict[str, Any]:
    def prog(msg: str):
        if on_progress:
            on_progress(msg)

    now_vn = datetime.now(VN_TZ)
    dt_from = _parse_vn_date(from_date, default=now_vn - timedelta(days=90))
    dt_to = _parse_vn_date(to_date, default=now_vn)
    if dt_from > dt_to:
        dt_from, dt_to = dt_to, dt_from

    from_str = dt_from.strftime("%d/%m/%Y")
    to_str = dt_to.strftime("%d/%m/%Y")
    cache_key = (from_str, to_str)

    if not force_refresh:
        with _FUNNEL_LOCK:
            cached = _FUNNEL_CACHE.get(cache_key)
            if cached and (time.time() - cached["ts"] < _FUNNEL_TTL_SEC):
                c_data = cached["data"]
                prog(f"Dùng cache phễu L0->L1 kỳ {from_str} - {to_str} ({len(c_data['contacts'])} contact)...")
                return c_data

    client = _get_cms_client()

    # 1. Fetch Contact RAW (L0)
    prog(f"Đang tải Contact L0 (RAW) từ CMS ({from_str} - {to_str})...")
    raw_items: List[Dict[str, Any]] = []
    raw_total = 0
    page = 1
    page_size = 500
    while page <= 20:
        resp = client.session.post(
            f"{client.base_url}/customer/SearchRawData",
            data={
                "page": page,
                "pageSize": page_size,
                "keyword": "",
                "wareHouseId": "",
                "userId": "",
                "officeId": "",
                "maketingId": "",
                "type": "",
                "source": "",
                "city": "",
                "fromDate": from_str,
                "toDate": to_str,
                "checkExactCode": "false",
                "newContact": "false",
                "lead": "",
                "campain": "",
            },
            timeout=30,
        )
        if resp.status_code != 200:
            raise RuntimeError(f"CMS /customer/SearchRawData trả HTTP {resp.status_code}.")
        payload = resp.json()
        if page == 1:
            raw_total = int(payload.get("totalRecord") or 0)
        batch = payload.get("listResult") or []
        raw_items.extend(batch)
        if not batch or len(raw_items) >= raw_total:
            break
        page += 1

    # 2. Fetch official Customers (L1+) from dt_from up to max(dt_to, today) so late conversions are matched
    cus_to_dt = max(dt_to, now_vn)
    cus_to_str = cus_to_dt.strftime("%d/%m/%Y")
    prog(f"Đang tải danh sách Khách hàng chính thức L1+ ({from_str} - {cus_to_str}) để đối chiếu...")
    cus_items: List[Dict[str, Any]] = []
    cus_total = 0
    page = 1
    while page <= 20:
        resp = client.session.post(
            f"{client.base_url}/customer/SearchCustomer",
            data={
                "page": page,
                "pageSize": page_size,
                "keyword": "",
                "wareHouseId": "",
                "statusId": -1,
                "userId": "",
                "officeId": "",
                "maketingId": "",
                "isCheck": "false",
                "vip": "",
                "type": "",
                "source": "",
                "city": "",
                "fromDate": from_str,
                "toDate": cus_to_str,
                "checkExactCode": "false",
                "isActive": "false",
                "lead": "",
                "campain": "",
            },
            timeout=30,
        )
        if resp.status_code != 200:
            raise RuntimeError(f"CMS /customer/SearchCustomer trả HTTP {resp.status_code}.")
        payload = resp.json()
        if page == 1:
            cus_total = int(payload.get("totalRecord") or 0)
        batch = payload.get("listResult") or []
        cus_items.extend(batch)
        if not batch or len(cus_items) >= cus_total:
            break
        page += 1

    cus_by_id: Dict[int, Dict[str, Any]] = {}
    cus_by_code: Dict[str, Dict[str, Any]] = {}
    for c in cus_items:
        cid = c.get("Id")
        if cid:
            cus_by_id[int(cid)] = c
        ncode = _norm_phone_code(c.get("ContactCode") or c.get("Phone"))
        if ncode and ncode not in cus_by_code:
            cus_by_code[ncode] = c

    prog(f"Đang đối chiếu {len(raw_items)} L0 với {len(cus_items)} tài khoản chính thức...")
    contacts: List[Dict[str, Any]] = []
    for raw in raw_items:
        l0_dt = _parse_ms_date(raw.get("Created"))
        raw_cid = raw.get("CustomerId")
        ncode = _norm_phone_code(raw.get("ContactCode") or raw.get("Phone"))
        cus = None
        if raw_cid:
            try:
                cus = cus_by_id.get(int(raw_cid))
            except Exception:
                cus = None
        if cus is None and ncode:
            cus = cus_by_code.get(ncode)

        is_l1 = bool(cus is not None or raw_cid)
        l1_dt = _parse_ms_date(cus.get("L1Date") or cus.get("Created")) if cus else None
        l2_dt = _parse_ms_date(cus.get("L2Date")) if cus else None

        days_to_l1: Optional[float] = None
        hours_to_l1: Optional[float] = None
        if is_l1 and l0_dt and l1_dt:
            diff_sec = max(0.0, (l1_dt - l0_dt).total_seconds())
            days_to_l1 = round(diff_sec / 86400.0, 2)
            hours_to_l1 = round(diff_sec / 3600.0, 1)

        sum_orders = int((cus.get("SumOrder") if cus else 0) or 0)
        cms_status = int(cus.get("Status") or 1) if cus else (1 if is_l1 else 0)
        is_l2 = bool(cus and (cms_status == 2 or l2_dt is not None or sum_orders > 0))

        sale_raw = str((cus.get("UserFullName") if cus else None) or raw.get("UserFullName") or "").strip()
        sale_name = _strip_emoji(sale_raw) if sale_raw else "Chưa phân Sale"
        mkt_raw = str(raw.get("MaketingFullName") or (cus.get("MaketingFullName") if cus else "") or "").strip()
        mkt_name = _strip_emoji(mkt_raw) if mkt_raw else "-"

        src_id = cus.get("Source") if (cus and cus.get("Source") not in (None, 3) and raw.get("Source") in (None, 3)) else raw.get("Source")
        src_name = SOURCE_LABELS.get(src_id, f"Nguồn #{src_id}" if src_id is not None else "Không xác định")
        channel = _source_to_channel(src_id)

        full_name = _strip_emoji((cus.get("FullName") if cus else None) or raw.get("FullName") or "")
        phone = str((cus.get("Phone") if cus else None) or raw.get("Phone") or "").strip()
        cus_code = str((cus.get("Code") if cus else None) or raw.get("CustomerCode") or "").strip()

        contacts.append(
            {
                "raw_id": raw.get("Id"),
                "customer_id": (cus.get("Id") if cus else raw_cid) or "",
                "customer_code": cus_code,
                "full_name": full_name or (f"Contact #{raw.get('Id')}" if raw.get("Id") else "-"),
                "phone": phone,
                "source_id": src_id,
                "source_name": src_name,
                "channel": channel,
                "sale_name": sale_name,
                "mkt_name": mkt_name,
                "l0_ts": l0_dt.timestamp() if l0_dt else 0.0,
                "l0_date": l0_dt.strftime("%d/%m/%Y %H:%M") if l0_dt else "-",
                "l1_ts": l1_dt.timestamp() if l1_dt else 0.0,
                "l1_date": l1_dt.strftime("%d/%m/%Y %H:%M") if l1_dt else "-",
                "l2_date": l2_dt.strftime("%d/%m/%Y") if l2_dt else "-",
                "is_l1": is_l1,
                "is_l2": is_l2,
                "sum_orders": sum_orders,
                "cms_status": cms_status,
                "cms_status_label": CMS_STATUS_LABELS.get(cms_status, f"L{cms_status}"),
                "days_to_l1": days_to_l1,
                "hours_to_l1": hours_to_l1,
            }
        )

    data = {
        "from_date": from_str,
        "to_date": to_str,
        "cus_to_date": cus_to_str,
        "total_raw_reported": raw_total,
        "total_cus_reported": cus_total,
        "contacts": contacts,
        "client": client,
    }
    with _FUNNEL_LOCK:
        _FUNNEL_CACHE[cache_key] = {"ts": time.time(), "data": data}
    return data


# ---------------------------------------------------------------------------
# 1. HIEU QUA KENH MARKETING (Meta API + CMS + Zalo + Excel)
# ---------------------------------------------------------------------------

def _fetch_meta_live(month: int, year: int) -> Dict[str, Any]:
    env_vars = _load_env_file(AI_AGENT2_ENV)
    token = env_vars.get("META_ACCESS_TOKEN", "")
    page_id = env_vars.get("META_PAGE_ID", "")
    if not token or not page_id:
        return {"ok": False, "error": "Chưa cấu hình META_ACCESS_TOKEN hoặc META_PAGE_ID."}

    last_day = calendar.monthrange(year, month)[1]
    start = f"{year}-{month:02d}-01"
    end = f"{year}-{month:02d}-{last_day:02d}"

    try:
        r_page = requests.get(
            f"{META_GRAPH_URL}/{page_id}",
            params={
                "access_token": token,
                "fields": "access_token,name,fan_count,followers_count,new_like_count,talking_about_count",
            },
            timeout=12,
        )
        p_data = r_page.json()
        if "error" in p_data:
            return {"ok": False, "error": p_data["error"].get("message") or "Meta API từ chối token"}

        page_token = p_data.get("access_token") or token
        r_ins = requests.get(
            f"{META_GRAPH_URL}/{page_id}/insights",
            params={
                "access_token": page_token,
                "metric": "page_impressions_unique,page_post_engagements,page_views_total,page_follows",
                "period": "month",
                "since": start,
                "until": end,
            },
            timeout=12,
        )
        ins_data = r_ins.json()
        ins_vals: Dict[str, Any] = {}
        for metric in ins_data.get("data") or []:
            name = metric.get("name")
            vals = metric.get("values") or []
            if name and vals:
                ins_vals[name] = vals[-1].get("value", 0) or 0

        return {
            "ok": True,
            "page_name": _strip_emoji(p_data.get("name") or "Eureka Logistics"),
            "followers": int(p_data.get("followers_count") or p_data.get("fan_count") or 0),
            "talking_about": int(p_data.get("talking_about_count") or 0),
            "impressions_unique": int(ins_vals.get("page_impressions_unique") or 0),
            "engagements": int(ins_vals.get("page_post_engagements") or 0),
            "page_views": int(ins_vals.get("page_views_total") or 0),
            "new_follows": int(ins_vals.get("page_follows") or 0),
        }
    except Exception as exc:
        return {"ok": False, "error": str(exc)[:220]}


def _read_marketing_excel_kpis(month: int) -> List[Dict[str, Any]]:
    """Extract monthly targets and reported actuals from OneDrive Marketing 2026 Excel files."""
    kpis: List[Dict[str, Any]] = []
    hang_file = MKT_2026_DIR / "BÁO CÁO MKT 2026 - Hằng.xlsx"
    linh_file = MKT_2026_DIR / "BÁO CÁO MKT 2026 - Linh.xlsx"

    def _fmt_metric(v: Any) -> str:
        if v is None or v == "" or str(v).strip() == "-":
            return "-"
        if isinstance(v, float):
            if 0 < v <= 1.0:
                return f"{v * 100:.1f}%"
            if v.is_integer():
                return f"{int(v):,}"
            return f"{v:,.1f}"
        if isinstance(v, int):
            return f"{v:,}"
        return _strip_emoji(str(v).strip())

    # 1. Read Hằng's BẢNG THEO DÕI MỤC TIÊU (Plan rows 5..15, Actual rows if present in 'báo cáo tháng {m}')
    if hang_file.exists():
        wb = openpyxl.load_workbook(hang_file, data_only=True, read_only=True)
        try:
            monthly_actual_map: Dict[str, str] = {}
            target_sheet = None
            for sh in wb.sheetnames:
                if sh.strip().lower() == f"báo cáo tháng {month}":
                    target_sheet = sh
                    break
            if target_sheet:
                ws_m = wb[target_sheet]
                for row in ws_m.iter_rows(values_only=True):
                    lbl = _strip_emoji(row[0] or "")
                    if not lbl or lbl.lower() in ("dự kiến", "báo cáo mục tiêu"):
                        continue
                    # Column layout in báo cáo tháng 10: A=Metric, E=Target, I=Label, M=Actual
                    plan_val = row[4] if len(row) > 4 else None
                    act_val = row[12] if len(row) > 12 else (row[8] if len(row) > 8 else None)
                    kpis.append(
                        {
                            "source": f"Hằng ({target_sheet})",
                            "metric": lbl,
                            "target": _fmt_metric(plan_val),
                            "actual": _fmt_metric(act_val),
                        }
                    )
                    monthly_actual_map[lbl.lower()] = _fmt_metric(act_val)

            if not kpis and "BẢNG THEO DÕI MỤC TIÊU" in wb.sheetnames:
                ws_t = wb["BẢNG THEO DÕI MỤC TIÊU"]
                rows = list(ws_t.iter_rows(values_only=True))
                # Row 32 header for SỐ ĐĂNG KÍ HÀNG THÁNG (col B=T1..col K=T10..col M=T12)
                for r in rows[32:45]:
                    if not r or not r[0]:
                        continue
                    lbl = _strip_emoji(r[0])
                    if lbl.startswith("TỔNG") or lbl.startswith("TỈ LỆ"):
                        break
                    val = r[month] if len(r) > month else None
                    kpis.append(
                        {
                            "source": "Kế hoạch năm 2026",
                            "metric": lbl,
                            "target": _fmt_metric(val),
                            "actual": "-",
                        }
                    )
        finally:
            wb.close()

    # 2. Check Linh's Tổng quan báo cáo for the requested month
    if linh_file.exists():
        wb_l = openpyxl.load_workbook(linh_file, data_only=True, read_only=True)
        try:
            if "Tổng quan báo cáo" in wb_l.sheetnames:
                ws_o = wb_l["Tổng quan báo cáo"]
                in_month = False
                for r in ws_o.iter_rows(values_only=True):
                    c0 = _strip_emoji(r[0] or "")
                    if c0.lower().startswith("báo cáo mục tiêu tháng"):
                        in_month = f"tháng {month}" in c0.lower()
                        continue
                    if not in_month:
                        continue
                    if c0.lower().startswith("dự kiến") or c0.lower().startswith("phản hồi") or not c0:
                        continue
                    if any(k in c0.lower() for k in ("tiktok", "youtube", "facebook", "zalo", "website", "view", "clip", "bài content")):
                        kpis.append(
                            {
                                "source": f"Linh (Tháng {month})",
                                "metric": c0,
                                "target": _fmt_metric(r[4] if len(r) > 4 else None),
                                "actual": _fmt_metric(r[12] if len(r) > 12 else (r[8] if len(r) > 8 else None)),
                            }
                        )
        finally:
            wb_l.close()

    return kpis


def run_marketing_channels(
    month: int = 11,
    year: int = 2026,
    on_progress: Optional[Callable[[str], None]] = None,
) -> Dict[str, Any]:
    def prog(msg: str):
        if on_progress:
            on_progress(msg)

    m = max(1, min(12, int(month or datetime.now(VN_TZ).month)))
    y = max(2024, min(2030, int(year or datetime.now(VN_TZ).year)))
    last_day = calendar.monthrange(y, m)[1]
    from_str = f"01/{m:02d}/{y}"
    to_str = f"{last_day:02d}/{m:02d}/{y}"

    prog(f"Đang gọi Meta Graph API (Facebook T{m:02d}/{y})...")
    meta_live = _fetch_meta_live(m, y)

    prog(f"Đang quét Contact CMS theo kênh tháng {m:02d}/{y}...")
    funnel_data = _fetch_l0_l1_dataset(from_str, to_str, force_refresh=False, on_progress=prog)
    contacts = funnel_data["contacts"]
    client = funnel_data["client"]

    # CMS Status snapshot (L0..L5 all-time on CMS)
    cms_snapshot: List[Dict[str, Any]] = []
    try:
        r_st = client.session.get(f"{client.base_url}/customer/GetMarketingStatus", timeout=15)
        if r_st.status_code == 200:
            cms_snapshot = r_st.json() or []
    except Exception:
        pass

    # CMS ZaloMarketing total
    zalo_cms_total = 0
    try:
        r_zm = client.session.post(
            f"{client.base_url}/ZaloMarketing/Search",
            data={"page": 1, "pagesize": 1, "keyword": "", "userId": "", "status": -1, "fromDate": "", "toDate": ""},
            timeout=15,
        )
        if r_zm.status_code == 200:
            zalo_cms_total = int((r_zm.json() or {}).get("totalRecord") or 0)
    except Exception:
        pass

    # Aggregate L0 / L1 / L2 by channel for selected month
    ch_stats: Dict[str, Dict[str, Any]] = defaultdict(lambda: {"l0": 0, "l1": 0, "l2": 0, "days": []})
    for c in contacts:
        ch = c["channel"]
        ch_stats[ch]["l0"] += 1
        if c["is_l1"]:
            ch_stats[ch]["l1"] += 1
            if c["days_to_l1"] is not None:
                ch_stats[ch]["days"].append(c["days_to_l1"])
        if c["is_l2"]:
            ch_stats[ch]["l2"] += 1

    prog("Đang đọc chỉ số TikTok/Zalo/YouTube từ Excel Marketing 2026...")
    excel_kpis = _read_marketing_excel_kpis(m)

    # Check TikTok token hint from .env
    env_vars = _load_env_file(AI_AGENT2_ENV)
    has_tiktok_token = bool(env_vars.get("TIKTOK_CONTENT_ACCESS_TOKEN"))
    has_zalo_token = bool(env_vars.get("ZALO_OA_ACCESS_TOKEN"))

    ordered_channels = [
        "Facebook",
        "Zalo",
        "TikTok",
        "YouTube",
        "Google / Map",
        "Hotline",
        "Webinar / Sự kiện",
        "Chưa gắn nguồn",
    ]
    # Add any unexpected channels
    for k in ch_stats:
        if k not in ordered_channels:
            ordered_channels.append(k)

    channel_rows: List[Dict[str, Any]] = []
    for ch in ordered_channels:
        st = ch_stats.get(ch) or {"l0": 0, "l1": 0, "l2": 0, "days": []}
        if ch not in ("Facebook", "Zalo", "TikTok", "YouTube") and st["l0"] == 0:
            continue
        l0 = st["l0"]
        l1 = st["l1"]
        l2 = st["l2"]
        conv_pct = round(l1 / l0 * 100.0, 1) if l0 > 0 else 0.0
        avg_days = round(sum(st["days"]) / len(st["days"]), 2) if st["days"] else None

        if ch == "Facebook":
            src_mode = "Meta Graph API (Live) + CMS" if meta_live.get("ok") else "CMS + Excel (Meta lỗi)"
            if meta_live.get("ok"):
                plat_note = (
                    f"{meta_live['followers']:,} followers | "
                    f"{meta_live['page_views']:,} views | "
                    f"{meta_live['engagements']:,} tương tác"
                )
            else:
                plat_note = meta_live.get("error") or "Chưa lấy được Meta Graph API"
        elif ch == "Zalo":
            src_mode = "Zalo OA API + CMS" if has_zalo_token else "CMS ZaloMarketing + Excel (Chưa có Zalo OA API)"
            plat_note = f"{zalo_cms_total:,} tài khoản trên /ZaloMarketing"
        elif ch == "TikTok":
            src_mode = "CMS + Báo cáo Excel (Token TikTok cần làm mới)" if has_tiktok_token else "CMS + Báo cáo Excel"
            tt_kpi = next((x["actual"] for x in excel_kpis if "tiktok" in x["metric"].lower() and x["actual"] != "-"), "")
            plat_note = f"Báo cáo Excel T{m:02d}: {tt_kpi}" if tt_kpi else "Theo dõi qua Excel + nguồn CMS"
        elif ch == "YouTube":
            src_mode = "CMS + Báo cáo Excel"
            yt_kpi = next((x["actual"] for x in excel_kpis if "youtube" in x["metric"].lower() and x["actual"] != "-"), "")
            plat_note = f"Báo cáo Excel T{m:02d}: {yt_kpi}" if yt_kpi else "Theo dõi qua Excel + nguồn CMS"
        else:
            src_mode = "CMS trực tiếp"
            plat_note = "Ghi nhận trên module Contact CMS"

        channel_rows.append(
            {
                "channel": ch,
                "data_source": src_mode,
                "l0_count": l0,
                "l1_count": l1,
                "conv_rate_pct": conv_pct,
                "l2_count": l2,
                "avg_days_to_l1": avg_days,
                "platform_summary": plat_note,
            }
        )

    total_l0 = len(contacts)
    total_l1 = sum(1 for c in contacts if c["is_l1"])
    total_l2 = sum(1 for c in contacts if c["is_l2"])
    overall_conv = round(total_l1 / total_l0 * 100.0, 1) if total_l0 else 0.0

    DOWNLOADS_DIR.mkdir(parents=True, exist_ok=True)
    ts_str = datetime.now(VN_TZ).strftime("%Y%m%d_%H%M%S")
    csv_name = f"marketing_channels_T{m:02d}_{y}_{ts_str}.csv"
    csv_path = DOWNLOADS_DIR / csv_name
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Kenh", "Nguon_Du_Lieu", "L0_CMS", "Chot_L1", "Ty_Le_L0_L1_Pct", "Don_L2", "TB_Ngay_Chot", "Chi_So_Nen_Tang"])
        for row in channel_rows:
            w.writerow([
                row["channel"],
                row["data_source"],
                row["l0_count"],
                row["l1_count"],
                row["conv_rate_pct"],
                row["l2_count"],
                row["avg_days_to_l1"] if row["avg_days_to_l1"] is not None else "-",
                row["platform_summary"],
            ])

    fb_desc = (
        f"FB {meta_live['followers']:,} followers ({meta_live['engagements']:,} tương tác)"
        if meta_live.get("ok")
        else "FB Meta API cần kiểm tra token"
    )
    summary = (
        f"Hiệu quả kênh T{m:02d}/{y}: {fb_desc} | "
        f"Zalo CMS: {zalo_cms_total} | Contact L0 trong tháng: {total_l0} (chốt L1: {total_l1}, {overall_conv}%)"
    )

    return {
        "month": m,
        "year": y,
        "from_date": from_str,
        "to_date": to_str,
        "meta_live": meta_live,
        "zalo_cms_total": zalo_cms_total,
        "cms_status_snapshot": cms_snapshot,
        "total_l0": total_l0,
        "total_l1": total_l1,
        "total_l2": total_l2,
        "overall_conv_pct": overall_conv,
        "channels": channel_rows,
        "excel_kpis": excel_kpis,
        "csv_file": csv_name,
        "summary": summary,
    }


# ---------------------------------------------------------------------------
# 2. PHEU CONTACT L0 -> L1
# ---------------------------------------------------------------------------

def run_marketing_funnel(
    from_date: str = "",
    to_date: str = "",
    channel_filter: str = "ALL",
    sale_filter: str = "",
    force_refresh: bool = False,
    on_progress: Optional[Callable[[str], None]] = None,
) -> Dict[str, Any]:
    now_vn = datetime.now(VN_TZ)
    fd = from_date.strip() or (now_vn - timedelta(days=90)).strftime("%d/%m/%Y")
    td = to_date.strip() or now_vn.strftime("%d/%m/%Y")

    dataset = _fetch_l0_l1_dataset(fd, td, force_refresh=force_refresh, on_progress=on_progress)
    all_contacts = dataset["contacts"]

    ch_clean = (channel_filter or "ALL").strip()
    sale_q = (sale_filter or "").strip().lower()

    filtered: List[Dict[str, Any]] = []
    for c in all_contacts:
        if ch_clean and ch_clean.upper() != "ALL" and c["channel"].lower() != ch_clean.lower():
            continue
        if sale_q and sale_q not in c["sale_name"].lower():
            continue
        filtered.append(c)

    total_l0 = len(filtered)
    l1_list = [c for c in filtered if c["is_l1"]]
    l2_list = [c for c in filtered if c["is_l2"]]
    total_l1 = len(l1_list)
    total_l2 = len(l2_list)

    conv_l0_l1 = round(total_l1 / total_l0 * 100.0, 1) if total_l0 else 0.0
    conv_l0_l2 = round(total_l2 / total_l0 * 100.0, 1) if total_l0 else 0.0
    unassigned_l0 = sum(1 for c in filtered if c["sale_name"] == "Chưa phân Sale")

    days_vals = [c["days_to_l1"] for c in l1_list if c["days_to_l1"] is not None]
    avg_days = round(sum(days_vals) / len(days_vals), 2) if days_vals else None
    median_days = round(float(statistics.median(days_vals)), 2) if days_vals else None
    min_days = min(days_vals) if days_vals else None
    max_days = max(days_vals) if days_vals else None

    # Channel breakdown
    ch_map: Dict[str, Dict[str, Any]] = defaultdict(lambda: {"l0": 0, "l1": 0, "l2": 0, "days": []})
    for c in filtered:
        st = ch_map[c["channel"]]
        st["l0"] += 1
        if c["is_l1"]:
            st["l1"] += 1
            if c["days_to_l1"] is not None:
                st["days"].append(c["days_to_l1"])
        if c["is_l2"]:
            st["l2"] += 1

    by_channel: List[Dict[str, Any]] = []
    for ch_name, st in sorted(ch_map.items(), key=lambda kv: (-kv[1]["l0"], -kv[1]["l1"])):
        by_channel.append(
            {
                "channel": ch_name,
                "l0": st["l0"],
                "l1": st["l1"],
                "conv_pct": round(st["l1"] / st["l0"] * 100.0, 1) if st["l0"] else 0.0,
                "l2": st["l2"],
                "avg_days": round(sum(st["days"]) / len(st["days"]), 2) if st["days"] else None,
            }
        )

    # Sort contacts: L1 converted first (newest L1 first), then L0 pending (newest L0 first)
    sorted_contacts = sorted(
        filtered,
        key=lambda x: (1 if x["is_l1"] else 0, x["l1_ts"] if x["is_l1"] else x["l0_ts"]),
        reverse=True,
    )

    DOWNLOADS_DIR.mkdir(parents=True, exist_ok=True)
    ts_str = datetime.now(VN_TZ).strftime("%Y%m%d_%H%M%S")
    csv_name = f"marketing_funnel_L0_L1_{ts_str}.csv"
    csv_path = DOWNLOADS_DIR / csv_name
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "STT", "Raw_ID", "Ma_KH", "Ten_Khach_Hang", "SDT", "Kenh", "Nguon_Chi_Tiet",
            "Sale_Phu_Trach", "MKT_Tao", "Ngay_L0", "Da_Chuyen_L1", "Ngay_L1",
            "So_Ngay_Chuyen_L0_L1", "So_Gio_Chuyen", "Trang_Thai_CMS", "So_Don_L2",
        ])
        for idx, c in enumerate(sorted_contacts, 1):
            w.writerow([
                idx, c["raw_id"], c["customer_code"] or "-", c["full_name"], c["phone"],
                c["channel"], c["source_name"], c["sale_name"], c["mkt_name"], c["l0_date"],
                "Đã L1" if c["is_l1"] else "Chưa L1", c["l1_date"],
                c["days_to_l1"] if c["days_to_l1"] is not None else "-",
                c["hours_to_l1"] if c["hours_to_l1"] is not None else "-",
                c["cms_status_label"], c["sum_orders"],
            ])

    avg_txt = f"{avg_days} ngày" if avg_days is not None else "-"
    summary = (
        f"Phễu L0 -> L1 ({dataset['from_date']} - {dataset['to_date']}): "
        f"{total_l0} contact L0 -> {total_l1} chuyển L1 ({conv_l0_l1}%) | "
        f"TB chuyển đổi: {avg_txt} | Đã có đơn L2: {total_l2}"
    )

    return {
        "from_date": dataset["from_date"],
        "to_date": dataset["to_date"],
        "channel_filter": ch_clean,
        "sale_filter": sale_filter,
        "total_l0": total_l0,
        "total_l1": total_l1,
        "total_l2": total_l2,
        "conv_l0_l1_pct": conv_l0_l1,
        "conv_l0_l2_pct": conv_l0_l2,
        "unassigned_l0": unassigned_l0,
        "avg_days_to_l1": avg_days,
        "median_days_to_l1": median_days,
        "min_days_to_l1": min_days,
        "max_days_to_l1": max_days,
        "by_channel": by_channel,
        "contacts": sorted_contacts[:300],
        "contacts_shown": min(300, len(sorted_contacts)),
        "csv_file": csv_name,
        "summary": summary,
    }


# ---------------------------------------------------------------------------
# 3. XEP HANG SALE CHOT TU L0
# ---------------------------------------------------------------------------

def run_marketing_sale_ranking(
    from_date: str = "",
    to_date: str = "",
    min_l0: int = 1,
    force_refresh: bool = False,
    on_progress: Optional[Callable[[str], None]] = None,
) -> Dict[str, Any]:
    now_vn = datetime.now(VN_TZ)
    fd = from_date.strip() or (now_vn - timedelta(days=90)).strftime("%d/%m/%Y")
    td = to_date.strip() or now_vn.strftime("%d/%m/%Y")
    min_l0_clean = max(1, int(min_l0 or 1))

    dataset = _fetch_l0_l1_dataset(fd, td, force_refresh=force_refresh, on_progress=on_progress)
    contacts = dataset["contacts"]

    groups: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for c in contacts:
        groups[c["sale_name"]].append(c)

    assigned_rows: List[Dict[str, Any]] = []
    unassigned_row: Optional[Dict[str, Any]] = None

    for sale_name, items in groups.items():
        l0_count = len(items)
        if sale_name != "Chưa phân Sale" and l0_count < min_l0_clean:
            continue
        l1_items = [x for x in items if x["is_l1"]]
        l2_items = [x for x in items if x["is_l2"]]
        l1_count = len(l1_items)
        l2_count = len(l2_items)
        sum_orders = sum(int(x.get("sum_orders") or 0) for x in items)

        days = [x["days_to_l1"] for x in l1_items if x["days_to_l1"] is not None]
        avg_days = round(sum(days) / len(days), 2) if days else None
        median_days = round(float(statistics.median(days)), 2) if days else None
        fastest_days = min(days) if days else None

        ch_counter = Counter(x["channel"] for x in (l1_items or items))
        top_channel = ch_counter.most_common(1)[0][0] if ch_counter else "-"
        l1_codes = [x["customer_code"] for x in l1_items if x.get("customer_code")]

        row = {
            "sale_name": sale_name,
            "l0_count": l0_count,
            "l1_count": l1_count,
            "l2_count": l2_count,
            "sum_orders": sum_orders,
            "conv_l0_l1_pct": round(l1_count / l0_count * 100.0, 1) if l0_count else 0.0,
            "conv_l0_l2_pct": round(l2_count / l0_count * 100.0, 1) if l0_count else 0.0,
            "avg_days_to_l1": avg_days,
            "median_days_to_l1": median_days,
            "fastest_days_to_l1": fastest_days,
            "top_channel": top_channel,
            "l1_codes": ", ".join(l1_codes[:8]) + (f" (+{len(l1_codes) - 8})" if len(l1_codes) > 8 else ""),
        }
        if sale_name == "Chưa phân Sale":
            unassigned_row = row
        else:
            assigned_rows.append(row)

    assigned_rows.sort(
        key=lambda r: (
            -r["conv_l0_l1_pct"],
            -r["l1_count"],
            -r["l2_count"],
            r["avg_days_to_l1"] if r["avg_days_to_l1"] is not None else 9999.0,
        )
    )
    for idx, r in enumerate(assigned_rows, 1):
        r["rank"] = idx

    rows = list(assigned_rows)
    if unassigned_row:
        unassigned_row["rank"] = "-"
        rows.append(unassigned_row)

    best_sale = next((r for r in assigned_rows if r["l1_count"] > 0), None)
    speed_candidates = [r for r in assigned_rows if r["l1_count"] > 0 and r["avg_days_to_l1"] is not None]
    fastest_sale = (
        min(speed_candidates, key=lambda r: (r["avg_days_to_l1"], -r["l1_count"]))
        if speed_candidates
        else None
    )

    total_l0 = len(contacts)
    total_l1 = sum(1 for c in contacts if c["is_l1"])
    overall_conv = round(total_l1 / total_l0 * 100.0, 1) if total_l0 else 0.0
    all_days = [c["days_to_l1"] for c in contacts if c["is_l1"] and c["days_to_l1"] is not None]
    overall_avg_days = round(sum(all_days) / len(all_days), 2) if all_days else None

    DOWNLOADS_DIR.mkdir(parents=True, exist_ok=True)
    ts_str = datetime.now(VN_TZ).strftime("%Y%m%d_%H%M%S")
    csv_name = f"marketing_sale_ranking_{ts_str}.csv"
    csv_path = DOWNLOADS_DIR / csv_name
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "Hang", "Nhan_Vien_Sale", "L0_Nhan", "Chot_L1", "Ty_Le_Chot_L0_L1_Pct",
            "TB_Ngay_Chot_L1", "Trung_Vi_Ngay", "Nhanh_Nhat_Ngay", "Len_Don_L2",
            "Ty_Le_L0_L2_Pct", "Tong_Don", "Kenh_Chinh", "Ma_KH_L1",
        ])
        for r in rows:
            w.writerow([
                r["rank"], r["sale_name"], r["l0_count"], r["l1_count"], r["conv_l0_l1_pct"],
                r["avg_days_to_l1"] if r["avg_days_to_l1"] is not None else "-",
                r["median_days_to_l1"] if r["median_days_to_l1"] is not None else "-",
                r["fastest_days_to_l1"] if r["fastest_days_to_l1"] is not None else "-",
                r["l2_count"], r["conv_l0_l2_pct"], r["sum_orders"], r["top_channel"], r["l1_codes"] or "-",
            ])

    best_txt = (
        f"Top 1: {best_sale['sale_name']} ({best_sale['conv_l0_l1_pct']}%, {best_sale['l1_count']}/{best_sale['l0_count']} L0)"
        if best_sale
        else "Chưa có Sale chốt L1 trong kỳ"
    )
    summary = (
        f"Xếp hạng Sale từ L0 ({dataset['from_date']} - {dataset['to_date']}): "
        f"{best_txt} | Toàn đội: {total_l1}/{total_l0} L0 ({overall_conv}%)"
    )

    return {
        "from_date": dataset["from_date"],
        "to_date": dataset["to_date"],
        "min_l0": min_l0_clean,
        "total_l0": total_l0,
        "total_l1": total_l1,
        "overall_conv_pct": overall_conv,
        "overall_avg_days": overall_avg_days,
        "best_sale": best_sale,
        "fastest_sale": fastest_sale,
        "rows": rows,
        "csv_file": csv_name,
        "summary": summary,
    }


# ---------------------------------------------------------------------------
# 4. KPI & DANH GIA P3 MARKETING (Hang, Linh, Huong)
# ---------------------------------------------------------------------------

def _parse_p3_sheet(ws) -> Dict[str, Any]:
    rows = list(ws.iter_rows(values_only=True))
    if len(rows) < 10:
        return {"months": {}, "criteria": []}

    hdr = rows[3]  # Row 4 (1-based)
    month_cols: Dict[int, Dict[str, int]] = {}
    for col_idx, cell in enumerate(hdr):
        txt = _strip_emoji(cell or "").replace("\n", " ")
        m_sl = re.search(r"SL\s*VP\s*T(\d+)", txt, re.IGNORECASE)
        m_pt = re.search(r"Điểm\s*trừ\s*T(\d+)", txt, re.IGNORECASE)
        if m_sl:
            m_num = int(m_sl.group(1))
            month_cols.setdefault(m_num, {})["sl_col"] = col_idx
        elif m_pt:
            m_num = int(m_pt.group(1))
            month_cols.setdefault(m_num, {})["pts_col"] = col_idx

    summary_rows: Dict[str, Any] = {}
    items: List[Dict[str, Any]] = []
    cur_group = ""

    for r in rows[4:]:
        c0 = r[0] if len(r) > 0 else None
        c0_txt = _strip_emoji(c0 or "").upper()
        if any(k in c0_txt for k in ("TỔNG ĐIỂM TRỪ", "TỔNG ĐIỂM CỘNG", "ĐIỂM CUỐI CÙNG", "HOÀN THÀNH KPI", "XẾP LOẠI")):
            summary_rows[c0_txt] = r
            continue

        if isinstance(c0, (int, float)) and not isinstance(c0, bool):
            grp = _strip_emoji(r[1] if len(r) > 1 and r[1] else "").replace("\n", " ")
            if grp:
                cur_group = grp
            crit = _strip_emoji(r[2] if len(r) > 2 else "")
            desc = _strip_emoji(r[3] if len(r) > 3 else "")
            pts_per = _strip_emoji(r[4] if len(r) > 4 else "")
            if not crit:
                continue
            per_month: Dict[int, Dict[str, float]] = {}
            for m_num, cols in month_cols.items():
                sl_v = _safe_float(r[cols["sl_col"]] if "sl_col" in cols and cols["sl_col"] < len(r) else 0.0)
                pt_v = _safe_float(r[cols["pts_col"]] if "pts_col" in cols and cols["pts_col"] < len(r) else 0.0)
                if sl_v != 0 or pt_v != 0:
                    per_month[m_num] = {"sl": sl_v, "pts": pt_v}
            items.append(
                {
                    "stt": int(c0),
                    "group": cur_group,
                    "criterion": crit,
                    "condition": desc,
                    "unit_pts": pts_per,
                    "by_month": per_month,
                }
            )

    def _find_sum_val(prefix: str, col_idx: int) -> Any:
        for k, row_tuple in summary_rows.items():
            if prefix in k:
                return row_tuple[col_idx] if col_idx < len(row_tuple) else None
        return None

    months_data: Dict[int, Dict[str, Any]] = {}
    for m_num, cols in sorted(month_cols.items()):
        pt_col = cols.get("pts_col")
        if pt_col is None:
            continue

        m_items = []
        calc_deduct = 0.0
        calc_bonus = 0.0
        for it in items:
            mv = it["by_month"].get(m_num)
            if mv:
                m_items.append(
                    {
                        "stt": it["stt"],
                        "group": it["group"],
                        "criterion": it["criterion"],
                        "unit_pts": it["unit_pts"],
                        "sl": mv["sl"],
                        "pts": mv["pts"],
                    }
                )
                if mv["pts"] < 0:
                    calc_deduct += mv["pts"]
                elif mv["pts"] > 0:
                    calc_bonus += mv["pts"]

        raw_ded = _find_sum_val("TỔNG ĐIỂM TRỪ", pt_col)
        raw_bon = _find_sum_val("TỔNG ĐIỂM CỘNG", pt_col)
        raw_fin = _find_sum_val("ĐIỂM CUỐI CÙNG", pt_col)
        raw_kpi = _find_sum_val("HOÀN THÀNH KPI", pt_col)
        raw_grd = _find_sum_val("XẾP LOẠI", pt_col)

        ded = _safe_float(raw_ded, default=calc_deduct) if raw_ded is not None else calc_deduct
        bon = _safe_float(raw_bon, default=calc_bonus) if raw_bon is not None else calc_bonus
        fin = _safe_float(raw_fin, default=100.0 + ded + bon) if raw_fin is not None else (100.0 + ded + bon)
        kpi_raw = _safe_float(raw_kpi, default=0.0) if raw_kpi is not None else 0.0
        kpi_pct = round(kpi_raw * 100.0, 1) if kpi_raw <= 2.0 else round(kpi_raw, 1)
        grade = _strip_emoji(raw_grd or "")

        has_activity = bool(ded != 0 or bon != 0 or len(m_items) > 0)
        months_data[m_num] = {
            "total_deduct": round(ded, 1),
            "total_bonus": round(bon, 1),
            "final_score": round(fin, 1),
            "kpi_pct": kpi_pct,
            "grade": grade or ("XUẤT SẮC" if fin >= 90 else "TỐT" if fin >= 80 else "ĐẠT" if fin >= 70 else "KÉM"),
            "is_scored": has_activity,
            "items": m_items,
            "violation_count": sum(1 for x in m_items if x["pts"] < 0),
            "bonus_count": sum(1 for x in m_items if x["pts"] > 0),
        }

    return {"months": months_data}


def run_marketing_p3(
    month: int = 10,
    on_progress: Optional[Callable[[str], None]] = None,
) -> Dict[str, Any]:
    def prog(msg: str):
        if on_progress:
            on_progress(msg)

    m_sel = max(6, min(12, int(month or 10)))

    staff_specs = [
        {
            "key": "hang",
            "name": "Trần Minh Hằng",
            "role": "Lead / Deputy Marketing",
            "file": MKT_2026_DIR / "BÁO CÁO MKT 2026 - Hằng.xlsx",
            "sheets": ["Lead - P3", "Hằng-P3 (mới)"],
        },
        {
            "key": "linh",
            "name": "Trần Thị Khánh Linh",
            "role": "Content & Video (PTNC)",
            "file": MKT_2026_DIR / "BÁO CÁO MKT 2026 - Linh.xlsx",
            "sheets": ["Content - P3", "Linh-P3 (mới)"],
        },
        {
            "key": "huong",
            "name": "Đỗ Thiên Hương",
            "role": "Design (Full-time)",
            "file": MKT_2026_DIR / "BÁO CÁO MKT 2026 - Hương.xlsx",
            "sheets": ["Design - P3"],
        },
    ]

    prog("Đang đọc bảng điểm P3 từ OneDrive Phòng Marketing (Hằng, Linh, Hương)...")
    staff_summary: List[Dict[str, Any]] = []
    monthly_matrix: List[Dict[str, Any]] = []

    for spec in staff_specs:
        fp = spec["file"]
        if not fp.exists():
            raise FileNotFoundError(f"Không tìm thấy file P3 OneDrive: {fp}")

        wb = openpyxl.load_workbook(fp, data_only=True, read_only=True)
        parsed_sheets: Dict[str, Dict[str, Any]] = {}
        try:
            for sh in spec["sheets"]:
                if sh in wb.sheetnames:
                    parsed_sheets[sh] = _parse_p3_sheet(wb[sh])
        finally:
            wb.close()

        # Pick best sheet per month T6..T12 (preferring sheets that have actual scored activity)
        resolved_by_month: Dict[int, Dict[str, Any]] = {}
        for mm in range(6, 13):
            chosen_sh = ""
            chosen_data: Optional[Dict[str, Any]] = None
            for sh in spec["sheets"]:
                pdata = parsed_sheets.get(sh)
                if not pdata:
                    continue
                md = pdata["months"].get(mm)
                if md and md["is_scored"]:
                    chosen_sh = sh
                    chosen_data = md
                    break
            if chosen_data is None:
                for sh in spec["sheets"]:
                    pdata = parsed_sheets.get(sh)
                    if pdata and mm in pdata["months"]:
                        chosen_sh = sh
                        chosen_data = pdata["months"][mm]
                        break
            if chosen_data is not None:
                resolved_by_month[mm] = {"sheet": chosen_sh, **chosen_data}

        sel_data = resolved_by_month.get(m_sel) or {
            "sheet": "-",
            "total_deduct": 0.0,
            "total_bonus": 0.0,
            "final_score": 0.0,
            "kpi_pct": 0.0,
            "grade": "Chưa có sheet",
            "is_scored": False,
            "items": [],
            "violation_count": 0,
            "bonus_count": 0,
        }

        staff_summary.append(
            {
                "key": spec["key"],
                "name": spec["name"],
                "role": spec["role"],
                "file_name": fp.name,
                "sheet_used": sel_data["sheet"],
                "is_scored": sel_data["is_scored"],
                "total_deduct": sel_data["total_deduct"],
                "total_bonus": sel_data["total_bonus"],
                "final_score": sel_data["final_score"],
                "kpi_pct": sel_data["kpi_pct"],
                "grade": sel_data["grade"] if sel_data["is_scored"] else f"Chưa chấm ({sel_data['final_score']} mặc định)",
                "violation_count": sel_data["violation_count"],
                "bonus_count": sel_data["bonus_count"],
                "items": sel_data["items"],
            }
        )

        matrix_row = {"name": spec["name"], "role": spec["role"], "months": {}}
        for mm in range(6, 13):
            md = resolved_by_month.get(mm)
            matrix_row["months"][str(mm)] = (
                {
                    "sheet": md["sheet"],
                    "score": md["final_score"],
                    "grade": md["grade"],
                    "is_scored": md["is_scored"],
                    "deduct": md["total_deduct"],
                    "bonus": md["total_bonus"],
                }
                if md
                else None
            )
        monthly_matrix.append(matrix_row)

    DOWNLOADS_DIR.mkdir(parents=True, exist_ok=True)
    ts_str = datetime.now(VN_TZ).strftime("%Y%m%d_%H%M%S")
    csv_name = f"marketing_p3_T{m_sel:02d}_2026_{ts_str}.csv"
    csv_path = DOWNLOADS_DIR / csv_name
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Thang", "Nhan_Su", "Vi_Tri", "Sheet_Nguon", "Da_Cham", "Tong_Tru", "Tong_Cong", "Diem_Cuoi", "KPI_Pct", "Xep_Loai"])
        for s in staff_summary:
            w.writerow([
                f"T{m_sel}/2026",
                s["name"],
                s["role"],
                s["sheet_used"],
                "Đã chấm" if s["is_scored"] else "Chưa chấm",
                s["total_deduct"],
                s["total_bonus"],
                s["final_score"],
                s["kpi_pct"],
                s["grade"],
            ])

    parts = [
        f"{s['name'].split()[-1]}: {s['final_score']}đ ({s['grade']})"
        for s in staff_summary
    ]
    summary = f"Đánh giá P3 Marketing T{m_sel:02d}/2026: " + " | ".join(parts)

    return {
        "month": m_sel,
        "staff_summary": staff_summary,
        "monthly_matrix": monthly_matrix,
        "csv_file": csv_name,
        "summary": summary,
    }
