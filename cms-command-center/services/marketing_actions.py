"""Direct Python engines for Chặng 3 (Marketing): Live Channels, L0->L1 Funnel, Sale Ranking & Auto-Scored P3 Marketing."""

from __future__ import annotations

import calendar
import csv
import io
import json
import re
import statistics
import sys
import threading
import time
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

import openpyxl
import requests

VN_TZ = timezone(timedelta(hours=7))
BASE_DIR = Path(__file__).resolve().parent.parent
AI_AGENT2_ENV = Path(r"D:\AI AGENT THUY\AI Agent 2\.env")
AI_AGENT2_CLAUDE_ENV = Path(r"D:\AI AGENT THUY\AI Agent 2 - claude\.env")
MKT_2026_DIR = Path(
    r"C:\Users\thuyn\OneDrive - EUREKA TRADE AND IMPORT EXPORT COMPANY LIMITED\Phòng Marketing - Eureka - Marketing - Eureka\1. Báo cáo Marketing\BÁO CÁO 2026"
)
DOWNLOADS_DIR = Path.home() / "Downloads"
EXPORTS_ROOT = DOWNLOADS_DIR / "cms_erk_exports"
META_GRAPH_URL = "https://graph.facebook.com/v19.0"

GSHEET_TIKTOK_ID = "12xJjnXpfaRXUaz6tHmd8YKkBw-_iHnHDFEf7PU1PfuM"
GSHEET_YOUTUBE_ID = "1FgZBHSItUXO1MgvZdmwos3JWfmHifW1ptjjB0V3xAFg"
GSHEET_FACEBOOK_ID = "1qPSqVVC-xyp-8i4lMRRetLnfpdumvxrmr9q7TmCNzVE"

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

_SOCIAL_LOCK = threading.Lock()
_SOCIAL_CACHE: Dict[Tuple[str, int, int], Dict[str, Any]] = {}
_SOCIAL_TTL_SEC = 180.0

_CMS_BIZ_LOCK = threading.Lock()
_CMS_BIZ_CACHE: Dict[Tuple[int, int], Dict[str, Any]] = {}
_CMS_BIZ_TTL_SEC = 180.0

_OFFICE_MAP_LOCK = threading.Lock()
_OFFICE_MAP_CACHE: Dict[str, Any] = {"ts": 0.0, "data": {}}
_OFFICE_MAP_TTL_SEC = 600.0

_CARE_RET_LOCK = threading.Lock()
_CARE_RET_CACHE: Dict[Tuple[int, int], Dict[str, Any]] = {}
_CARE_RET_TTL_SEC = 180.0


def _normalize_pkd_label(office_name: str) -> str:
    low = (office_name or "").strip().lower()
    if not low:
        return "Khác"
    if re.search(r"(kinh\s*doanh|pkd)[\s\-_]*0?1\b", low):
        return "PKD 1"
    if re.search(r"(kinh\s*doanh|pkd)[\s\-_]*0?2\b", low):
        return "PKD 2"
    if re.search(r"(kinh\s*doanh|pkd)[\s\-_]*0?3\b", low):
        return "PKD 3"
    return "Khác"


def get_cms_user_office_map(force_refresh: bool = False) -> Dict[str, str]:
    """Return lowercase fullName -> PKD label ('PKD 1' | 'PKD 2' | 'PKD 3' | 'Khác')."""
    if not force_refresh:
        with _OFFICE_MAP_LOCK:
            if _OFFICE_MAP_CACHE["data"] and (time.time() - _OFFICE_MAP_CACHE["ts"] < _OFFICE_MAP_TTL_SEC):
                return dict(_OFFICE_MAP_CACHE["data"])

    mapping: Dict[str, str] = {}
    default_flags: Dict[str, bool] = {}
    try:
        client = _get_cms_client()
        resp = client.session.get(f"{client.base_url}/customer/viewcustomer", timeout=25)
        if resp.status_code == 200 and resp.text:
            m = re.search(r"listUser\s*=\s*(\[\{.*?\}\]);", resp.text, flags=re.S)
            if m:
                users = json.loads(m.group(1))
                for u in users:
                    if not isinstance(u, dict):
                        continue
                    fname = _strip_emoji(u.get("fullName") or "").strip().lower()
                    if not fname:
                        continue
                    pkd = _normalize_pkd_label(str(u.get("officeName") or ""))
                    is_def = bool(u.get("isDefault"))
                    if fname not in mapping or (is_def and not default_flags.get(fname, False)):
                        mapping[fname] = pkd
                        default_flags[fname] = is_def
    except Exception:
        pass

    if mapping:
        with _OFFICE_MAP_LOCK:
            _OFFICE_MAP_CACHE["ts"] = time.time()
            _OFFICE_MAP_CACHE["data"] = dict(mapping)
    return mapping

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
    s = str(val).strip().replace(" ", "")
    if not s or s in ("-", "--") or s.startswith("#"):
        return default
    # Handle Vietnamese formatted numbers like "336.225" vs "679,0" vs "1,234.5"
    if "," in s and "." in s:
        if s.rfind(",") > s.rfind("."):
            s = s.replace(".", "").replace(",", ".")
        else:
            s = s.replace(",", "")
    elif "," in s:
        parts = s.split(",")
        if len(parts) == 2 and len(parts[1]) <= 2:
            s = s.replace(",", ".")
        else:
            s = s.replace(",", "")
    elif "." in s:
        parts = s.split(".")
        if len(parts) >= 2 and all(len(p) == 3 for p in parts[1:]):
            s = "".join(parts)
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


def _parse_flex_date(val: Any) -> Optional[datetime]:
    if not val:
        return None
    if isinstance(val, datetime):
        return val
    s = str(val).strip()
    if not s:
        return None
    # Strip timezone suffix if ISO e.g. 2026-12-07T10:00:00+0000
    s_iso = re.sub(r"([+-]\d{2}:?\d{2}|Z)$", "", s)
    for cand in (s, s_iso):
        for fmt in (
            "%d/%m/%Y %H:%M:%S",
            "%d/%m/%Y %H:%M",
            "%d/%m/%Y",
            "%m/%d/%Y %H:%M:%S",
            "%m/%d/%Y %H:%M",
            "%m/%d/%Y",
            "%Y-%m-%dT%H:%M:%S",
            "%Y-%m-%d %H:%M:%S",
            "%Y-%m-%d",
            "%b %d, %Y",
            "%B %d, %Y",
        ):
            try:
                return datetime.strptime(cand, fmt)
            except ValueError:
                pass
    return None


def _norm_phone_code(val: Any) -> str:
    digits = re.sub(r"\D+", "", str(val or ""))
    if not digits:
        return ""
    if digits.startswith("84") and len(digits) > 9:
        digits = digits[2:]
    if digits.startswith("0") and len(digits) > 8:
        digits = digits[1:]
    return digits


def _load_merged_env() -> Dict[str, str]:
    out: Dict[str, str] = {}
    for path in (AI_AGENT2_CLAUDE_ENV, AI_AGENT2_ENV):
        if not path.exists():
            continue
        try:
            for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
                s = line.strip()
                if not s or s.startswith("#") or "=" not in s:
                    continue
                k, _, v = s.partition("=")
                key = k.strip()
                val = v.strip().strip('"').strip("'")
                if key and val and key not in out:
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


def _fetch_gsheet_csv(sheet_id: str) -> List[List[str]]:
    try:
        r = requests.get(
            f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv",
            timeout=12,
        )
        r.encoding = "utf-8"
        if r.status_code == 200 and not r.text.lstrip().startswith("<"):
            return list(csv.reader(io.StringIO(r.text)))
    except Exception:
        pass
    return []


def _read_excel_row_view_avg(row_keyword: str, month: int) -> Optional[float]:
    hang_file = MKT_2026_DIR / "BÁO CÁO MKT 2026 - Hằng.xlsx"
    if not hang_file.exists():
        return None
    wb = openpyxl.load_workbook(hang_file, data_only=True, read_only=True)
    try:
        if "BẢNG THEO DÕI MỤC TIÊU" not in wb.sheetnames:
            return None
        ws = wb["BẢNG THEO DÕI MỤC TIÊU"]
        in_actual = False
        for r in ws.iter_rows(values_only=True):
            c0 = _strip_emoji(r[0] or "").lower()
            if "số đạt được" in c0:
                in_actual = True
                continue
            if in_actual and (c0.startswith("tổng") or c0.startswith("tỉ lệ")):
                break
            if in_actual and row_keyword in c0:
                if month < len(r) and r[month] is not None:
                    v = _safe_float(r[month], default=-1.0)
                    return round(v, 1) if v > 0 else None
    finally:
        wb.close()
    return None


# ---------------------------------------------------------------------------
# Live Social Platform Fetchers (Facebook Meta API, YouTube, TikTok)
# ---------------------------------------------------------------------------

def _fetch_facebook_monthly_live(month: int, year: int, force_refresh: bool = False) -> Dict[str, Any]:
    ck = ("fb", year, month)
    if not force_refresh:
        with _SOCIAL_LOCK:
            c = _SOCIAL_CACHE.get(ck)
            if c and (time.time() - c["ts"] < _SOCIAL_TTL_SEC):
                return c["data"]

    env_vars = _load_merged_env()
    token = env_vars.get("META_ACCESS_TOKEN", "")
    page_id = env_vars.get("META_PAGE_ID", "")
    if not token or not page_id:
        return {"ok": False, "error": "Chưa cấu hình META_ACCESS_TOKEN hoặc META_PAGE_ID.", "avg_views": None}

    last_day = calendar.monthrange(year, month)[1]
    start = f"{year}-{month:02d}-01"
    until_dt = (datetime(year, month, last_day) + timedelta(days=1)).strftime("%Y-%m-%d")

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
            return {"ok": False, "error": p_data["error"].get("message") or "Meta API từ chối token", "avg_views": None}

        page_token = p_data.get("access_token") or token
        ins_vals: Dict[str, int] = {}
        for metric in ("page_post_engagements", "page_views_total", "page_media_view", "page_video_views"):
            try:
                ri = requests.get(
                    f"{META_GRAPH_URL}/{page_id}/insights",
                    params={
                        "access_token": page_token,
                        "metric": metric,
                        "period": "day",
                        "since": start,
                        "until": until_dt,
                    },
                    timeout=10,
                ).json()
                vals = ((ri.get("data") or [{}])[0].get("values") or [])
                ins_vals[metric] = int(sum(v.get("value", 0) or 0 for v in vals if isinstance(v.get("value"), (int, float))))
            except Exception:
                pass

        # Fetch published_posts with post_media_view to compute average views per post
        posts_in_month: List[int] = []
        viral_count = 0
        url_next = f"{META_GRAPH_URL}/{page_id}/published_posts"
        params_post: Optional[Dict[str, Any]] = {
            "access_token": page_token,
            "fields": "id,created_time,insights.metric(post_media_view)",
            "since": start,
            "until": until_dt,
            "limit": 50,
        }
        for _ in range(4):
            rp = requests.get(url_next, params=params_post, timeout=14).json()
            for post in rp.get("data") or []:
                ct = _parse_flex_date(post.get("created_time"))
                if ct and ct.year == year and ct.month == month:
                    ins = (post.get("insights") or {}).get("data") or []
                    mv = 0
                    if ins and ins[0].get("values"):
                        mv = int(_safe_float(ins[0]["values"][0].get("value"), 0))
                    posts_in_month.append(mv)
                    if mv > 50000:
                        viral_count += 1
            nxt = ((rp.get("paging") or {}).get("next") or "").strip()
            if not nxt:
                break
            url_next = nxt
            params_post = None

        posts_count = len(posts_in_month)
        total_post_views = sum(posts_in_month)
        avg_views = round(total_post_views / posts_count, 1) if posts_count > 0 else None
        source_label = "Meta Graph API (Live)"

        # Fallback to Google Sheet Facebook / Excel if Graph returns 0 posts
        if posts_count == 0:
            rows = _fetch_gsheet_csv(GSHEET_FACEBOOK_ID)
            if rows and len(rows) > 1:
                hdr = [h.lower() for h in rows[0]]
                idx_dt = next((i for i, h in enumerate(hdr) if "thời gian" in h or "ngày" in h), 1)
                idx_vw = next((i for i, h in enumerate(hdr) if "hiển thị" in h or "người xem" in h or "view" in h), 5)
                gs_views = []
                for row in rows[1:]:
                    if len(row) <= max(idx_dt, idx_vw):
                        continue
                    dt = _parse_flex_date(row[idx_dt])
                    if dt and dt.year == year and dt.month == month:
                        v = _safe_float(row[idx_vw], 0.0)
                        gs_views.append(int(v))
                        if v > 50000:
                            viral_count += 1
                if gs_views:
                    posts_count = len(gs_views)
                    total_post_views = sum(gs_views)
                    avg_views = round(total_post_views / posts_count, 1)
                    source_label = "Google Sheet Facebook (Live)"

        if avg_views is None:
            ex_avg = _read_excel_row_view_avg("facebook", month)
            if ex_avg is not None:
                avg_views = ex_avg
                source_label = "Excel MKT 2026"

        res = {
            "ok": True,
            "page_name": _strip_emoji(p_data.get("name") or "Eureka Logistics"),
            "followers": int(p_data.get("followers_count") or p_data.get("fan_count") or 0),
            "talking_about": int(p_data.get("talking_about_count") or 0),
            "engagements": ins_vals.get("page_post_engagements", 0),
            "page_views": ins_vals.get("page_views_total", 0),
            "page_media_view": ins_vals.get("page_media_view", 0),
            "page_video_views": ins_vals.get("page_video_views", 0),
            "posts_count": posts_count,
            "total_post_views": total_post_views,
            "avg_views": avg_views,
            "viral_count": viral_count,
            "source_label": source_label,
        }
        with _SOCIAL_LOCK:
            _SOCIAL_CACHE[ck] = {"ts": time.time(), "data": res}
        return res
    except Exception as exc:
        return {"ok": False, "error": str(exc)[:220], "avg_views": None}


def _fetch_youtube_monthly_live(month: int, year: int, force_refresh: bool = False) -> Dict[str, Any]:
    ck = ("yt", year, month)
    if not force_refresh:
        with _SOCIAL_LOCK:
            c = _SOCIAL_CACHE.get(ck)
            if c and (time.time() - c["ts"] < _SOCIAL_TTL_SEC):
                return c["data"]

    env_vars = _load_merged_env()
    ch_id = env_vars.get("YOUTUBE_CHANNEL_ID", "UCRk7BTU0CuoAg9XheXl6o9Q")
    by_vid: Dict[str, Dict[str, Any]] = {}

    # 1. Live YouTube Atom RSS Feed (instant, includes upload timestamp + exact view count for newest 15 videos)
    try:
        rr = requests.get(f"https://www.youtube.com/feeds/videos.xml?channel_id={ch_id}", timeout=12)
        if rr.status_code == 200:
            ns = {
                "a": "http://www.w3.org/2005/Atom",
                "m": "http://search.yahoo.com/mrss/",
                "yt": "http://www.youtube.com/xml/schemas/2015",
            }
            root = ET.fromstring(rr.text)
            for e in root.findall("a:entry", ns):
                vid = (e.findtext("yt:videoId", "", ns) or "").strip()
                pub = (e.findtext("a:published", "", ns) or "")[:10]
                stat = e.find("m:group/m:community/m:statistics", ns)
                views = int(stat.attrib.get("views", "0")) if stat is not None else 0
                if vid:
                    by_vid[vid] = {"id": vid, "date": pub, "views": views, "title": e.findtext("a:title", "", ns)}
    except Exception:
        pass

    # 2. Check Google Sheet YouTube (covers older months and full team logs) & live yt_dlp if needed
    month_vids = [v for v in by_vid.values() if v.get("date", "").startswith(f"{year}-{month:02d}-")]

    # Use yt_dlp for recent /shorts + /videos when looking at recent months & RSS has < 10 in that month
    now_vn = datetime.now(VN_TZ)
    months_diff = (now_vn.year - year) * 12 + (now_vn.month - month)
    if 0 <= months_diff <= 2 and len(month_vids) < 12:
        try:
            import yt_dlp

            ydl_opts = {"quiet": True, "extract_flat": True, "playlistend": 35}
            cand_vids: List[Dict[str, Any]] = []
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                for tab in ("shorts", "videos"):
                    try:
                        info = ydl.extract_info(f"https://www.youtube.com/channel/{ch_id}/{tab}", download=False)
                        for ent in info.get("entries") or []:
                            vid = ent.get("id")
                            if vid and vid not in by_vid:
                                cand_vids.append({"id": vid, "views": int(ent.get("view_count") or 0), "title": ent.get("title") or ""})
                    except Exception:
                        pass

            def _resolve_date(item: Dict[str, Any]) -> Dict[str, Any]:
                try:
                    rw = requests.get(
                        f"https://www.youtube.com/watch?v={item['id']}",
                        headers={"User-Agent": "Mozilla/5.0"},
                        timeout=8,
                    )
                    md = re.search(r'"uploadDate":"(\d{4}-\d{2}-\d{2})', rw.text) or re.search(
                        r'"publishDate":"(\d{4}-\d{2}-\d{2})', rw.text
                    )
                    if md:
                        item["date"] = md.group(1)
                except Exception:
                    pass
                return item

            if cand_vids:
                with ThreadPoolExecutor(max_workers=8) as ex:
                    for resolved in ex.map(_resolve_date, cand_vids[:28]):
                        if resolved.get("date"):
                            by_vid[resolved["id"]] = resolved
            month_vids = [v for v in by_vid.values() if v.get("date", "").startswith(f"{year}-{month:02d}-")]
        except Exception:
            pass

    video_count = len(month_vids)
    total_views = sum(int(v.get("views") or 0) for v in month_vids)
    avg_views = round(total_views / video_count, 1) if video_count > 0 else None
    viral_count = sum(1 for v in month_vids if int(v.get("views") or 0) > 50000)
    source_label = "YouTube Live (RSS + yt-dlp)"

    # Compare / fallback to Google Sheet YouTube if Sheet has more rows for this month (e.g. T10 or archived)
    gs_rows = _fetch_gsheet_csv(GSHEET_YOUTUBE_ID)
    if gs_rows and len(gs_rows) > 1:
        hdr = [h.lower() for h in gs_rows[0]]
        idx_dt = next((i for i, h in enumerate(hdr) if "ngày" in h), 1)
        idx_vw = next((i for i, h in enumerate(hdr) if "lượt xem" in h or "view" in h), 5)
        gs_vids: List[int] = []
        for row in gs_rows[1:]:
            if len(row) <= max(idx_dt, idx_vw):
                continue
            dt = _parse_flex_date(row[idx_dt])
            if dt and dt.year == year and dt.month == month:
                gs_vids.append(int(_safe_float(row[idx_vw], 0.0)))
        if len(gs_vids) > video_count:
            video_count = len(gs_vids)
            total_views = sum(gs_vids)
            avg_views = round(total_views / video_count, 1)
            viral_count = sum(1 for v in gs_vids if v > 50000)
            source_label = "Google Sheet YouTube (Live)"

    if avg_views is None:
        ex_avg = _read_excel_row_view_avg("youtube", month)
        if ex_avg is not None:
            avg_views = ex_avg
            source_label = "Excel MKT 2026"

    res = {
        "ok": avg_views is not None,
        "channel_id": ch_id,
        "video_count": video_count,
        "total_views": total_views,
        "avg_views": avg_views,
        "viral_count": viral_count,
        "source_label": source_label,
        "api_note": "GOOGLE_API_KEY trong .env không hợp lệ (400 INVALID_ARGUMENT) — đã tự nối YouTube Live RSS/yt-dlp + Google Sheet.",
    }
    with _SOCIAL_LOCK:
        _SOCIAL_CACHE[ck] = {"ts": time.time(), "data": res}
    return res


def _fetch_tiktok_monthly_live(month: int, year: int, force_refresh: bool = False) -> Dict[str, Any]:
    ck = ("tt", year, month)
    if not force_refresh:
        with _SOCIAL_LOCK:
            c = _SOCIAL_CACHE.get(ck)
            if c and (time.time() - c["ts"] < _SOCIAL_TTL_SEC):
                return c["data"]

    env_vars = _load_merged_env()
    ads_tok = env_vars.get("TIKTOK_ACCESS_TOKEN", "")
    adv_id = env_vars.get("TIKTOK_ADVERTISER_ID", "")
    ads_live = False
    ads_company = ""
    ads_spend = 0.0
    ads_impressions = 0
    ads_clicks = 0

    last_day = calendar.monthrange(year, month)[1]
    start = f"{year}-{month:02d}-01"
    end = f"{year}-{month:02d}-{last_day:02d}"

    # 1. TikTok Ads API v1.3 Live check
    if ads_tok and adv_id:
        try:
            r_adv = requests.get(
                "https://business-api.tiktok.com/open_api/v1.3/advertiser/info/",
                headers={"Access-Token": ads_tok},
                params={"advertiser_ids": json.dumps([adv_id])},
                timeout=8,
            ).json()
            if r_adv.get("code") == 0 and (r_adv.get("data") or {}).get("list"):
                ads_live = True
                ads_company = _strip_emoji(r_adv["data"]["list"][0].get("company") or "")
                r_rep = requests.get(
                    "https://business-api.tiktok.com/open_api/v1.3/report/integrated/get/",
                    headers={"Access-Token": ads_tok},
                    params={
                        "advertiser_id": adv_id,
                        "report_type": "BASIC",
                        "data_level": "AUCTION_ADVERTISER",
                        "dimensions": json.dumps(["advertiser_id"]),
                        "metrics": json.dumps(["spend", "impressions", "clicks", "conversion"]),
                        "start_date": start,
                        "end_date": end,
                    },
                    timeout=8,
                ).json()
                lst = (r_rep.get("data") or {}).get("list") or []
                if lst:
                    m_obj = lst[0].get("metrics") or {}
                    ads_spend = _safe_float(m_obj.get("spend"), 0.0)
                    ads_impressions = int(_safe_float(m_obj.get("impressions"), 0))
                    ads_clicks = int(_safe_float(m_obj.get("clicks"), 0))
        except Exception:
            pass

    # 2. Organic TikTok views from live Google Sheet TikTok -> Excel MKT 2026 fallback
    video_count = 0
    total_views = 0
    avg_views: Optional[float] = None
    viral_count = 0
    source_label = "TikTok Ads API v1.3 + Google Sheet"

    gs_rows = _fetch_gsheet_csv(GSHEET_TIKTOK_ID)
    if gs_rows and len(gs_rows) > 2:
        hdr_idx = next((i for i, r in enumerate(gs_rows[:6]) if any("tiêu đề" in c.lower() for c in r)), 1)
        hdr = [h.lower() for h in gs_rows[hdr_idx]]
        idx_dt = next((i for i, h in enumerate(hdr) if "ngày đăng" in h), 2)
        idx_vw = next((i for i, h in enumerate(hdr) if "view" in h), 5)
        views_list: List[int] = []
        for row in gs_rows[hdr_idx + 1 :]:
            if len(row) <= max(idx_dt, idx_vw):
                continue
            dt = _parse_flex_date(row[idx_dt])
            if dt and dt.year == year and dt.month == month:
                v = int(_safe_float(row[idx_vw], 0.0))
                views_list.append(v)
                if v > 50000:
                    viral_count += 1
        if views_list:
            video_count = len(views_list)
            total_views = sum(views_list)
            avg_views = round(total_views / video_count, 1)
            source_label = "Google Sheet TikTok (Live)" + (" + Ads API" if ads_live else "")

    if avg_views is None:
        ex_avg = _read_excel_row_view_avg("tiktok", month)
        if ex_avg is not None:
            avg_views = ex_avg
            source_label = "Excel MKT 2026" + (" + TikTok Ads API" if ads_live else "")

    res = {
        "ok": ads_live or (avg_views is not None),
        "ads_api_live": ads_live,
        "ads_company": ads_company,
        "ads_spend": ads_spend,
        "ads_impressions": ads_impressions,
        "ads_clicks": ads_clicks,
        "video_count": video_count,
        "total_views": total_views,
        "avg_views": avg_views,
        "viral_count": viral_count,
        "source_label": source_label,
        "api_note": "TikTok Ads API v1.3 đã kết nối; TIKTOK_CONTENT_ACCESS_TOKEN (Organic) đã hết hạn 401 -> lấy View TB từ Google Sheet / Excel MKT.",
    }
    with _SOCIAL_LOCK:
        _SOCIAL_CACHE[ck] = {"ts": time.time(), "data": res}
    return res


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
# 1. HIEU QUA KENH MARKETING (Meta API + YouTube Live + TikTok + CMS + Excel)
# ---------------------------------------------------------------------------

def _read_marketing_excel_kpis(month: int) -> List[Dict[str, Any]]:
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

    if hang_file.exists():
        wb = openpyxl.load_workbook(hang_file, data_only=True, read_only=True)
        try:
            target_sheet = next((sh for sh in wb.sheetnames if sh.strip().lower() == f"báo cáo tháng {month}"), None)
            if target_sheet:
                ws_m = wb[target_sheet]
                for row in ws_m.iter_rows(values_only=True):
                    lbl = _strip_emoji(row[0] or "")
                    if not lbl or lbl.lower() in ("dự kiến", "báo cáo mục tiêu"):
                        continue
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

            if not kpis and "BẢNG THEO DÕI MỤC TIÊU" in wb.sheetnames:
                ws_t = wb["BẢNG THEO DÕI MỤC TIÊU"]
                rows = list(ws_t.iter_rows(values_only=True))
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

    prog(f"Đang gọi live Meta Graph API, YouTube Feed & TikTok Ads (T{m:02d}/{y})...")
    with ThreadPoolExecutor(max_workers=3) as ex:
        f_fb = ex.submit(_fetch_facebook_monthly_live, m, y)
        f_yt = ex.submit(_fetch_youtube_monthly_live, m, y)
        f_tt = ex.submit(_fetch_tiktok_monthly_live, m, y)
        meta_live = f_fb.result()
        yt_live = f_yt.result()
        tt_live = f_tt.result()

    prog(f"Đang quét Contact CMS theo kênh tháng {m:02d}/{y}...")
    funnel_data = _fetch_l0_l1_dataset(from_str, to_str, force_refresh=False, on_progress=prog)
    contacts = funnel_data["contacts"]
    client = funnel_data["client"]

    cms_snapshot: List[Dict[str, Any]] = []
    try:
        r_st = client.session.get(f"{client.base_url}/customer/GetMarketingStatus", timeout=15)
        if r_st.status_code == 200:
            cms_snapshot = r_st.json() or []
    except Exception:
        pass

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

    prog("Đang tổng hợp bảng Excel Marketing 2026...")
    excel_kpis = _read_marketing_excel_kpis(m)

    ordered_channels = [
        "Facebook",
        "YouTube",
        "TikTok",
        "Zalo",
        "Google / Map",
        "Hotline",
        "Webinar / Sự kiện",
        "Chưa gắn nguồn",
    ]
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
            src_mode = meta_live.get("source_label") or "Meta Graph API"
            if meta_live.get("ok"):
                avg_txt = f" | View TB/bài: {meta_live['avg_views']:,.0f}" if meta_live.get("avg_views") is not None else ""
                plat_note = (
                    f"{meta_live['followers']:,} followers | "
                    f"{meta_live['page_views']:,} page views | "
                    f"{meta_live['engagements']:,} tương tác{avg_txt}"
                )
            else:
                plat_note = meta_live.get("error") or "Chưa lấy được Meta Graph API"
        elif ch == "YouTube":
            src_mode = yt_live.get("source_label") or "YouTube Live"
            if yt_live.get("avg_views") is not None:
                cnt_txt = f"{yt_live['video_count']} video | " if yt_live.get("video_count") else ""
                plat_note = f"{cnt_txt}View TB/video: {yt_live['avg_views']:,.0f} (Tổng: {yt_live['total_views']:,})"
            else:
                plat_note = "Chưa có video/dữ liệu YouTube trong tháng này"
        elif ch == "TikTok":
            src_mode = tt_live.get("source_label") or "TikTok"
            parts_tt = []
            if tt_live.get("avg_views") is not None:
                cnt_txt = f"{tt_live['video_count']} clip: " if tt_live.get("video_count") else ""
                parts_tt.append(f"{cnt_txt}View TB {tt_live['avg_views']:,.0f}")
            if tt_live.get("ads_api_live"):
                parts_tt.append(f"Ads API Live (Spend {tt_live['ads_spend']:,.0f})")
            plat_note = " | ".join(parts_tt) if parts_tt else "Chưa có dữ liệu TikTok tháng này"
        elif ch == "Zalo":
            src_mode = "CMS ZaloMarketing + Excel"
            plat_note = f"{zalo_cms_total:,} tài khoản trên /ZaloMarketing"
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
        f"FB {meta_live['followers']:,} followers (View TB {meta_live['avg_views']:,.0f}/bài)"
        if meta_live.get("ok") and meta_live.get("avg_views") is not None
        else (f"FB {meta_live['followers']:,} followers ({meta_live['engagements']:,} tương tác)" if meta_live.get("ok") else "FB Meta API cần kiểm tra")
    )
    yt_desc = f"YT View TB: {yt_live['avg_views']:,.0f}" if yt_live.get("avg_views") is not None else "YT: -"
    tt_desc = f"TikTok View TB: {tt_live['avg_views']:,.0f}" if tt_live.get("avg_views") is not None else "TikTok: -"
    summary = (
        f"Hiệu quả kênh T{m:02d}/{y}: {fb_desc} | {yt_desc} | {tt_desc} | "
        f"Contact L0 CMS: {total_l0} (chốt L1: {total_l1}, {overall_conv}%)"
    )

    return {
        "month": m,
        "year": y,
        "from_date": from_str,
        "to_date": to_str,
        "meta_live": meta_live,
        "yt_live": yt_live,
        "tt_live": tt_live,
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

def _match_pkd_filter(sale_pkd: str, pkd_filter: str) -> bool:
    pf = (pkd_filter or "ALL").strip()
    if not pf or pf.upper() == "ALL":
        return True
    if pf == "Khác":
        return sale_pkd in ("Khác", "Chưa rõ PKD")
    return sale_pkd.upper() == pf.upper()


def run_marketing_funnel(
    from_date: str = "",
    to_date: str = "",
    channel_filter: str = "ALL",
    sale_filter: str = "",
    pkd_filter: str = "ALL",
    force_refresh: bool = False,
    on_progress: Optional[Callable[[str], None]] = None,
) -> Dict[str, Any]:
    now_vn = datetime.now(VN_TZ)
    fd = from_date.strip() or (now_vn - timedelta(days=90)).strftime("%d/%m/%Y")
    td = to_date.strip() or now_vn.strftime("%d/%m/%Y")

    dataset = _fetch_l0_l1_dataset(fd, td, force_refresh=force_refresh, on_progress=on_progress)
    all_contacts = dataset["contacts"]
    office_map = get_cms_user_office_map(force_refresh=force_refresh)

    ch_clean = (channel_filter or "ALL").strip()
    sale_q = (sale_filter or "").strip().lower()
    pkd_clean = (pkd_filter or "ALL").strip() or "ALL"

    filtered: List[Dict[str, Any]] = []
    for c in all_contacts:
        if ch_clean and ch_clean.upper() != "ALL" and c["channel"].lower() != ch_clean.lower():
            continue
        if sale_q and sale_q not in c["sale_name"].lower():
            continue
        sale_pkd = office_map.get(c["sale_name"].strip().lower(), "Chưa rõ PKD")
        if not _match_pkd_filter(sale_pkd, pkd_clean):
            continue
        c_copy = dict(c)
        c_copy["sale_pkd"] = sale_pkd
        filtered.append(c_copy)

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
            "Sale_Phu_Trach", "PKD", "MKT_Tao", "Ngay_L0", "Da_Chuyen_L1", "Ngay_L1",
            "So_Ngay_Chuyen_L0_L1", "So_Gio_Chuyen", "Trang_Thai_CMS", "So_Don_L2",
        ])
        for idx, c in enumerate(sorted_contacts, 1):
            w.writerow([
                idx, c["raw_id"], c["customer_code"] or "-", c["full_name"], c["phone"],
                c["channel"], c["source_name"], c["sale_name"], c.get("sale_pkd", "-"), c["mkt_name"], c["l0_date"],
                "Đã L1" if c["is_l1"] else "Chưa L1", c["l1_date"],
                c["days_to_l1"] if c["days_to_l1"] is not None else "-",
                c["hours_to_l1"] if c["hours_to_l1"] is not None else "-",
                c["cms_status_label"], c["sum_orders"],
            ])

    avg_txt = f"{avg_days} ngày" if avg_days is not None else "-"
    pkd_tag = f" [{pkd_clean}]" if pkd_clean.upper() != "ALL" else ""
    summary = (
        f"Phễu L0 -> L1{pkd_tag} ({dataset['from_date']} - {dataset['to_date']}): "
        f"{total_l0} contact L0 -> {total_l1} chuyển L1 ({conv_l0_l1}%) | "
        f"TB chuyển đổi: {avg_txt} | Đã có đơn L2: {total_l2}"
    )

    return {
        "from_date": dataset["from_date"],
        "to_date": dataset["to_date"],
        "channel_filter": ch_clean,
        "sale_filter": sale_filter,
        "pkd_filter": pkd_clean,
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
    pkd_filter: str = "ALL",
    force_refresh: bool = False,
    on_progress: Optional[Callable[[str], None]] = None,
) -> Dict[str, Any]:
    now_vn = datetime.now(VN_TZ)
    fd = from_date.strip() or (now_vn - timedelta(days=90)).strftime("%d/%m/%Y")
    td = to_date.strip() or now_vn.strftime("%d/%m/%Y")
    min_l0_clean = max(1, int(min_l0 or 1))
    pkd_clean = (pkd_filter or "ALL").strip() or "ALL"

    dataset = _fetch_l0_l1_dataset(fd, td, force_refresh=force_refresh, on_progress=on_progress)
    office_map = get_cms_user_office_map(force_refresh=force_refresh)
    contacts = [
        c for c in dataset["contacts"]
        if _match_pkd_filter(office_map.get(c["sale_name"].strip().lower(), "Chưa rõ PKD"), pkd_clean)
    ]

    groups: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for c in contacts:
        groups[c["sale_name"]].append(c)

    assigned_rows: List[Dict[str, Any]] = []
    unassigned_row: Optional[Dict[str, Any]] = None

    for sale_name, items in groups.items():
        l0_count = len(items)
        if sale_name != "Chưa phân Sale" and l0_count < min_l0_clean:
            continue
        sale_pkd = office_map.get(sale_name.strip().lower(), "Chưa rõ PKD")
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
            "sale_pkd": sale_pkd,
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
            "Hang", "Nhan_Vien_Sale", "PKD", "L0_Nhan", "Chot_L1", "Ty_Le_Chot_L0_L1_Pct",
            "TB_Ngay_Chot_L1", "Trung_Vi_Ngay", "Nhanh_Nhat_Ngay", "Len_Don_L2",
            "Ty_Le_L0_L2_Pct", "Tong_Don", "Kenh_Chinh", "Ma_KH_L1",
        ])
        for r in rows:
            w.writerow([
                r["rank"], r["sale_name"], r.get("sale_pkd", "-"), r["l0_count"], r["l1_count"], r["conv_l0_l1_pct"],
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
    pkd_tag = f" [{pkd_clean}]" if pkd_clean.upper() != "ALL" else ""
    summary = (
        f"Xếp hạng Sale từ L0{pkd_tag} ({dataset['from_date']} - {dataset['to_date']}): "
        f"{best_txt} | Toàn đội: {total_l1}/{total_l0} L0 ({overall_conv}%)"
    )

    return {
        "from_date": dataset["from_date"],
        "to_date": dataset["to_date"],
        "min_l0": min_l0_clean,
        "pkd_filter": pkd_clean,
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
# 4. KPI & DANH GIA P3 MARKETING (AUTO-EXTRACTED CMS + LIVE SOCIAL + EXCEL)
# ---------------------------------------------------------------------------

def _index_dslo_files(year: int) -> Dict[int, Path]:
    rev_map: Dict[int, Path] = {}
    for ydir in sorted(EXPORTS_ROOT.glob(f"ytd_{year}_M*"), key=lambda p: p.stat().st_mtime, reverse=True):
        if not ydir.is_dir():
            continue
        rev_files = sorted(ydir.glob("DSloinhuan*.xlsx"))
        if len(rev_files) == 12 and not rev_map:
            for m_idx, fp in enumerate(rev_files, 1):
                rev_map[m_idx] = fp
    return rev_map


def _load_or_fetch_dslo_month(
    month: int,
    year: int,
    erk_mod: Any,
    hist_rev: Dict[int, Path],
    force_refresh: bool = False,
) -> Optional[Path]:
    now_vn = datetime.now(VN_TZ)
    is_closed = (year < now_vn.year) or (year == now_vn.year and month < now_vn.month)
    cache_dir = EXPORTS_ROOT / f"debit_cache_{year}"
    cache_dir.mkdir(parents=True, exist_ok=True)
    cpath = cache_dir / f"DbRev_{year}_M{month:02d}.xlsx"

    if not force_refresh:
        if cpath.exists() and cpath.stat().st_size > 2000:
            if is_closed or (time.time() - cpath.stat().st_mtime < 600):
                return cpath
        if is_closed and month in hist_rev and hist_rev[month].stat().st_size > 2000:
            return hist_rev[month]

    try:
        client = erk_mod.CMSClient(timeout=75)
        res = client.export_customer_profit_excel(
            year=year,
            output_dir=cache_dir,
            fallback_filename=cpath.name,
            month=month,
        )
        dl = Path(res["file_path"])
        if dl != cpath and dl.exists():
            try:
                dl.replace(cpath)
                return cpath
            except Exception:
                return dl
        return cpath if cpath.exists() else None
    except Exception:
        if cpath.exists():
            return cpath
        if month in hist_rev:
            return hist_rev[month]
        return None


def _parse_dslo_rows(fp: Path) -> Dict[str, Any]:
    wb = openpyxl.load_workbook(fp, data_only=True, read_only=True)
    ws = wb.active
    comp_rev = 0.0
    comp_vip = 0.0
    comp_orders = 0
    comp_custs: set[str] = set()
    first_comp_custs: set[str] = set()
    rev_by_comp_cust: Dict[str, float] = defaultdict(float)

    mkt_rev = 0.0
    mkt_vip = 0.0
    mkt_orders = 0
    mkt_custs: set[str] = set()
    first_mkt_custs: set[str] = set()
    rev_by_mkt_cust: Dict[str, float] = defaultdict(float)
    mkt_staff_rev: Dict[str, float] = defaultdict(float)

    try:
        for i, r in enumerate(ws.iter_rows(values_only=True), 1):
            if i <= 4 or not r or not r[1]:
                continue
            ocode = str(r[1]).strip()
            ccode = ocode.split("-")[0].strip().upper()
            if not ccode:
                continue
            mkt_owner = _strip_emoji(r[3] or "")
            vip_rev = _safe_float(r[11], 0.0)
            profit = _safe_float(r[12], 0.0)
            is_first = ocode.endswith("-1")

            comp_rev += profit
            comp_vip += vip_rev
            comp_orders += 1
            comp_custs.add(ccode)
            rev_by_comp_cust[ccode] += profit
            if is_first:
                first_comp_custs.add(ccode)

            if mkt_owner:
                mkt_rev += profit
                mkt_vip += vip_rev
                mkt_orders += 1
                mkt_custs.add(ccode)
                rev_by_mkt_cust[ccode] += profit
                mkt_staff_rev[mkt_owner] += profit
                if is_first:
                    first_mkt_custs.add(ccode)
    finally:
        wb.close()

    comp_new_rev = sum(rev_by_comp_cust[c] for c in first_comp_custs)
    mkt_new_rev = sum(rev_by_mkt_cust[c] for c in first_mkt_custs)
    return {
        "company_revenue_vnd": round(comp_rev),
        "company_vip_revenue_vnd": round(comp_vip),
        "company_orders": comp_orders,
        "company_custs": comp_custs,
        "company_new_cust_count": len(first_comp_custs),
        "company_new_cust_rev_vnd": round(comp_new_rev),
        "mkt_revenue_vnd": round(mkt_rev),
        "mkt_vip_revenue_vnd": round(mkt_vip),
        "mkt_orders": mkt_orders,
        "mkt_custs": mkt_custs,
        "mkt_new_cust_count": len(first_mkt_custs),
        "mkt_new_cust_rev_vnd": round(mkt_new_rev),
        "mkt_staff_rev": dict(sorted(mkt_staff_rev.items(), key=lambda x: -x[1])),
    }


def fetch_cms_care_retention(
    month: int,
    year: int,
    force_refresh: bool = False,
) -> Dict[str, Any]:
    """Fetch official retention metrics from CMS /customerreport/GetCareReport."""
    ck = (int(year), int(month))
    if not force_refresh:
        with _CARE_RET_LOCK:
            c = _CARE_RET_CACHE.get(ck)
            if c and (time.time() - c["ts"] < _CARE_RET_TTL_SEC):
                return c["data"]

    def _query_one(label: str, office_id: str) -> Tuple[str, Dict[str, Any]]:
        try:
            cl = _get_cms_client()
            resp = cl.session.post(
                f"{cl.base_url}/customerreport/GetCareReport",
                data={"year": str(year), "month": str(month), "officeId": office_id, "userId": ""},
                timeout=25,
            )
            if resp.status_code == 200:
                return label, (resp.json() or {})
        except Exception:
            pass
        return label, {}

    targets = [("ALL", ""), ("PKD 1", "2010"), ("PKD 2", "2011"), ("PKD 3", "2013")]
    raw_results: Dict[str, Dict[str, Any]] = {}
    with ThreadPoolExecutor(max_workers=4) as pool:
        for lbl, js in pool.map(lambda it: _query_one(it[0], it[1]), targets):
            raw_results[lbl] = js

    def _extract_official_val(js: Dict[str, Any]) -> Optional[float]:
        lr = js.get("listResult") or []
        if not lr or not isinstance(lr[0], dict):
            return None
        vals = lr[0].get("ListValue") or []
        for lv in vals:
            if isinstance(lv, dict) and int(lv.get("Month") or 0) == int(month):
                v = lv.get("Value")
                return float(v) if v is not None else None
        if vals and isinstance(vals[0], dict) and vals[0].get("Value") is not None:
            return float(vals[0]["Value"])
        return None

    all_val = _extract_official_val(raw_results.get("ALL", {}))
    by_pkd: Dict[str, Optional[float]] = {
        "PKD 1": _extract_official_val(raw_results.get("PKD 1", {})),
        "PKD 2": _extract_official_val(raw_results.get("PKD 2", {})),
        "PKD 3": _extract_official_val(raw_results.get("PKD 3", {})),
    }

    by_sale: Dict[str, float] = {}
    mkt_pct: Optional[float] = None
    other_pct: Optional[float] = None
    counts = {"friendly": 0, "stop": 0, "new": 0}

    lr_all = (raw_results.get("ALL") or {}).get("listResult") or []
    if lr_all and isinstance(lr_all[0], dict):
        item0 = lr_all[0]
        fr_list = ((item0.get("ListCusFriendly") or [{}])[0]).get("ListCus") or []
        st_list = ((item0.get("ListCusStop") or [{}])[0]).get("ListCus") or []
        nw_list = ((item0.get("ListCusNew") or [{}])[0]).get("ListCus") or []
        counts = {"friendly": len(fr_list), "stop": len(st_list), "new": len(nw_list)}

        mkt_f = sum(1 for c in fr_list if (c.get("MarketingFullName") or "").strip())
        mkt_s = sum(1 for c in st_list if (c.get("MarketingFullName") or "").strip())
        if (mkt_f + mkt_s) > 0:
            mkt_pct = float(int(100 * mkt_f / (mkt_f + mkt_s)))

        oth_f = sum(1 for c in fr_list if int(c.get("OfficeId") or 0) not in (2010, 2011, 2013))
        oth_s = sum(1 for c in st_list if int(c.get("OfficeId") or 0) not in (2010, 2011, 2013))
        if (oth_f + oth_s) > 0:
            other_pct = float(int(100 * oth_f / (oth_f + oth_s)))

        sale_counts: Dict[str, List[int]] = defaultdict(lambda: [0, 0])
        for c in fr_list:
            uname = _strip_emoji(c.get("UserFullName") or "").strip().lower()
            if uname:
                sale_counts[uname][0] += 1
        for c in st_list:
            uname = _strip_emoji(c.get("UserFullName") or "").strip().lower()
            if uname:
                sale_counts[uname][1] += 1
        for uname, (f_cnt, s_cnt) in sale_counts.items():
            if (f_cnt + s_cnt) > 0:
                by_sale[uname] = float(int(100 * f_cnt / (f_cnt + s_cnt)))

    by_pkd["Khác"] = other_pct
    res = {
        "all": all_val,
        "by_pkd": by_pkd,
        "mkt": mkt_pct,
        "by_sale": by_sale,
        "counts": counts,
    }
    if all_val is not None:
        with _CARE_RET_LOCK:
            _CARE_RET_CACHE[ck] = {"ts": time.time(), "data": res}
    return res


def load_cms_debit_orders(
    year: int,
    months: List[int],
    force_refresh: bool = False,
    on_progress: Optional[Callable[[str], None]] = None,
) -> Tuple[Dict[str, Dict[str, Any]], Dict[str, float]]:
    """Load official CMS Debit Profit orders (DSdebitdonhanghoanthanh) + VIP Revenue (DSloinhuan Col 11)."""
    from concurrent.futures import as_completed
    from services import python_actions as py_act

    now_vn = datetime.now(VN_TZ)
    erk = cms_svc.get_erk_module()
    cache_dir = EXPORTS_ROOT / f"debit_cache_{year}"
    cache_dir.mkdir(parents=True, exist_ok=True)
    hist_debit, hist_rev = ({}, {}) if force_refresh else py_act._index_existing_ytd_files(year)

    month_set = {m for m in months if 1 <= int(m) <= 12}
    # When loading an individual historical month, also check if next month's first chunk exists on disk
    # because CMS exports by order window while salary completion date can fall in that month.
    chunk_months = sorted(month_set)
    debit_tasks: List[Tuple[int, str, str, Path, bool]] = []
    rev_tasks: List[Tuple[int, Path, bool]] = []

    for m in chunk_months:
        is_closed = (year < now_vn.year) or (year == now_vn.year and m < now_vn.month)
        last_day = calendar.monthrange(year, m)[1]
        for s_d, e_d in (
            (f"01/{m:02d}/{year}", f"10/{m:02d}/{year}"),
            (f"11/{m:02d}/{year}", f"20/{m:02d}/{year}"),
            (f"21/{m:02d}/{year}", f"{last_day:02d}/{m:02d}/{year}"),
        ):
            s_tag = datetime.strptime(s_d, "%d/%m/%Y").strftime("%Y%m%d")
            e_tag = datetime.strptime(e_d, "%d/%m/%Y").strftime("%Y%m%d")
            cpath = cache_dir / f"Debit_{s_tag}_{e_tag}.xlsx"
            cached = None
            if not force_refresh and is_closed:
                if cpath.exists() and cpath.stat().st_size > 2000:
                    cached = cpath
                elif (s_d, e_d) in hist_debit and hist_debit[(s_d, e_d)].stat().st_size > 2000:
                    cached = hist_debit[(s_d, e_d)]
            debit_tasks.append((m, s_d, e_d, cached or cpath, cached is not None))

        rpath = cache_dir / f"DbRev_{year}_M{m:02d}.xlsx"
        rcached = None
        if not force_refresh and is_closed:
            if rpath.exists() and rpath.stat().st_size > 2000:
                rcached = rpath
            elif m in hist_rev and hist_rev[m].stat().st_size > 2000:
                rcached = hist_rev[m]
        rev_tasks.append((m, rcached or rpath, rcached is not None))

    # Optional neighbor month+1 disk-only read so cross-boundary Ngày hoàn thành lương orders aren't missed
    if len(chunk_months) == 1 and chunk_months[0] < 12 and not force_refresh:
        nm = chunk_months[0] + 1
        nld = calendar.monthrange(year, nm)[1]
        for s_d, e_d in (
            (f"01/{nm:02d}/{year}", f"10/{nm:02d}/{year}"),
            (f"11/{nm:02d}/{year}", f"20/{nm:02d}/{year}"),
            (f"21/{nm:02d}/{year}", f"{nld:02d}/{nm:02d}/{year}"),
        ):
            s_tag = datetime.strptime(s_d, "%d/%m/%Y").strftime("%Y%m%d")
            e_tag = datetime.strptime(e_d, "%d/%m/%Y").strftime("%Y%m%d")
            cpath = cache_dir / f"Debit_{s_tag}_{e_tag}.xlsx"
            cached = cpath if (cpath.exists() and cpath.stat().st_size > 2000) else hist_debit.get((s_d, e_d))
            if cached and cached.exists() and cached.stat().st_size > 2000:
                debit_tasks.append((nm, s_d, e_d, cached, True))

    def _fetch_debit(item: Tuple[int, str, str, Path, bool]) -> Tuple[int, Path]:
        m, s_d, e_d, fp, use_cache = item
        if use_cache:
            return m, fp
        c = erk.CMSClient(timeout=75)
        res = c.export_revenue_finish_excel(s_d, e_d, cache_dir, fp.name, tab=0)
        dl = Path(res["file_path"])
        if dl != fp and dl.exists():
            try:
                dl.replace(fp)
            except Exception:
                return m, dl
        return m, fp

    def _fetch_rev(item: Tuple[int, Path, bool]) -> Tuple[int, Path]:
        m, fp, use_cache = item
        if use_cache:
            return m, fp
        c = erk.CMSClient(timeout=75)
        res = c.export_customer_profit_excel(
            year=year,
            output_dir=cache_dir,
            fallback_filename=fp.name,
            month=m,
        )
        dl = Path(res["file_path"])
        if dl != fp and dl.exists():
            try:
                dl.replace(fp)
            except Exception:
                return m, dl
        return m, fp

    total_steps = len(debit_tasks) + len(rev_tasks)
    completed = 0
    debit_files: List[Tuple[int, Path]] = []
    rev_files: List[Tuple[int, Path]] = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        futs = {pool.submit(_fetch_debit, it): ("debit", it[0]) for it in debit_tasks}
        futs.update({pool.submit(_fetch_rev, it): ("rev", it[0]) for it in rev_tasks})
        for fut in as_completed(futs):
            kind, _ = futs[fut]
            m, fp = fut.result()
            if kind == "debit":
                debit_files.append((m, fp))
            else:
                rev_files.append((m, fp))
            completed += 1
            if on_progress and (completed % 6 == 0 or completed == total_steps):
                on_progress(f"Đang nạp dữ liệu Debit chuẩn CMS: {completed}/{total_steps} khối...")

    rev_by_order: Dict[str, float] = {}
    for _, fp in sorted(rev_files):
        if not fp.exists():
            continue
        wb = openpyxl.load_workbook(fp, read_only=True, data_only=True)
        ws = wb["LỢI NHUẬN ĐƠN"] if "LỢI NHUẬN ĐƠN" in wb.sheetnames else wb.active
        for idx, row in enumerate(ws.iter_rows(values_only=True)):
            if idx < 4 or len(row) < 12 or not row[1]:
                continue
            ocode = _strip_emoji(row[1]).strip()
            if ocode and ocode not in rev_by_order:
                rev_by_order[ocode] = _safe_float(row[11], 0.0)
        wb.close()

    raw_orders: Dict[str, Dict[str, Any]] = {}
    for chunk_m, fp in sorted(debit_files):
        if not fp.exists():
            continue
        wb = openpyxl.load_workbook(fp, read_only=True, data_only=True)
        ws = wb["Đơn hàng hoàn thành"] if "Đơn hàng hoàn thành" in wb.sheetnames else wb.active
        col_map: Dict[str, int] = {}
        for idx, row in enumerate(ws.iter_rows(values_only=True)):
            if idx == 3:
                col_map = {str(x).strip(): j for j, x in enumerate(row) if x is not None}
            elif idx >= 4 and col_map:
                ord_idx = col_map.get("Mã Đơn", 6)
                if ord_idx >= len(row) or not row[ord_idx]:
                    continue
                ocode = _strip_emoji(row[ord_idx]).strip()
                if not ocode or ocode in raw_orders:
                    continue
                cust_idx = col_map.get("Khách hàng", 5)
                ccode = (
                    _strip_emoji(row[cust_idx]).strip().upper()
                    if cust_idx < len(row) and row[cust_idx]
                    else ocode.split("-")[0].strip().upper()
                )
                sale = _strip_emoji(row[col_map.get("Báo giá", 2)] or "").strip() if col_map.get("Báo giá", 2) < len(row) else ""
                lead = _strip_emoji(row[col_map.get("Trưởng nhóm báo giá", 3)] or "").strip() if col_map.get("Trưởng nhóm báo giá", 3) < len(row) else ""
                src_u = _strip_emoji(row[col_map.get("User nguồn", 1)] or "").strip() if col_map.get("User nguồn", 1) < len(row) else ""
                mkt = _strip_emoji(row[col_map.get("Marketing", 4)] or "").strip() if col_map.get("Marketing", 4) < len(row) else ""
                ln_idx = col_map.get("Lợi nhuận", len(row) - 1)
                profit = _safe_float(row[ln_idx] if ln_idx < len(row) else 0, 0.0)
                dt_idx = col_map.get("Ngày hoàn thành lương", 9)
                dt_val = py_act._parse_dt(row[dt_idx]) if dt_idx < len(row) else None
                ord_m = dt_val.month if (dt_val and dt_val.year == year) else chunk_m
                raw_orders[ocode] = {
                    "ocode": ocode,
                    "ccode": ccode,
                    "month": ord_m,
                    "sale_name": sale or src_u or "Chưa gắn Sale",
                    "lead_name": lead,
                    "user_source": src_u,
                    "mkt_owner": mkt,
                    "profit": profit,
                    "vip_rev": rev_by_order.get(ocode, 0.0),
                    "is_first": ocode.endswith("-1"),
                }
        wb.close()

    debit_orders = {k: v for k, v in raw_orders.items() if v["month"] in month_set}
    return debit_orders, rev_by_order


def _fetch_cms_monthly_business_metrics(
    month: int,
    year: int,
    force_refresh: bool = False,
    on_progress: Optional[Callable[[str], None]] = None,
) -> Dict[str, Any]:
    def prog(msg: str):
        if on_progress:
            on_progress(msg)

    ck = (year, month)
    if not force_refresh:
        with _CMS_BIZ_LOCK:
            c = _CMS_BIZ_CACHE.get(ck)
            if c and (time.time() - c["ts"] < _CMS_BIZ_TTL_SEC):
                return c["data"]

    prog(f"Đang tải Lợi nhuận Debit chuẩn & Tỷ lệ giữ chân CMS T{month:02d}/{year}...")
    debit_orders, _ = load_cms_debit_orders(year, [month], force_refresh=force_refresh, on_progress=prog)

    comp_rev = 0.0
    comp_vip = 0.0
    comp_orders = 0
    comp_custs: set[str] = set()
    first_comp_custs: set[str] = set()
    rev_by_comp_cust: Dict[str, float] = defaultdict(float)

    mkt_rev = 0.0
    mkt_vip = 0.0
    mkt_orders = 0
    mkt_custs: set[str] = set()
    first_mkt_custs: set[str] = set()
    rev_by_mkt_cust: Dict[str, float] = defaultdict(float)
    mkt_staff_rev: Dict[str, float] = defaultdict(float)

    for od in debit_orders.values():
        ccode = od["ccode"]
        profit = od["profit"]
        vip_rev = od["vip_rev"]
        is_first = od["is_first"]
        mkt_owner = od["mkt_owner"]

        comp_rev += profit
        comp_vip += vip_rev
        comp_orders += 1
        comp_custs.add(ccode)
        rev_by_comp_cust[ccode] += profit
        if is_first:
            first_comp_custs.add(ccode)

        if mkt_owner:
            mkt_rev += profit
            mkt_vip += vip_rev
            mkt_orders += 1
            mkt_custs.add(ccode)
            rev_by_mkt_cust[ccode] += profit
            mkt_staff_rev[mkt_owner] += profit
            if is_first:
                first_mkt_custs.add(ccode)

    curr_stats = {
        "company_revenue_vnd": round(comp_rev),
        "company_vip_revenue_vnd": round(comp_vip),
        "company_orders": comp_orders,
        "company_custs": comp_custs,
        "company_new_cust_count": len(first_comp_custs),
        "company_new_cust_rev_vnd": round(sum(rev_by_comp_cust[c] for c in first_comp_custs)),
        "mkt_revenue_vnd": round(mkt_rev),
        "mkt_vip_revenue_vnd": round(mkt_vip),
        "mkt_orders": mkt_orders,
        "mkt_custs": mkt_custs,
        "mkt_new_cust_count": len(first_mkt_custs),
        "mkt_new_cust_rev_vnd": round(sum(rev_by_mkt_cust[c] for c in first_mkt_custs)),
        "mkt_staff_rev": dict(sorted(mkt_staff_rev.items(), key=lambda x: -x[1])),
    }

    care_ret = fetch_cms_care_retention(month, year, force_refresh=force_refresh)
    comp_retention_pct: Optional[float] = care_ret.get("all")
    mkt_retention_pct: Optional[float] = care_ret.get("mkt")
    if mkt_retention_pct is None:
        mkt_retention_pct = comp_retention_pct

    # Also call CMS Dashboard /customer/GetDbCustomerNew for official CMS new customer count
    cms_db_new_cust = 0
    try:
        client = _get_cms_client()
        r_cn = client.session.post(
            f"{client.base_url}/customer/GetDbCustomerNew",
            data={"officeId": "", "userId": "", "year": year, "month": month, "quarter": ""},
            timeout=20,
        )
        if r_cn.status_code == 200:
            vals = (r_cn.json() or {}).get("listValue") or []
            if len(vals) >= month:
                cms_db_new_cust = int(vals[month - 1] or 0)
    except Exception:
        pass

    # Funnel L0 -> L1 strictly inside this month
    last_day = calendar.monthrange(year, month)[1]
    from_str = f"01/{month:02d}/{year}"
    to_str = f"{last_day:02d}/{month:02d}/{year}"
    funnel = _fetch_l0_l1_dataset(from_str, to_str, force_refresh=force_refresh, on_progress=prog)
    contacts = funnel["contacts"]
    l0_count = len(contacts)
    l1_list = [x for x in contacts if x["is_l1"]]
    l1_count = len(l1_list)
    l2_count = sum(1 for x in contacts if x["is_l2"])
    l0_l1_pct = round(l1_count / l0_count * 100.0, 1) if l0_count else 0.0
    days_list = [x["days_to_l1"] for x in l1_list if x["days_to_l1"] is not None]
    avg_days_l1 = round(sum(days_list) / len(days_list), 2) if days_list else None

    res = {
        "company_revenue_vnd": curr_stats["company_revenue_vnd"],
        "company_vip_revenue_vnd": curr_stats.get("company_vip_revenue_vnd", 0),
        "company_orders": curr_stats["company_orders"],
        "company_active_customers": len(curr_stats["company_custs"]),
        "company_new_cust_db": cms_db_new_cust,
        "company_new_cust_first_order": curr_stats["company_new_cust_count"],
        "company_new_cust_rev_vnd": curr_stats["company_new_cust_rev_vnd"],
        "mkt_revenue_vnd": curr_stats["mkt_revenue_vnd"],
        "mkt_vip_revenue_vnd": curr_stats.get("mkt_vip_revenue_vnd", 0),
        "mkt_orders": curr_stats["mkt_orders"],
        "mkt_active_customers": len(curr_stats["mkt_custs"]),
        "mkt_new_cust_first_order": curr_stats["mkt_new_cust_count"],
        "mkt_new_cust_rev_vnd": curr_stats["mkt_new_cust_rev_vnd"],
        "mkt_staff_rev": curr_stats["mkt_staff_rev"],
        "company_retention_pct": comp_retention_pct,
        "mkt_retention_pct": mkt_retention_pct,
        "l0_count": l0_count,
        "l1_count": l1_count,
        "l2_count": l2_count,
        "l0_l1_pct": l0_l1_pct,
        "avg_days_to_l1": avg_days_l1,
    }
    with _CMS_BIZ_LOCK:
        _CMS_BIZ_CACHE[ck] = {"ts": time.time(), "data": res}
    return res


def _read_monthly_p3_targets(month: int) -> Dict[str, float]:
    defaults = {
        "target_new_customers": 15.0,
        "target_mkt_revenue": 450000000.0,
        "target_retention_pct": 75.0,
        "target_new_mkt_revenue": 100000000.0,
        "target_tiktok_views": 2000.0,
        "target_youtube_views": 1000.0,
        "target_facebook_views": 700.0,
        "target_raw_leads": 20.0,
    }
    hang_file = MKT_2026_DIR / "BÁO CÁO MKT 2026 - Hằng.xlsx"
    if not hang_file.exists():
        return defaults
    wb = openpyxl.load_workbook(hang_file, data_only=True, read_only=True)
    try:
        if "BẢNG THEO DÕI MỤC TIÊU" not in wb.sheetnames:
            return defaults
        ws = wb["BẢNG THEO DÕI MỤC TIÊU"]
        in_reg = False
        for r in ws.iter_rows(values_only=True):
            c0 = _strip_emoji(r[0] or "").lower()
            if "số đăng kí hàng tháng" in c0:
                in_reg = True
                continue
            if in_reg and ("số đạt được" in c0 or c0.startswith("tổng")):
                break
            if not in_reg or not c0:
                continue
            val = _safe_float(r[month] if month < len(r) else None, default=-1.0)
            if val < 0:
                continue
            if "kh mới" in c0 and "ds kh" not in c0:
                defaults["target_new_customers"] = val
            elif "doanh số từ marketing" in c0:
                defaults["target_mkt_revenue"] = val
            elif "giữ chân" in c0:
                defaults["target_retention_pct"] = round(val * 100.0, 1) if val <= 1.5 else val
            elif "phát triển ds kh mới" in c0:
                defaults["target_new_mkt_revenue"] = val
            elif "view tb tiktok" in c0 and val > 0:
                defaults["target_tiktok_views"] = val
            elif "view tb youtube" in c0 and val > 0:
                defaults["target_youtube_views"] = val
    finally:
        wb.close()
    return defaults


def _parse_p3_sheet(ws) -> Dict[str, Any]:
    rows = list(ws.iter_rows(values_only=True))
    if len(rows) < 10:
        return {"months": {}}

    hdr = rows[3]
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


def _auto_score_staff_p3(
    staff_key: str,
    cms_biz: Dict[str, Any],
    fb_live: Dict[str, Any],
    yt_live: Dict[str, Any],
    tt_live: Dict[str, Any],
    targets: Dict[str, float],
) -> Dict[str, Any]:
    """Compute quantitative P3 deductions & bonuses from real CMS + Social data (base 100 pts)."""
    items: List[Dict[str, Any]] = []

    mkt_rev = float(cms_biz["mkt_revenue_vnd"])
    tgt_mkt_rev = float(targets["target_mkt_revenue"])
    new_mkt_rev = float(cms_biz["mkt_new_cust_rev_vnd"])
    tgt_new_mkt_rev = float(targets["target_new_mkt_revenue"])
    new_mkt_cnt = int(cms_biz["mkt_new_cust_first_order"])
    tgt_new_cnt = float(targets["target_new_customers"])
    ret_pct = cms_biz.get("mkt_retention_pct")
    if ret_pct is None:
        ret_pct = cms_biz.get("company_retention_pct")
    tgt_ret = float(targets["target_retention_pct"])
    l0_cnt = int(cms_biz["l0_count"])
    l0_l1_pct = float(cms_biz["l0_l1_pct"])

    # 1. Doanh số (= Lợi nhuận) từ Marketing (Team KPI)
    if tgt_mkt_rev > 0:
        if mkt_rev < tgt_mkt_rev:
            items.append({
                "rule": "Doanh số (= Lợi nhuận) bộ phận Marketing < Mục tiêu/tháng",
                "actual": f"{mkt_rev:,.0f} đ",
                "target": f"{tgt_mkt_rev:,.0f} đ",
                "pts": -5.0,
                "status": "Trừ điểm",
            })
        elif mkt_rev >= 1.5 * tgt_mkt_rev:
            items.append({
                "rule": "Doanh số (= Lợi nhuận) từ Marketing vượt >= 150% target tháng",
                "actual": f"{mkt_rev:,.0f} đ",
                "target": f"{1.5 * tgt_mkt_rev:,.0f} đ",
                "pts": 5.0,
                "status": "Cộng điểm",
            })
        else:
            items.append({
                "rule": "Doanh số (= Lợi nhuận) bộ phận Marketing >= Mục tiêu/tháng",
                "actual": f"{mkt_rev:,.0f} đ",
                "target": f"{tgt_mkt_rev:,.0f} đ",
                "pts": 0.0,
                "status": "Đạt",
            })

    # 2. Doanh số (= Lợi nhuận) KH mới từ Marketing
    if tgt_new_mkt_rev > 0:
        if new_mkt_rev < tgt_new_mkt_rev:
            items.append({
                "rule": "Doanh số (= Lợi nhuận) KH mới từ Marketing < yêu cầu/tháng",
                "actual": f"{new_mkt_rev:,.0f} đ",
                "target": f"{tgt_new_mkt_rev:,.0f} đ",
                "pts": -5.0,
                "status": "Trừ điểm",
            })
        else:
            items.append({
                "rule": "Doanh số (= Lợi nhuận) KH mới từ Marketing đạt yêu cầu/tháng",
                "actual": f"{new_mkt_rev:,.0f} đ",
                "target": f"{tgt_new_mkt_rev:,.0f} đ",
                "pts": 0.0,
                "status": "Đạt",
            })

    # 3. Số lượng KH mới từ Marketing (đơn -1 có gắn MKT)
    if tgt_new_cnt > 0:
        if new_mkt_cnt < tgt_new_cnt:
            items.append({
                "rule": "KH mới từ Marketing (đơn -1 gắn MKT) < Số KH yêu cầu/tháng",
                "actual": f"{new_mkt_cnt} KH (Toàn cty: {cms_biz['company_new_cust_first_order']} đơn -1 / {cms_biz['company_new_cust_db']} DB)",
                "target": f"{int(tgt_new_cnt)} KH",
                "pts": -3.0,
                "status": "Trừ điểm",
            })
        elif new_mkt_cnt >= 1.5 * tgt_new_cnt:
            items.append({
                "rule": "KH mới từ Marketing vượt >= 150% target tháng",
                "actual": f"{new_mkt_cnt} KH",
                "target": f"{int(1.5 * tgt_new_cnt)} KH",
                "pts": 3.0,
                "status": "Cộng điểm",
            })
        else:
            items.append({
                "rule": "KH mới từ Marketing đạt target tháng",
                "actual": f"{new_mkt_cnt} KH",
                "target": f"{int(tgt_new_cnt)} KH",
                "pts": 0.0,
                "status": "Đạt",
            })

    # 4. Tỷ lệ giữ chân KH
    if ret_pct is not None and tgt_ret > 0:
        if ret_pct < tgt_ret:
            items.append({
                "rule": "Tỷ lệ giữ chân KH (vs tháng trước) < Mục tiêu tháng",
                "actual": f"{ret_pct}%",
                "target": f"{tgt_ret}%",
                "pts": -3.0,
                "status": "Trừ điểm",
            })
        else:
            items.append({
                "rule": "Tỷ lệ giữ chân KH đạt Mục tiêu tháng",
                "actual": f"{ret_pct}%",
                "target": f"{tgt_ret}%",
                "pts": 0.0,
                "status": "Đạt",
            })

    # 5. View trung bình 3 nền tảng (FB >= 700, YT >= 1000, TikTok >= 2000)
    for plat_name, p_obj, tgt_v in (
        ("TikTok", tt_live, 2000.0),
        ("YouTube", yt_live, 1000.0),
        ("Facebook", fb_live, 700.0),
    ):
        avg_v = p_obj.get("avg_views")
        if avg_v is None:
            items.append({
                "rule": f"View TB {plat_name} / bài",
                "actual": "Chưa có dữ liệu",
                "target": f">= {tgt_v:,.0f}",
                "pts": 0.0,
                "status": "Chờ dữ liệu",
            })
        elif avg_v < tgt_v:
            items.append({
                "rule": f"View TB {plat_name} không đạt chuẩn tháng",
                "actual": f"{avg_v:,.0f} ({p_obj.get('source_label', '')})",
                "target": f">= {tgt_v:,.0f}",
                "pts": -1.0,
                "status": "Trừ điểm",
            })
        else:
            items.append({
                "rule": f"View TB {plat_name} đạt chuẩn tháng",
                "actual": f"{avg_v:,.0f} ({p_obj.get('source_label', '')})",
                "target": f">= {tgt_v:,.0f}",
                "pts": 0.0,
                "status": "Đạt",
            })

    # 6. Chỉ số RAW LEAD (L0) & tỷ lệ chuyển đổi L0 -> L1 theo vai trò từng bạn
    if staff_key == "linh":
        if l0_cnt < 15:
            items.append({
                "rule": "RAW LEAD (Contact L0 CMS) < 15 lead/tháng (-3đ chuẩn -2đ bổ sung)",
                "actual": f"{l0_cnt} L0",
                "target": ">= 20 L0",
                "pts": -5.0,
                "status": "Trừ điểm",
            })
        elif l0_cnt < 20:
            items.append({
                "rule": "RAW LEAD (Contact L0 CMS) < 20 lead/tháng",
                "actual": f"{l0_cnt} L0",
                "target": ">= 20 L0",
                "pts": -3.0,
                "status": "Trừ điểm",
            })
        else:
            items.append({
                "rule": "RAW LEAD (Contact L0 CMS) đạt >= 20 lead/tháng",
                "actual": f"{l0_cnt} L0",
                "target": ">= 20 L0",
                "pts": 0.0,
                "status": "Đạt",
            })
    elif staff_key == "huong":
        if l0_cnt < 20:
            items.append({
                "rule": "Cùng chịu trách nhiệm RAW LEAD kênh Video (< 20 lead/tháng)",
                "actual": f"{l0_cnt} L0",
                "target": ">= 20 L0",
                "pts": -2.0,
                "status": "Trừ điểm",
            })
        else:
            items.append({
                "rule": "RAW LEAD kênh Video đạt >= 20 lead/tháng",
                "actual": f"{l0_cnt} L0",
                "target": ">= 20 L0",
                "pts": 0.0,
                "status": "Đạt",
            })

    if staff_key in ("hang", "linh") and l0_l1_pct > 8.0:
        items.append({
            "rule": "Điểm cộng: Tỷ lệ chuyển đổi L0 -> L1 vượt > 8%",
            "actual": f"{l0_l1_pct}% ({cms_biz['l1_count']}/{l0_cnt})",
            "target": "> 8%",
            "pts": 3.0,
            "status": "Cộng điểm",
        })

    # Viral posts bonus (Linh / Hương: +2đ/bài >50K view, tối đa +4đ)
    viral_total = int(fb_live.get("viral_count") or 0) + int(yt_live.get("viral_count") or 0) + int(tt_live.get("viral_count") or 0)
    if staff_key in ("linh", "huong") and viral_total > 0:
        v_pts = min(4.0, float(viral_total) * 2.0)
        items.append({
            "rule": "Điểm cộng: Bài/video đạt viral (> 50K view)",
            "actual": f"{viral_total} bài",
            "target": ">= 1 bài",
            "pts": v_pts,
            "status": "Cộng điểm",
        })

    auto_deduct = round(sum(x["pts"] for x in items if x["pts"] < 0), 1)
    auto_bonus = round(sum(x["pts"] for x in items if x["pts"] > 0), 1)
    auto_score = max(0.0, round(100.0 + auto_deduct + auto_bonus, 1))
    if auto_score >= 90:
        grade = "XUẤT SẮC"
        kpi_pct = 100.0
    elif auto_score >= 80:
        grade = "TỐT"
        kpi_pct = 90.0
    elif auto_score >= 70:
        grade = "ĐẠT"
        kpi_pct = 80.0
    else:
        grade = "CHƯA ĐẠT"
        kpi_pct = 0.0

    return {
        "auto_deduct": auto_deduct,
        "auto_bonus": auto_bonus,
        "auto_score": auto_score,
        "auto_kpi_pct": kpi_pct,
        "auto_grade": grade,
        "auto_items": items,
    }


def run_marketing_p3(
    month: int = 11,
    year: int = 2026,
    force_refresh: bool = False,
    on_progress: Optional[Callable[[str], None]] = None,
) -> Dict[str, Any]:
    def prog(msg: str):
        if on_progress:
            on_progress(msg)

    m_sel = max(1, min(12, int(month or 11)))
    y_sel = max(2024, min(2030, int(year or 2026)))

    # 1. Fetch live CMS business metrics + social platform metrics in parallel/sequence
    prog(f"Đang trích xuất chỉ số thực tế CMS & Nền tảng cho T{m_sel:02d}/{y_sel}...")
    with ThreadPoolExecutor(max_workers=4) as ex:
        f_cms = ex.submit(_fetch_cms_monthly_business_metrics, m_sel, y_sel, force_refresh, None)
        f_fb = ex.submit(_fetch_facebook_monthly_live, m_sel, y_sel, force_refresh)
        f_yt = ex.submit(_fetch_youtube_monthly_live, m_sel, y_sel, force_refresh)
        f_tt = ex.submit(_fetch_tiktok_monthly_live, m_sel, y_sel, force_refresh)
        cms_biz = f_cms.result()
        fb_live = f_fb.result()
        yt_live = f_yt.result()
        tt_live = f_tt.result()

    targets = _read_monthly_p3_targets(m_sel)

    # 2. Build exhaustive live metrics showcase table (matching every question the user asked)
    def _status_vs(val: Optional[float], tgt: float) -> str:
        if val is None or tgt <= 0:
            return "Tham khảo"
        if val >= 1.5 * tgt:
            return "Vượt >150%"
        return "Đạt" if val >= tgt else "Chưa đạt"

    ret_mkt_txt = f"{cms_biz['mkt_retention_pct']}%" if cms_biz.get("mkt_retention_pct") is not None else "-"
    ret_comp_txt = f"{cms_biz['company_retention_pct']}%" if cms_biz.get("company_retention_pct") is not None else "-"
    top_mkt_owners = ", ".join(f"{k}: {v:,.0f} đ" for k, v in list((cms_biz.get("mkt_staff_rev") or {}).items())[:4])

    live_metrics = [
        {
            "metric": "Doanh số (= Lợi nhuận) toàn Công ty trong tháng",
            "source": "CMS Debit chuẩn (DSdebitdonhanghoanthanh)",
            "actual_display": f"{cms_biz['company_revenue_vnd']:,.0f} đ ({cms_biz['company_orders']:,} đơn)",
            "target_display": "Đối chiếu toàn cty",
            "status": "Thực tế CMS",
            "note": f"{cms_biz['company_active_customers']} KH phát sinh đơn | DT tính VIP tham khảo: {cms_biz.get('company_vip_revenue_vnd', 0):,.0f} đ",
        },
        {
            "metric": "Doanh số (= Lợi nhuận) từ Marketing trong tháng",
            "source": "CMS Debit chuẩn (Cột Marketing có gắn tên)",
            "actual_display": f"{cms_biz['mkt_revenue_vnd']:,.0f} đ ({cms_biz['mkt_orders']} đơn)",
            "target_display": f"{targets['target_mkt_revenue']:,.0f} đ",
            "status": _status_vs(cms_biz["mkt_revenue_vnd"], targets["target_mkt_revenue"]),
            "note": top_mkt_owners or "Chưa có đơn gắn Marketing",
        },
        {
            "metric": "Số lượng KH mới Toàn công ty trong tháng",
            "source": "CMS Dashboard & Đơn đầu (-1)",
            "actual_display": f"{cms_biz['company_new_cust_db']} KH (Dashboard) | {cms_biz['company_new_cust_first_order']} đơn -1",
            "target_display": "Theo dõi tăng trưởng",
            "status": "Thực tế CMS",
            "note": "Dashboard = tạo/kích hoạt; đơn -1 = có đơn đầu hoàn thành trong tháng",
        },
        {
            "metric": "Số lượng KH mới từ Marketing trong tháng",
            "source": "CMS (Đơn -1 có gắn Marketing)",
            "actual_display": f"{cms_biz['mkt_new_cust_first_order']} KH mới",
            "target_display": f"{int(targets['target_new_customers'])} KH",
            "status": _status_vs(cms_biz["mkt_new_cust_first_order"], targets["target_new_customers"]),
            "note": "Đơn hoàn thành mã xxx-1 có nhân sự Marketing",
        },
        {
            "metric": "Doanh số (= Lợi nhuận) KH mới tạo ra trong tháng (Toàn cty / MKT)",
            "source": "CMS Debit chuẩn (Đơn KH -1)",
            "actual_display": f"MKT: {cms_biz['mkt_new_cust_rev_vnd']:,.0f} đ | Toàn cty: {cms_biz['company_new_cust_rev_vnd']:,.0f} đ",
            "target_display": f"MKT >= {targets['target_new_mkt_revenue']:,.0f} đ",
            "status": _status_vs(cms_biz["mkt_new_cust_rev_vnd"], targets["target_new_mkt_revenue"]),
            "note": "Tổng Lợi nhuận Debit thực tế từ các KH có đơn đầu tiên (-1) trong tháng",
        },
        {
            "metric": "Tỷ lệ giữ chân Khách hàng",
            "source": "CMS CustomerCareReport (/customerreport/GetCareReport)",
            "actual_display": f"MKT: {ret_mkt_txt} | Toàn cty: {ret_comp_txt}",
            "target_display": f"{targets['target_retention_pct']}%",
            "status": _status_vs(cms_biz.get("mkt_retention_pct"), targets["target_retention_pct"]),
            "note": "Công thức CMS: 100 * KH thân thiết / (KH thân thiết + KH tạm dừng)",
        },
        {
            "metric": "Số L0 mới tạo -> L1 (Chuyển TK chính thức) & Tỷ lệ",
            "source": "CMS SearchRawData & SearchCustomer",
            "actual_display": f"{cms_biz['l0_count']} L0 -> {cms_biz['l1_count']} L1 ({cms_biz['l0_l1_pct']}%)",
            "target_display": ">= 20 L0 | Cộng > 8% L1",
            "status": "Đạt" if cms_biz["l0_count"] >= 20 else "Chưa đạt",
            "note": f"Có đơn L2: {cms_biz['l2_count']} | TB chuyển L0->L1: {cms_biz['avg_days_to_l1'] or '-'} ngày",
        },
        {
            "metric": "View TB Facebook / bài",
            "source": fb_live.get("source_label") or "Meta Graph API",
            "actual_display": f"{fb_live['avg_views']:,.0f} view ({fb_live.get('posts_count', 0)} bài)" if fb_live.get("avg_views") is not None else "Chưa có dữ liệu",
            "target_display": ">= 700 view/bài",
            "status": _status_vs(fb_live.get("avg_views"), 700.0) if fb_live.get("avg_views") is not None else "Chờ dữ liệu",
            "note": f"Followers: {fb_live.get('followers', 0):,} | Tương tác tháng: {fb_live.get('engagements', 0):,}",
        },
        {
            "metric": "View TB YouTube / video",
            "source": yt_live.get("source_label") or "YouTube Live",
            "actual_display": f"{yt_live['avg_views']:,.0f} view ({yt_live.get('video_count', 0)} clip)" if yt_live.get("avg_views") is not None else "Chưa có dữ liệu",
            "target_display": ">= 1,000 view/video",
            "status": _status_vs(yt_live.get("avg_views"), 1000.0) if yt_live.get("avg_views") is not None else "Chờ dữ liệu",
            "note": yt_live.get("api_note", ""),
        },
        {
            "metric": "View TB TikTok / video",
            "source": tt_live.get("source_label") or "TikTok Sheet / Ads",
            "actual_display": f"{tt_live['avg_views']:,.0f} view ({tt_live.get('video_count', 0)} clip)" if tt_live.get("avg_views") is not None else "Chưa có dữ liệu",
            "target_display": ">= 2,000 view/video",
            "status": _status_vs(tt_live.get("avg_views"), 2000.0) if tt_live.get("avg_views") is not None else "Chờ dữ liệu",
            "note": tt_live.get("api_note", ""),
        },
    ]

    # 3. Read Excel P3 sheets (T6..T12) + Compute Auto Score per staff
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

    prog("Đang tính điểm P3 tự động và đối chiếu file Excel Hằng, Linh, Hương...")
    staff_summary: List[Dict[str, Any]] = []
    monthly_matrix: List[Dict[str, Any]] = []

    for spec in staff_specs:
        fp = spec["file"]
        resolved_by_month: Dict[int, Dict[str, Any]] = {}
        if fp.exists():
            wb = openpyxl.load_workbook(fp, data_only=True, read_only=True)
            parsed_sheets: Dict[str, Dict[str, Any]] = {}
            try:
                for sh in spec["sheets"]:
                    if sh in wb.sheetnames:
                        parsed_sheets[sh] = _parse_p3_sheet(wb[sh])
            finally:
                wb.close()

            for mm in range(6, 13):
                chosen_sh = ""
                chosen_data: Optional[Dict[str, Any]] = None
                for sh in spec["sheets"]:
                    pdata = parsed_sheets.get(sh)
                    if pdata and mm in pdata["months"] and pdata["months"][mm]["is_scored"]:
                        chosen_sh = sh
                        chosen_data = pdata["months"][mm]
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

        sel_excel = resolved_by_month.get(m_sel) or {
            "sheet": spec["sheets"][0],
            "total_deduct": 0.0,
            "total_bonus": 0.0,
            "final_score": 100.0,
            "kpi_pct": 100.0,
            "grade": "Chưa chấm",
            "is_scored": False,
            "items": [],
        }

        auto_res = _auto_score_staff_p3(spec["key"], cms_biz, fb_live, yt_live, tt_live, targets)

        staff_summary.append(
            {
                "key": spec["key"],
                "name": spec["name"],
                "role": spec["role"],
                "file_name": fp.name,
                "sheet_used": sel_excel["sheet"],
                "auto_deduct": auto_res["auto_deduct"],
                "auto_bonus": auto_res["auto_bonus"],
                "auto_score": auto_res["auto_score"],
                "auto_kpi_pct": auto_res["auto_kpi_pct"],
                "auto_grade": auto_res["auto_grade"],
                "auto_items": auto_res["auto_items"],
                "is_excel_scored": sel_excel["is_scored"],
                "excel_deduct": sel_excel["total_deduct"],
                "excel_bonus": sel_excel["total_bonus"],
                "excel_score": sel_excel["final_score"],
                "excel_grade": sel_excel["grade"] if sel_excel["is_scored"] else "Chưa chấm",
                "excel_items": sel_excel["items"],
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
                }
                if md
                else None
            )
        monthly_matrix.append(matrix_row)

    DOWNLOADS_DIR.mkdir(parents=True, exist_ok=True)
    ts_str = datetime.now(VN_TZ).strftime("%Y%m%d_%H%M%S")
    csv_name = f"marketing_p3_auto_T{m_sel:02d}_{y_sel}_{ts_str}.csv"
    csv_path = DOWNLOADS_DIR / csv_name
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["PHAN 1: CHI SO THUC TE CMS & NEN TANG", f"T{m_sel:02d}/{y_sel}"])
        w.writerow(["Chi_So", "Nguon", "Thuc_Te", "Muc_Tieu", "Danh_Gia", "Ghi_Chu"])
        for lm in live_metrics:
            w.writerow([lm["metric"], lm["source"], lm["actual_display"], lm["target_display"], lm["status"], lm["note"]])
        w.writerow([])
        w.writerow(["PHAN 2: DIEM P3 TU DONG vs EXCEL CHAM TAY"])
        w.writerow(["Nhan_Su", "Vi_Tri", "Tru_Tu_Dong", "Cong_Tu_Dong", "Diem_P3_Tu_Dong", "Xep_Loai_Tu_Dong", "Diem_Excel", "Trang_Thai_Excel"])
        for s in staff_summary:
            w.writerow([
                s["name"], s["role"], s["auto_deduct"], s["auto_bonus"], s["auto_score"],
                s["auto_grade"], s["excel_score"] if s["is_excel_scored"] else "-", s["excel_grade"],
            ])

    parts = [f"{s['name'].split()[-1]}: {s['auto_score']}đ ({s['auto_grade']})" for s in staff_summary]
    summary = (
        f"P3 Tự động T{m_sel:02d}/{y_sel}: "
        + " | ".join(parts)
        + f" || LN Cty: {cms_biz['company_revenue_vnd']:,.0f} đ | LN MKT: {cms_biz['mkt_revenue_vnd']:,.0f} đ | L0->L1: {cms_biz['l1_count']}/{cms_biz['l0_count']} ({cms_biz['l0_l1_pct']}%)"
    )

    return {
        "month": m_sel,
        "year": y_sel,
        "cms_biz": {k: v for k, v in cms_biz.items() if k != "mkt_staff_rev"},
        "fb_live": fb_live,
        "yt_live": yt_live,
        "tt_live": tt_live,
        "targets": targets,
        "live_metrics": live_metrics,
        "staff_summary": staff_summary,
        "monthly_matrix": monthly_matrix,
        "csv_file": csv_name,
        "summary": summary,
    }
