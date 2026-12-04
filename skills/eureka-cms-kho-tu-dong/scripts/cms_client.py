"""Background HTTP client & reconciliation engine for cms.erktransport.com.

Performs all CMS warehouse operations via authenticated HTTPS requests without
launching any GUI browser or simulating mouse/keyboard clicks.
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple
from urllib.parse import urlencode
from zoneinfo import ZoneInfo

import requests

for _stream in (sys.stdout, sys.stderr):
    if _stream and hasattr(_stream, "reconfigure"):
        try:
            _stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

CMS_BASE_URL = "https://cms.erktransport.com"
TZ_VN = ZoneInfo("Asia/Ho_Chi_Minh")
SESSION_FILE = Path.home() / ".gemini" / "config" / "secrets" / "erk_cms_session.json"
ONEDRIVE_LO_HANG_ROOT = Path(
    r"C:\Users\thuyn\OneDrive - EUREKA TRADE AND IMPORT EXPORT COMPANY LIMITED\Phòng Chứng Từ - Eureka - 1. LÔ HÀNG"
)
ZALO_REPORT_DIR = Path(r"D:\AI AGENT THUY\ZALO REPORT")
DEFAULT_STAFF_ID = 5274  # Trợ lý Kho

ORDER_STATUS_NAMES: Dict[int, str] = {
    0: "Giỏ hàng",
    1: "Chờ báo giá",
    2: "Đang báo giá",
    3: "Đã báo giá",
    4: "Chờ đặt hàng",
    5: "Đang đặt hàng",
    100: "Chờ kế toán",
    6: "Đặt hàng xong",
    7: "Shop phát hàng",
    8: "Về kho TQ",
    9: "Về kho VN",
    10: "Khách nhận hàng",
    11: "Đơn rủi ro",
    12: "Hoàn thành",
    13: "Hoàn thành (L)",
    14: "Chờ hủy",
    15: "Hủy",
}

# Matches customer order codes such as A111-1, F255-13, J1-104, I579-60, G986-345.
# Consolidated truck codes like ERK26-316 have 3+ letters before digits so they do not match.
ORDER_CODE_RE = re.compile(r"(?<![A-Za-z0-9])([A-Za-z]\d{1,4}-\d{1,5})(?![A-Za-z0-9])")
MONTH_DIR_RE = re.compile(r"^(\d{1,2})\.\s*CHỨNG TỪ THÁNG\s*(\d{1,2})", re.IGNORECASE)


class CmsAuthExpiredError(RuntimeError):
    """Raised when the CMS session cookie is missing, expired, or redirected to /account/logon."""


class CmsApiError(RuntimeError):
    """Raised when a CMS endpoint returns an unexpected HTTP or non-JSON response."""


def _get(mapping: Any, *keys: str, default: Any = None) -> Any:
    if not isinstance(mapping, dict):
        return default
    for key in keys:
        if key in mapping and mapping[key] is not None:
            return mapping[key]
    return default


def jquery_param_encode(data: Any) -> str:
    """Serialize nested dicts/lists like jQuery $.param() for ASP.NET MVC model binding."""
    pairs: List[Tuple[str, str]] = []

    def _build(prefix: str, value: Any) -> None:
        if isinstance(value, dict):
            for k, v in value.items():
                next_key = f"{prefix}[{k}]" if prefix else str(k)
                _build(next_key, v)
        elif isinstance(value, list):
            for idx, item in enumerate(value):
                if isinstance(item, (dict, list)):
                    _build(f"{prefix}[{idx}]", item)
                else:
                    _build(f"{prefix}[]", item)
        elif isinstance(value, bool):
            pairs.append((prefix, "true" if value else "false"))
        elif value is None:
            pairs.append((prefix, ""))
        else:
            pairs.append((prefix, str(value)))

    _build("", data)
    return urlencode(pairs)


def parse_cms_date(raw: Any) -> Optional[datetime.date]:
    """Parse CMS date values (/Date(ms)/, dd/MM/yyyy, ISO) into datetime.date or None."""
    if raw is None:
        return None
    text = str(raw).strip()
    if not text or text in {"--/--/----", "null", "None"}:
        return None

    m_ms = re.search(r"/Date\((-?\d+)(?:[+-]\d{4})?\)/", text)
    if m_ms:
        ms = int(m_ms.group(1))
        if ms <= 0:
            return None
        dt = datetime.datetime.fromtimestamp(ms / 1000.0, tz=datetime.timezone.utc).astimezone(TZ_VN)
        return dt.date()

    m_dmy = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{4})", text)
    if m_dmy:
        d, m, y = int(m_dmy.group(1)), int(m_dmy.group(2)), int(m_dmy.group(3))
        if y <= 1900:
            return None
        return datetime.date(y, m, d)

    m_iso = re.match(r"^(\d{4})-(\d{1,2})-(\d{1,2})", text)
    if m_iso:
        y, m, d = int(m_iso.group(1)), int(m_iso.group(2)), int(m_iso.group(3))
        if y <= 1900:
            return None
        return datetime.date(y, m, d)

    return None


def _normalize_cookie_header(raw_cookie: str) -> str:
    cleaned = (raw_cookie or "").strip()
    if cleaned.lower().startswith("cookie:"):
        cleaned = cleaned[7:].strip()
    return cleaned


def load_session_cookie() -> str:
    env_cookie = _normalize_cookie_header(os.environ.get("ERK_CMS_COOKIE", ""))
    if env_cookie:
        return env_cookie
    if SESSION_FILE.exists():
        try:
            payload = json.loads(SESSION_FILE.read_text(encoding="utf-8"))
            return _normalize_cookie_header(str(payload.get("cookie", "")))
        except Exception:
            return ""
    return ""


def build_http_session(cookie_override: Optional[str] = None) -> requests.Session:
    cookie_str = _normalize_cookie_header(cookie_override) if cookie_override else load_session_cookie()
    if not cookie_str:
        raise CmsAuthExpiredError(
            "Chưa có cookie phiên đăng nhập CMS. Vui lòng đăng nhập https://cms.erktransport.com "
            "trên trình duyệt và lưu Cookie qua cms_set_session_cookie / set-cookie."
        )
    sess = requests.Session()
    sess.headers.update(
        {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
            ),
            "Accept": "application/json, text/javascript, */*; q=0.01",
            "X-Requested-With": "XMLHttpRequest",
            "Referer": f"{CMS_BASE_URL}/warehouse/warehouse",
            "Origin": CMS_BASE_URL,
            "Cookie": cookie_str,
        }
    )
    return sess


def _post_json(
    sess: requests.Session,
    path: str,
    data: Optional[Dict[str, Any]] = None,
    timeout: int = 30,
) -> Any:
    url = f"{CMS_BASE_URL}{path}"
    body = jquery_param_encode(data or {})
    resp = sess.post(
        url,
        data=body,
        headers={"Content-Type": "application/x-www-form-urlencoded; charset=UTF-8"},
        allow_redirects=False,
        timeout=timeout,
    )
    if resp.status_code in (301, 302, 303, 307, 308):
        loc = resp.headers.get("Location", "")
        if "logon" in loc.lower() or "login" in loc.lower():
            raise CmsAuthExpiredError(f"Phiên đăng nhập CMS đã hết hạn (redirect tới {loc}).")
        raise CmsApiError(f"HTTP {resp.status_code} redirect không mong đợi tại {path}: {loc}")

    if resp.status_code in (401, 403):
        raise CmsAuthExpiredError(f"Phiên đăng nhập CMS bị từ chối (HTTP {resp.status_code}).")

    text = resp.text or ""
    lowered = text[:2000].lower()
    if "/account/logon" in lowered or "g-recaptcha" in lowered or "đăng nhập- cms" in lowered:
        raise CmsAuthExpiredError("Phiên đăng nhập CMS đã hết hạn (CMS trả về trang đăng nhập/reCAPTCHA).")

    if resp.status_code != 200:
        raise CmsApiError(f"HTTP {resp.status_code} tại {path}: {text[:300]}")

    try:
        return resp.json()
    except Exception as exc:
        raise CmsApiError(f"Phản hồi không phải JSON tại {path}: {text[:300]}") from exc


def check_session(cookie_override: Optional[str] = None) -> Dict[str, Any]:
    try:
        sess = build_http_session(cookie_override)
        result = _post_json(sess, "/Package/GetListStatus", {})
        if not isinstance(result, list):
            return {"ok": False, "error": "UNEXPECTED_RESPONSE", "detail": str(result)[:300]}
        summary = {}
        for item in result:
            name = _get(item, "Name", "name", "Text", "text")
            sid = _get(item, "Id", "id", "Value", "value")
            cnt = _get(item, "Total", "total", "Count", "count")
            if sid is not None:
                summary[str(sid)] = {"name": name, "count": cnt}
        return {"ok": True, "status_count": len(result), "statuses": summary}
    except CmsAuthExpiredError as exc:
        return {"ok": False, "error": "AUTH_EXPIRED", "message": str(exc)}
    except Exception as exc:
        return {"ok": False, "error": "ERROR", "message": str(exc)}


def save_session_cookie(cookie_str: str) -> Dict[str, Any]:
    cleaned = _normalize_cookie_header(cookie_str)
    if not cleaned:
        return {"ok": False, "error": "EMPTY_COOKIE", "message": "Chuỗi cookie trống."}

    check = check_session(cookie_override=cleaned)
    if not check.get("ok"):
        return check

    SESSION_FILE.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "cookie": cleaned,
        "updated_at": datetime.datetime.now(TZ_VN).isoformat(),
    }
    SESSION_FILE.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return {
        "ok": True,
        "message": "Đã lưu và xác thực cookie CMS thành công.",
        "session_file": str(SESSION_FILE),
        "status_count": check.get("status_count"),
    }


def _target_year_month_pairs(
    year: Optional[int],
    lookback_months: int,
    months: Optional[List[int]],
) -> List[Tuple[int, int]]:
    now = datetime.datetime.now(TZ_VN)
    if months:
        y = year or now.year
        return [(y, int(m)) for m in months]

    if year is not None and year != now.year:
        start_m = max(1, 12 - max(1, lookback_months) + 1)
        return [(year, m) for m in range(start_m, 13)]

    pairs: List[Tuple[int, int]] = []
    cur_y, cur_m = now.year, now.month
    for offset in range(max(1, lookback_months)):
        m = cur_m - offset
        y = cur_y
        while m <= 0:
            m += 12
            y -= 1
        pairs.append((y, m))
    return sorted(set(pairs))


def scan_onedrive_done_orders(
    year: Optional[int] = None,
    lookback_months: int = 2,
    months: Optional[List[int]] = None,
    base_dir: Optional[str] = None,
) -> Dict[str, Any]:
    """Scan OneDrive DONE folders and extract unique customer order codes (e.g., A111-1)."""
    root = Path(base_dir) if base_dir else ONEDRIVE_LO_HANG_ROOT
    if not root.exists():
        return {"ok": False, "error": "ONEDRIVE_ROOT_MISSING", "message": f"Không tìm thấy thư mục: {root}"}

    ym_pairs = _target_year_month_pairs(year, lookback_months, months)
    scanned_done_dirs: List[str] = []
    orders_map: Dict[str, Dict[str, Any]] = {}

    for y, m in ym_pairs:
        year_dir = root / str(y)
        if not year_dir.is_dir():
            continue
        for month_dir in sorted(year_dir.iterdir()):
            if not month_dir.is_dir():
                continue
            mm = MONTH_DIR_RE.match(month_dir.name)
            if not mm or int(mm.group(1)) != m:
                continue
            done_dir = month_dir / "DONE"
            if not done_dir.is_dir():
                continue
            scanned_done_dirs.append(str(done_dir))

            for entry in sorted(done_dir.iterdir()):
                if not entry.is_dir():
                    continue
                candidates: List[Path] = [entry]
                # Consolidated trucks (e.g., ERK26-316 ...) contain per-customer order subfolders.
                try:
                    for sub in sorted(entry.iterdir()):
                        if sub.is_dir():
                            candidates.append(sub)
                except OSError:
                    pass

                for folder in candidates:
                    found_codes = ORDER_CODE_RE.findall(folder.name)
                    for raw_code in found_codes:
                        code = raw_code.upper()
                        if code not in orders_map:
                            orders_map[code] = {
                                "order_code": code,
                                "year": y,
                                "month": m,
                                "month_folder": month_dir.name,
                                "folder_name": folder.name,
                                "full_path": str(folder),
                            }

    ordered = [orders_map[k] for k in sorted(orders_map.keys())]
    return {
        "ok": True,
        "root": str(root),
        "scanned_done_dirs": scanned_done_dirs,
        "total_orders": len(ordered),
        "orders": ordered,
    }


def _extract_packages_from_all_package(result: Dict[str, Any]) -> List[Dict[str, Any]]:
    pkgs: List[Dict[str, Any]] = []
    for car in _get(result, "listGrCar", "ListGrCar", default=[]) or []:
        car_id = _get(car, "Id", "id")
        car_code = _get(car, "Name", "Code", "CarCode", default="")
        car_eta = _get(car, "EtaDate", "ETA", "Eta", "eta", "TimeCome", "DateCome", default=None)
        for fs in _get(car, "ListFileSys", "ListFileSysMeta", "listFileSys", "listFileSysMeta", default=[]) or []:
            for wallet in _get(fs, "ListWallet", "ListWalletMeta", "listWallet", "listWalletMeta", default=[]) or []:
                for pkg in _get(wallet, "ListPackage", "ListPackageMeta", "listPackage", "listPackageMeta", default=[]) or []:
                    item = dict(pkg)
                    if not _get(item, "CarId", "carId") and car_id:
                        item["CarId"] = car_id
                    item["_car_code"] = car_code
                    item["_car_eta"] = car_eta
                    pkgs.append(item)
    return pkgs


def _extract_packages_from_vn_package(result: Dict[str, Any]) -> List[Dict[str, Any]]:
    pkgs: List[Dict[str, Any]] = []
    for cus_group in _get(result, "listgroupWarehouseVN", "ListgroupWarehouseVN", default=[]) or []:
        for ord_group in _get(cus_group, "LstOrderPackage", "lstOrderPackage", default=[]) or []:
            header = _get(ord_group, "OrderHeader", "orderHeader", default={}) or {}
            ord_id = _get(header, "OrderId", "orderId")
            ord_code = _get(header, "OrderCode", "orderCode", default="")
            for pkg in _get(ord_group, "LstPackage", "lstPackage", default=[]) or []:
                item = dict(pkg)
                if not _get(item, "OrderId", "orderId") and ord_id:
                    item["OrderId"] = ord_id
                if not _get(item, "OrderCode", "orderCode") and ord_code:
                    item["OrderCode"] = ord_code
                pkgs.append(item)
    return pkgs


def _extract_deliveries_from_list(result: Dict[str, Any]) -> List[Dict[str, Any]]:
    deliveries: List[Dict[str, Any]] = []
    for grp in _get(result, "lstGroupDeliveryWarehouse", "LstGroupDeliveryWarehouse", default=[]) or []:
        for item in _get(grp, "LstGroupDeliveryPackage", "lstGroupDeliveryPackage", default=[]) or []:
            d_info = _get(item, "DeliveryInfo", "deliveryInfo", default={}) or {}
            lst_pkg = _get(item, "LstPackage", "lstPackage", default=[]) or []
            deliveries.append({"delivery_info": d_info, "packages": lst_pkg})
    return deliveries


def _base_filter_payload(keyword: str, status: int, page_size: int = 500) -> Dict[str, Any]:
    return {
        "page": 1,
        "pageSize": page_size,
        "pagesize": page_size,
        "keyword": keyword,
        "status": status,
        "fromDate": "",
        "toDate": "",
        "customerId": "",
        "officeId": "",
        "quoteOfficeId": "",
        "wareHouseId": "",
        "wareHouseChinaId": "",
        "carId": "",
        "markId": "",
        "nocode": False,
        "partner": "",
        "check": False,
        "userId": "",
        "quoteId": "",
        "businessType": "",
        "warehouseCDId": "",
        "checkDelivery": False,
        "checkIsAuditService": False,
        "checkIsPackingService": False,
        "checkIsFragile": False,
        "perfectDelivery": False,
    }


def lookup_order_in_cms(
    sess: requests.Session,
    order_code: str,
    include_deliveries: bool = False,
) -> Dict[str, Any]:
    """Look up an exact order code across CMS warehouse statuses."""
    target = order_code.strip().upper()
    matched_packages: Dict[int, Dict[str, Any]] = {}
    matched_deliveries: Dict[int, Dict[str, Any]] = {}

    # 1. Primary search across status=-1 (covers statuses 0..19 in GetAllPackage)
    res_all = _post_json(sess, "/Warehouse/GetAllPackage", _base_filter_payload(target, status=-1, page_size=100))
    for pkg in _extract_packages_from_all_package(res_all):
        oc = str(_get(pkg, "OrderCode", "orderCode", default="")).strip().upper()
        if oc != target:
            continue
        pid = _get(pkg, "Id", "id")
        if pid is not None:
            matched_packages[int(pid)] = {
                "id": int(pid),
                "code": _get(pkg, "Code", "code", default=""),
                "order_id": _get(pkg, "OrderId", "orderId"),
                "order_code": oc,
                "car_id": _get(pkg, "CarId", "carId"),
                "car_name": pkg.get("_car_code", ""),
                "status": int(_get(pkg, "Status", "status", default=-1)),
                "status_name": _get(pkg, "StatusView", "StatusName", "statusName", default=""),
            }

    # 2. If still empty after status=-1, run lightweight safety check on 16 & 17 delivery views
    if not matched_packages:
        res_del16 = _post_json(
            sess, "/Warehouse/GetListDeliveryWarehouse", _base_filter_payload(target, status=16, page_size=20)
        )
        for d in _extract_deliveries_from_list(res_del16):
            d_info = d["delivery_info"]
            d_id = _get(d_info, "DeliveryId", "deliveryId", "Id", "id")
            d_code = _get(d_info, "DeliveryCode", "deliveryCode", default="")
            d_oc = str(_get(d_info, "OrderCode", "orderCode", default="")).strip().upper()
            pkg_list = d["packages"]
            matches_order = (d_oc == target) or any(
                str(_get(p, "OrderCode", "orderCode", default="")).strip().upper() == target
                for p in pkg_list
            )
            if not matches_order:
                continue
            if d_id is not None:
                matched_deliveries[int(d_id)] = {
                    "delivery_id": int(d_id),
                    "delivery_code": d_code,
                    "status": int(_get(d_info, "Status", "status", default=16)),
                    "order_code": d_oc or target,
                }
            for p in pkg_list:
                pid = _get(p, "Id", "id")
                oc = str(_get(p, "OrderCode", "orderCode", default=d_oc or target)).strip().upper()
                if pid is not None and oc == target:
                    matched_packages[int(pid)] = {
                        "id": int(pid),
                        "code": _get(p, "Code", "code", default=""),
                        "order_id": _get(p, "OrderId", "orderId", default=_get(d_info, "OrderId", "orderId")),
                        "order_code": oc,
                        "status": int(_get(p, "Status", "status", default=16)),
                        "status_name": _get(p, "StatusView", "StatusName", "statusName", default="16. Đã trả hàng"),
                    }

    if not matched_packages:
        res_fin = _post_json(
            sess, "/Warehouse/GetListDeliveryFinishWarehouse", _base_filter_payload(target, status=17, page_size=20)
        )
        for d in _extract_deliveries_from_list(res_fin):
            d_info = d["delivery_info"]
            d_id = _get(d_info, "DeliveryId", "deliveryId", "Id", "id")
            d_code = _get(d_info, "DeliveryCode", "deliveryCode", default="")
            d_oc = str(_get(d_info, "OrderCode", "orderCode", default="")).strip().upper()
            pkg_list = d["packages"]
            matches_order = (d_oc == target) or any(
                str(_get(p, "OrderCode", "orderCode", default="")).strip().upper() == target
                for p in pkg_list
            )
            if not matches_order:
                continue
            if d_id is not None:
                matched_deliveries[int(d_id)] = {
                    "delivery_id": int(d_id),
                    "delivery_code": d_code,
                    "status": 17,
                    "order_code": d_oc or target,
                }
            for p in pkg_list:
                pid = _get(p, "Id", "id")
                oc = str(_get(p, "OrderCode", "orderCode", default=d_oc or target)).strip().upper()
                if pid is not None and oc == target:
                    matched_packages[int(pid)] = {
                        "id": int(pid),
                        "code": _get(p, "Code", "code", default=""),
                        "order_id": _get(p, "OrderId", "orderId", default=_get(d_info, "OrderId", "orderId")),
                        "order_code": oc,
                        "status": int(_get(p, "Status", "status", default=17)),
                        "status_name": _get(p, "StatusView", "StatusName", "statusName", default="17. Hoàn thành"),
                    }

    if include_deliveries or any(p["status"] in (14, 15) for p in matched_packages.values()):
        for st in (14, 15, 16):
            res_del = _post_json(
                sess, "/Warehouse/GetListDeliveryWarehouse", _base_filter_payload(target, status=st, page_size=20)
            )
            for d in _extract_deliveries_from_list(res_del):
                d_info = d["delivery_info"]
                d_id = _get(d_info, "DeliveryId", "deliveryId", "Id", "id")
                d_code = _get(d_info, "DeliveryCode", "deliveryCode", default="")
                d_oc = str(_get(d_info, "OrderCode", "orderCode", default="")).strip().upper()
                pkg_list = d["packages"]
                matches_order = (d_oc == target) or any(
                    str(_get(p, "OrderCode", "orderCode", default="")).strip().upper() == target
                    for p in pkg_list
                )
                if matches_order and d_id is not None:
                    matched_deliveries[int(d_id)] = {
                        "delivery_id": int(d_id),
                        "delivery_code": d_code,
                        "status": int(_get(d_info, "Status", "status", default=st)),
                        "order_code": d_oc or target,
                    }

    pkgs = list(matched_packages.values())
    deliveries = list(matched_deliveries.values())
    if not pkgs and not deliveries:
        state = "NOT_FOUND_IN_WAREHOUSE"
    else:
        statuses = {p["status"] for p in pkgs} | {d["status"] for d in deliveries}
        if statuses and statuses.issubset({16, 17}):
            state = "DONE_ON_CMS"
        elif any(1 <= s <= 15 for s in statuses):
            state = "PENDING_ON_CMS"
        else:
            state = "INACTIVE_ON_CMS"

    return {
        "order_code": target,
        "state": state,
        "packages": pkgs,
        "deliveries": deliveries,
    }


def get_car_declaration_info(
    sess: requests.Session,
    car_id: Any,
    cache: Optional[Dict[int, Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Check how many declarations (ListFileSys / lô hàng) belong to a CarId on status=-1."""
    if not car_id or int(car_id) <= 0:
        return {
            "car_id": None,
            "car_name": "",
            "declaration_count": 0,
            "declaration_codes": [],
            "is_multi_declaration": False,
        }

    cid = int(car_id)
    if cache is not None and cid in cache:
        return cache[cid]

    payload = _base_filter_payload("", status=-1, page_size=500)
    payload["carId"] = cid
    res = _post_json(sess, "/Warehouse/GetAllPackage", payload)
    cars = _get(res, "listGrCar", "ListGrCar", default=[]) or []

    target_car = None
    for c in cars:
        if _get(c, "Id", "id") == cid:
            target_car = c
            break
    if target_car is None and len(cars) == 1:
        target_car = cars[0]

    fs_list = (
        _get(target_car, "ListFileSys", "ListFileSysMeta", "listFileSys", "listFileSysMeta", default=[]) or []
        if target_car
        else []
    )
    unique_ids = {_get(f, "Id", "id") for f in fs_list if _get(f, "Id", "id") is not None}
    decl_count = len(unique_ids) if unique_ids else len(fs_list)
    decl_codes = [str(_get(f, "Code", "code", default="")) for f in fs_list if _get(f, "Code", "code")]
    car_name = str(_get(target_car, "Name", "Code", "CarCode", default="")) if target_car else ""

    info = {
        "car_id": cid,
        "car_name": car_name,
        "declaration_count": decl_count,
        "declaration_codes": decl_codes,
        "is_multi_declaration": decl_count > 1,
    }
    if cache is not None:
        cache[cid] = info
    return info


def check_order_multi_declaration(
    sess: requests.Session,
    packages: List[Dict[str, Any]],
    car_cache: Optional[Dict[int, Dict[str, Any]]] = None,
) -> Optional[Dict[str, Any]]:
    """Return car info if any active package (status 1..15) sits in a multi-declaration truck."""
    seen_cars: set[int] = set()
    for p in packages:
        if not (1 <= int(p.get("status", -1)) <= 15):
            continue
        cid = p.get("car_id")
        if not cid or int(cid) <= 0 or int(cid) in seen_cars:
            continue
        seen_cars.add(int(cid))
        info = get_car_declaration_info(sess, int(cid), cache=car_cache)
        if info.get("is_multi_declaration"):
            return info
    return None


def _find_order_deliveries(sess: requests.Session, order_code: str, statuses: Iterable[int] = (14, 15)) -> List[Dict[str, Any]]:
    target = order_code.strip().upper()
    found: List[Dict[str, Any]] = []
    for st in statuses:
        res = _post_json(sess, "/Warehouse/GetListDeliveryWarehouse", _base_filter_payload(target, status=st, page_size=50))
        for d in _extract_deliveries_from_list(res):
            d_info = d["delivery_info"]
            d_oc = str(_get(d_info, "OrderCode", "orderCode", default="")).strip().upper()
            pkg_list = d["packages"]
            if (d_oc == target) or any(
                str(_get(p, "OrderCode", "orderCode", default="")).strip().upper() == target for p in pkg_list
            ):
                d_id = _get(d_info, "DeliveryId", "deliveryId", "Id", "id")
                if d_id is not None:
                    found.append(
                        {
                            "delivery_id": int(d_id),
                            "delivery_code": _get(d_info, "DeliveryCode", "deliveryCode", default=""),
                            "status": st,
                        }
                    )
    return found


def transition_order_packages_to_status16(
    sess: requests.Session,
    order_info: Dict[str, Any],
    staff_id: int = DEFAULT_STAFF_ID,
) -> Dict[str, Any]:
    """Move an order's active packages (1..15) strictly isolated all the way to 16. Đã trả hàng."""
    order_code = order_info["order_code"]
    target_pkgs = [p for p in order_info.get("packages", []) if 1 <= p["status"] <= 15]
    target_pkg_ids = {p["id"] for p in target_pkgs}
    steps_log: List[str] = []
    created_delivery_codes: List[str] = []
    errors: List[str] = []

    # Step A: Move packages in statuses 1..10, 12, 13 -> 11. Trong kho HN
    pre_hn = [p for p in target_pkgs if p["status"] in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13)]
    by_old_status: Dict[int, List[int]] = {}
    for p in pre_hn:
        by_old_status.setdefault(p["status"], []).append(p["id"])

    moved_to_11_ids: set[int] = {p["id"] for p in target_pkgs if p["status"] == 11}
    for old_st, pids in sorted(by_old_status.items()):
        id_text = ";" + ";".join(str(x) for x in pids) + ";"
        res = _post_json(
            sess,
            "/package/ShipWayPackage",
            {"lstPackage": id_text, "statusnew": 11, "statusold": old_st},
        )
        code = int(_get(res, "code", "Code", default=0))
        text = str(_get(res, "text", "Text", "msg", default=""))
        if code > 0:
            moved_to_11_ids.update(pids)
            steps_log.append(f"ShipWayPackage {old_st}->11 ({len(pids)} kiện): {text}")
        else:
            errors.append(f"Lỗi chuyển {old_st}->11 ({pids}): {text}")

    # Step B: For packages now at status 11, create isolated delivery notes
    if moved_to_11_ids:
        by_order_id: Dict[int, List[int]] = {}
        for p in target_pkgs:
            if p["id"] in moved_to_11_ids and p.get("order_id"):
                by_order_id.setdefault(int(p["order_id"]), []).append(p["id"])

        for oid, pids in by_order_id.items():
            detail = _post_json(sess, "/Delivery/DeliveryDetail", {"orderId": oid, "status": 11})
            if not _get(detail, "status", default=False):
                errors.append(f"DeliveryDetail thất bại cho orderId={oid}: {detail}")
                continue
            show = _get(detail, "showCreateNewDelivery", default={}) or {}
            del_hdr = _get(show, "Delivery", default={}) or {}
            all_del_pkgs = _get(show, "LstPackageDelivery", default=[]) or []

            # STRICT ISOLATION: only keep our target package IDs
            isolated_pkgs = [p for p in all_del_pkgs if int(_get(p, "Id", "id", default=-1)) in set(pids)]
            if not isolated_pkgs:
                errors.append(f"Không tìm thấy kiện mục tiêu trong DeliveryDetail orderId={oid}")
                continue

            payload = {
                "orderId": oid,
                "priceShip": 0,
                "note": "",
                "lstPackage": isolated_pkgs,
                "userId": staff_id,
                "debit": _get(del_hdr, "MissingDelivery", default=0),
                "status": 11,
                "timeview": _get(detail, "timeview", default=""),
            }
            created = _post_json(sess, "/Delivery/CreateNewDelivery", payload)
            c_code = int(_get(created, "code", "Code", default=0))
            c_text = str(_get(created, "text", "Text", default=""))
            if c_code > 0:
                noti = _get(created, "noti")
                if isinstance(noti, dict):
                    d_code = _get(noti, "deliveryCode", "DeliveryCode")
                    if d_code:
                        created_delivery_codes.append(str(d_code))
                    try:
                        _post_json(sess, "/Delivery/SendNotiDelivery", {"noti": noti})
                    except Exception:
                        pass
                lst_hist = _get(created, "lstHistory")
                if lst_hist:
                    try:
                        _post_json(sess, "/Delivery/SavePackageHistory", {"history": lst_hist})
                    except Exception:
                        pass
                steps_log.append(f"CreateNewDelivery (orderId={oid}): {c_text}")
            else:
                errors.append(f"CreateNewDelivery lỗi (orderId={oid}): {c_text}")

    # Step C: Transition delivery notes for this order from 14 / 15 -> 16. Đã trả hàng
    deliveries_to_move = _find_order_deliveries(sess, order_code, statuses=(14, 15))
    transitioned_deliveries: List[str] = []
    for d in deliveries_to_move:
        did = d["delivery_id"]
        dcode = d["delivery_code"] or str(did)
        info = _post_json(sess, "/warehouse/GetPackageStatusDeliveryId", {"deliveryId": did})
        lst_pkg = _get(info, "lstPackage", "LstPackage", default=[]) or []
        # Verify isolation: only packages of this order / target IDs
        valid_ids = [
            int(_get(p, "Id", "id"))
            for p in lst_pkg
            if _get(p, "Id", "id") is not None
            and (
                not target_pkg_ids
                or int(_get(p, "Id", "id")) in target_pkg_ids
                or str(_get(p, "OrderCode", "orderCode", default="")).strip().upper() == order_code
            )
        ]
        if not valid_ids:
            errors.append(f"Phiếu {dcode} (id={did}) không chứa kiện hợp lệ của đơn {order_code}")
            continue

        id_text = ";" + ";".join(str(x) for x in valid_ids) + ";"
        res16 = _post_json(sess, "/package/ShipWayPackageDelivery", {"lstPackage": id_text, "status": 16})
        if _get(res16, "status", default=False):
            transitioned_deliveries.append(dcode)
            steps_log.append(f"Phiếu {dcode} -> 16: {_get(res16, 'msg', default='OK')}")
            list_info = _get(res16, "listInfo")
            if list_info:
                try:
                    _post_json(sess, "/order/SendDebitMail", {"listInfo": list_info})
                except Exception:
                    pass
        elif d["status"] == 14:
            # Fallback 14 -> 15 -> 16 if CMS blocks direct 14 -> 16
            res15 = _post_json(sess, "/package/ShipWayPackageDelivery", {"lstPackage": id_text, "status": 15})
            if _get(res15, "status", default=False):
                res16_retry = _post_json(sess, "/package/ShipWayPackageDelivery", {"lstPackage": id_text, "status": 16})
                if _get(res16_retry, "status", default=False):
                    transitioned_deliveries.append(dcode)
                    steps_log.append(f"Phiếu {dcode} (14->15->16): {_get(res16_retry, 'msg', default='OK')}")
                else:
                    errors.append(f"Phiếu {dcode} lỗi 15->16: {_get(res16_retry, 'msg', default=res16_retry)}")
            else:
                errors.append(f"Phiếu {dcode} lỗi ->16/15: {_get(res16, 'msg', default=res16)}")
        else:
            errors.append(f"Phiếu {dcode} lỗi ->16: {_get(res16, 'msg', default=res16)}")

    verified_after = lookup_order_in_cms(sess, order_code)
    return {
        "order_code": order_code,
        "ok": len(errors) == 0 and verified_after["state"] == "DONE_ON_CMS",
        "final_state": verified_after["state"],
        "created_delivery_codes": created_delivery_codes,
        "transitioned_deliveries": transitioned_deliveries,
        "steps_log": steps_log,
        "errors": errors,
    }


def send_telegram_alert(text: str) -> bool:
    if str(ZALO_REPORT_DIR) not in sys.path:
        sys.path.insert(0, str(ZALO_REPORT_DIR))
    from core.zalo_sender import send_telegram_message

    return bool(send_telegram_message(text, target_chat="Eureka CMS Kho"))


def _order_search_payload(keyword: str) -> Dict[str, Any]:
    return {
        "page": 1,
        "pageSize": 20,
        "keyword": keyword,
        "status": -1,
        "fromDate": "",
        "toDate": "",
        "userId": "",
        "marketingId": "",
        "customerId": "",
        "officeId": "",
        "userIdSale": "",
        "quoteId": "",
        "cusUserId": "",
        "quoteOfficeId": "",
        "checkExactCode": True,
        "checkPrice": False,
        "listCheckId": "",
        "warehouseCDId": "",
        "supId": "",
        "supConId": "",
    }


def lookup_order_in_order_mgmt(sess: requests.Session, order_code: str) -> Optional[Dict[str, Any]]:
    """Look up an order in QL đơn hàng (Đặt hàng) and inspect its DEBIT / công nợ."""
    target = order_code.strip().upper()
    res = _post_json(sess, "/order/search", _order_search_payload(target))
    obj = _get(res, "objSearch", "ObjSearch", default={}) or {}
    order_list = _get(obj, "OrderList", "orderList", default=[]) or []

    matched = None
    for o in order_list:
        if isinstance(o, dict) and str(_get(o, "Code", "code", default="")).strip().upper() == target:
            matched = o
            break
    if matched is None:
        return None

    oid = int(_get(matched, "Id", "id"))
    status = int(_get(matched, "Status", "status", default=-1))
    debit_res = _post_json(sess, "/order/GetDebitOrder", {"orderId": oid})
    free_res = _post_json(sess, "/order/GetOrderFreeTable", {"orderId": oid})

    debit_total_money = float(_get(debit_res, "totalMoney", "TotalMoney", default=0) or 0)
    debit_net_total = float(_get(debit_res, "total", "Total", default=0) or 0)
    free_total_money = float(_get(free_res, "TotalMoney", "totalMoney", default=0) or 0)
    pay_money = float(_get(free_res, "PayMoney", "payMoney", default=0) or 0)
    debit_remaining = float(_get(free_res, "DebitMoney", "debitMoney", default=0) or 0)
    is_zero_debit = (debit_total_money <= 0) and (free_total_money <= 0)

    return {
        "order_id": oid,
        "order_code": target,
        "status": status,
        "status_name": ORDER_STATUS_NAMES.get(status, f"Trạng thái {status}"),
        "customer_name": str(_get(matched, "CustomerName", "customerName", default="") or ""),
        "business_name": str(_get(matched, "BusinessFullName", "businessFullName", default="") or ""),
        "debit_total_money": debit_total_money,
        "debit_net_total": debit_net_total,
        "free_total_money": free_total_money,
        "pay_money": pay_money,
        "debit_remaining": debit_remaining,
        "is_zero_debit": is_zero_debit,
        "detail_url": f"{CMS_BASE_URL}/order/orderdetail/{oid}",
    }


def transition_order_to_customer_received(
    sess: requests.Session,
    order_mgmt_info: Dict[str, Any],
) -> Dict[str, Any]:
    """Transition an order from QL đơn hàng (1 <= Status < 10) to 10. Khách nhận hàng."""
    oid = int(order_mgmt_info["order_id"])
    order_code = order_mgmt_info["order_code"]
    old_status = int(order_mgmt_info["status"])

    res = _post_json(sess, "/order/changeRecieve", {"id": oid})
    c_code = int(_get(res, "Code", "code", default=0) or 0)
    c_text = str(_get(res, "Text", "text", "msg", default="") or "")
    list_info = _get(res, "listInfo", "ListInfo")
    if c_code > 0 and isinstance(list_info, list) and len(list_info) > 0:
        try:
            _post_json(sess, "/order/SendDebitMail", {"listInfo": list_info})
        except Exception:
            pass

    verified = lookup_order_in_order_mgmt(sess, order_code)
    final_status = verified["status"] if verified else old_status
    ok = (c_code > 0) and (final_status == 10)
    return {
        "order_code": order_code,
        "order_id": oid,
        "old_status": old_status,
        "old_status_name": ORDER_STATUS_NAMES.get(old_status, str(old_status)),
        "final_status": final_status,
        "final_status_name": ORDER_STATUS_NAMES.get(final_status, str(final_status)),
        "ok": ok,
        "message": c_text or ("Đã chuyển Khách nhận hàng" if ok else "Không thể chuyển sang Khách nhận hàng"),
        "detail_url": order_mgmt_info["detail_url"],
        "is_zero_debit": order_mgmt_info["is_zero_debit"],
        "debit_total_money": order_mgmt_info["debit_total_money"],
        "debit_remaining": order_mgmt_info["debit_remaining"],
    }


def sync_onedrive_done_to_status16(
    year: Optional[int] = None,
    lookback_months: int = 2,
    months: Optional[List[int]] = None,
    staff_id: int = DEFAULT_STAFF_ID,
    dry_run: bool = False,
    send_telegram: bool = True,
    base_dir: Optional[str] = None,
) -> Dict[str, Any]:
    """Reconcile OneDrive DONE orders with CMS warehouse, move active ones to 16, and alert missing ones."""
    scan = scan_onedrive_done_orders(
        year=year,
        lookback_months=lookback_months,
        months=months,
        base_dir=base_dir,
    )
    if not scan.get("ok"):
        return scan

    try:
        sess = build_http_session()
        session_probe = _post_json(sess, "/Package/GetListStatus", {})
        if not isinstance(session_probe, list):
            raise CmsAuthExpiredError("Phản hồi kiểm tra phiên CMS không hợp lệ.")
    except CmsAuthExpiredError as exc:
        if send_telegram:
            send_telegram_alert(
                "⚠️ <b>[EUREKA CMS KHO] Hết phiên đăng nhập CMS</b>\n"
                f"Không thể đối chiếu ổ DONE vì: <code>{exc}</code>\n"
                "Vui lòng đăng nhập lại <code>cms.erktransport.com</code> (qua reCAPTCHA) và cập nhật Cookie."
            )
        return {"ok": False, "error": "AUTH_EXPIRED", "message": str(exc), "scan": scan}

    already_done: List[Dict[str, Any]] = []
    pending_orders: List[Dict[str, Any]] = []
    excluded_multi_declaration: List[Dict[str, Any]] = []
    inactive_orders: List[Dict[str, Any]] = []
    missing_orders: List[Dict[str, Any]] = []
    transition_results: List[Dict[str, Any]] = []
    car_cache: Dict[int, Dict[str, Any]] = {}

    tls = threading.local()

    def _worker_lookup(entry: Dict[str, Any]) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        worker_sess = getattr(tls, "sess", None)
        if worker_sess is None:
            worker_sess = build_http_session()
            tls.sess = worker_sess
        return entry, lookup_order_in_cms(worker_sess, entry["order_code"], include_deliveries=False)

    try:
        with ThreadPoolExecutor(max_workers=8) as pool:
            lookups = list(pool.map(_worker_lookup, scan["orders"]))
    except CmsAuthExpiredError as exc:
        if send_telegram:
            send_telegram_alert(
                "⚠️ <b>[EUREKA CMS KHO] Hết phiên đăng nhập CMS</b>\n"
                f"Không thể đối chiếu ổ DONE vì: <code>{exc}</code>\n"
                "Vui lòng đăng nhập lại <code>cms.erktransport.com</code> (qua reCAPTCHA) và cập nhật Cookie."
            )
        return {"ok": False, "error": "AUTH_EXPIRED", "message": str(exc), "scan": scan}

    for entry, lookup in lookups:
        enriched = {**entry, **lookup}
        state = lookup["state"]
        if state == "DONE_ON_CMS":
            already_done.append(enriched)
        elif state == "PENDING_ON_CMS":
            multi_car = check_order_multi_declaration(sess, lookup["packages"], car_cache=car_cache)
            if multi_car is not None:
                enriched["excluded_car"] = multi_car
                excluded_multi_declaration.append(enriched)
                continue
            pending_orders.append(enriched)
            if not dry_run:
                res = transition_order_packages_to_status16(sess, lookup, staff_id=staff_id)
                transition_results.append(res)
        elif state == "INACTIVE_ON_CMS":
            inactive_orders.append(enriched)
        else:
            missing_orders.append(enriched)

    # Reconcile orders missing from CMS warehouse via QL đơn hàng (Đặt hàng)
    order_mgmt_already_done: List[Dict[str, Any]] = []
    order_mgmt_pending: List[Dict[str, Any]] = []
    order_mgmt_inactive: List[Dict[str, Any]] = []
    order_mgmt_transitions: List[Dict[str, Any]] = []
    zero_debit_orders: List[Dict[str, Any]] = []
    not_found_anywhere_orders: List[Dict[str, Any]] = []

    for item in missing_orders:
        om = lookup_order_in_order_mgmt(sess, item["order_code"])
        if om is None:
            not_found_anywhere_orders.append(item)
            continue
        merged = {**item, **om}
        if om["is_zero_debit"] and om["status"] not in (14, 15):
            zero_debit_orders.append(merged)
        if om["status"] in (10, 12, 13):
            order_mgmt_already_done.append(merged)
        elif 1 <= om["status"] < 10:
            order_mgmt_pending.append(merged)
            if not dry_run:
                order_mgmt_transitions.append(transition_order_to_customer_received(sess, om))
        else:
            order_mgmt_inactive.append(merged)

    moved_ok = [r for r in transition_results if r.get("ok")]
    moved_err = [r for r in transition_results if not r.get("ok")]
    om_moved_ok = [r for r in order_mgmt_transitions if r.get("ok")]
    om_moved_err = [r for r in order_mgmt_transitions if not r.get("ok")]

    def _fmt_vnd(val: float) -> str:
        return f"{int(round(val)):,} đ".replace(",", ".")

    telegram_sent = False
    if send_telegram and (
        zero_debit_orders
        or not_found_anywhere_orders
        or moved_err
        or moved_ok
        or om_moved_ok
        or om_moved_err
        or excluded_multi_declaration
        or (dry_run and (pending_orders or order_mgmt_pending))
    ):
        now_str = datetime.datetime.now(TZ_VN).strftime("%d/%m/%Y %H:%M")
        mode_tag = " [DRY-RUN]" if dry_run else ""
        lines = [
            f"📦 <b>[CMS KHO & ĐƠN HÀNG - ĐỐI CHIẾU Ổ DONE]{mode_tag}</b> ({now_str})",
            f"• Quét thư mục DONE: <b>{scan['total_orders']}</b> mã đơn",
            f"• Đã ở kho 16/17: <b>{len(already_done)}</b> | Đã ở QLĐH (10/12/13): <b>{len(order_mgmt_already_done)}</b>",
        ]
        if excluded_multi_declaration:
            lines.append(
                f"• Loại trừ (xe hàng nhiều tờ khai): <b>{len(excluded_multi_declaration)}</b> đơn"
            )
        if dry_run:
            lines.append(
                f"• Cần chuyển kho → 16: <b>{len(pending_orders)}</b> | Cần chuyển QLĐH → Khách nhận hàng: <b>{len(order_mgmt_pending)}</b>"
            )
        else:
            lines.append(
                f"• Kho → 16 thành công: <b>{len(moved_ok)}</b> | QLĐH → Khách nhận hàng thành công: <b>{len(om_moved_ok)}</b>"
            )
            if moved_err or om_moved_err:
                lines.append(f"• Gặp lỗi/vướng: <b>{len(moved_err) + len(om_moved_err)}</b> đơn")

        if zero_debit_orders:
            lines.append(
                f"\n🚨 <b>CẢNH BÁO CÔNG NỢ DEBIT = 0đ ({len(zero_debit_orders)} đơn):</b>"
            )
            for item in zero_debit_orders:
                lines.append(
                    f"- <code>{item['order_code']}</code> | TT: {item['status_name']} | KH: {item['customer_name']} | "
                    f"KD: {item['business_name']} | {item['detail_url']}"
                )

        if moved_ok:
            lines.append("\n✅ <b>Đơn kho đã chuyển sang 16. Đã trả hàng:</b>")
            for item in moved_ok:
                d_codes = ", ".join(item.get("transitioned_deliveries") or item.get("created_delivery_codes") or [])
                suffix = f" (Phiếu: <code>{d_codes}</code>)" if d_codes else ""
                lines.append(f"- <code>{item['order_code']}</code>{suffix}")

        if om_moved_ok:
            lines.append("\n✅ <b>Đơn đặt hàng (chưa qua kho) đã chuyển sang 10. Khách nhận hàng:</b>")
            for item in om_moved_ok:
                debit_txt = _fmt_vnd(item["debit_total_money"]) if item["debit_total_money"] > 0 else "0 đ (⚠️ DEBIT = 0)"
                lines.append(
                    f"- <code>{item['order_code']}</code> ({item['old_status_name']} → {item['final_status_name']}) | "
                    f"Debit: {debit_txt} | {item['detail_url']}"
                )

        if excluded_multi_declaration:
            lines.append("\n⏭️ <b>Đơn bỏ qua do xe hàng có nhiều tờ khai/lô hàng:</b>")
            for item in excluded_multi_declaration:
                ec = item["excluded_car"]
                lines.append(
                    f"- <code>{item['order_code']}</code> (Xe: {ec['car_name']} — {ec['declaration_count']} lô hàng)"
                )

        if not_found_anywhere_orders:
            lines.append(
                f"\n❓ <b>{len(not_found_anywhere_orders)} đơn trong ổ DONE KHÔNG TÌM THẤY cả ở Kho lẫn QL Đơn hàng:</b>"
            )
            for item in not_found_anywhere_orders:
                lines.append(
                    f"- <code>{item['order_code']}</code> ({item['month_folder']} / {item['folder_name']})"
                )

        if moved_err or om_moved_err:
            lines.append("\n⚠️ <b>Đơn gặp lỗi khi chuyển trạng thái:</b>")
            for item in moved_err:
                err_txt = "; ".join(item.get("errors", [])) or "Chưa về trạng thái 16"
                lines.append(f"- <code>{item['order_code']}</code> (Kho): {err_txt}")
            for item in om_moved_err:
                lines.append(
                    f"- <code>{item['order_code']}</code> (QLĐH): {item.get('message')} | {item.get('detail_url')}"
                )

        telegram_sent = send_telegram_alert("\n".join(lines))

    return {
        "ok": True,
        "dry_run": dry_run,
        "scanned_done_dirs": scan["scanned_done_dirs"],
        "total_onedrive_orders": scan["total_orders"],
        "already_done_count": len(already_done),
        "pending_count": len(pending_orders),
        "excluded_multi_declaration_count": len(excluded_multi_declaration),
        "inactive_count": len(inactive_orders),
        "missing_from_warehouse_count": len(missing_orders),
        "order_mgmt_already_done_count": len(order_mgmt_already_done),
        "order_mgmt_pending_count": len(order_mgmt_pending),
        "zero_debit_count": len(zero_debit_orders),
        "not_found_anywhere_count": len(not_found_anywhere_orders),
        "excluded_multi_declaration_orders": [
            {
                "order_code": p["order_code"],
                "statuses": sorted({x["status"] for x in p["packages"]}),
                "package_codes": [x["code"] for x in p["packages"]],
                "car_id": p["excluded_car"]["car_id"],
                "car_name": p["excluded_car"]["car_name"],
                "declaration_count": p["excluded_car"]["declaration_count"],
                "declaration_codes": p["excluded_car"]["declaration_codes"],
            }
            for p in excluded_multi_declaration
        ],
        "zero_debit_orders": [
            {
                "order_code": z["order_code"],
                "order_id": z["order_id"],
                "status": z["status"],
                "status_name": z["status_name"],
                "customer_name": z["customer_name"],
                "business_name": z["business_name"],
                "debit_total_money": z["debit_total_money"],
                "free_total_money": z["free_total_money"],
                "detail_url": z["detail_url"],
                "folder_name": z["folder_name"],
            }
            for z in zero_debit_orders
        ],
        "order_mgmt_pending_orders": [
            {
                "order_code": p["order_code"],
                "order_id": p["order_id"],
                "status": p["status"],
                "status_name": p["status_name"],
                "debit_total_money": p["debit_total_money"],
                "debit_remaining": p["debit_remaining"],
                "is_zero_debit": p["is_zero_debit"],
                "detail_url": p["detail_url"],
            }
            for p in order_mgmt_pending
        ],
        "order_mgmt_already_done_orders": [
            {
                "order_code": a["order_code"],
                "order_id": a["order_id"],
                "status": a["status"],
                "status_name": a["status_name"],
                "debit_total_money": a["debit_total_money"],
                "pay_money": a["pay_money"],
                "debit_remaining": a["debit_remaining"],
                "is_zero_debit": a["is_zero_debit"],
                "detail_url": a["detail_url"],
            }
            for a in order_mgmt_already_done
        ],
        "order_mgmt_transitions": order_mgmt_transitions,
        "not_found_anywhere_orders": [
            {
                "order_code": m["order_code"],
                "month_folder": m["month_folder"],
                "folder_name": m["folder_name"],
                "full_path": m["full_path"],
            }
            for m in not_found_anywhere_orders
        ],
        "pending_orders": [
            {
                "order_code": p["order_code"],
                "statuses": sorted({x["status"] for x in p["packages"]}),
                "package_codes": [x["code"] for x in p["packages"]],
            }
            for p in pending_orders
        ],
        "transition_results": transition_results,
        "telegram_sent": telegram_sent,
    }


def process_status9_eta_overdue(
    staff_id: int = DEFAULT_STAFF_ID,
    dry_run: bool = False,
    send_telegram: bool = False,
) -> Dict[str, Any]:
    """Find status=9 trucks/packages with ETA strictly before today and move them 9 -> 11 -> 16."""
    today = datetime.datetime.now(TZ_VN).date()
    try:
        sess = build_http_session()
        res = _post_json(sess, "/Warehouse/GetAllPackage", _base_filter_payload("", status=9, page_size=500))
    except CmsAuthExpiredError as exc:
        return {"ok": False, "error": "AUTH_EXPIRED", "message": str(exc)}

    overdue_orders: Dict[str, Dict[str, Any]] = {}
    skipped_blank_or_future: List[Dict[str, Any]] = []
    excluded_multi_declaration_cars: List[Dict[str, Any]] = []
    car_cache: Dict[int, Dict[str, Any]] = {}

    for car in _get(res, "listGrCar", "ListGrCar", default=[]) or []:
        car_id = _get(car, "Id", "id")
        car_code = str(_get(car, "Name", "Code", "CarCode", default=""))
        raw_eta = _get(car, "EtaDate", "ETA", "Eta", "eta", "TimeCome", "DateCome", default=None)
        eta_date = parse_cms_date(raw_eta)
        car_pkgs: List[Dict[str, Any]] = []
        for fs in _get(car, "ListFileSys", "ListFileSysMeta", "listFileSys", "listFileSysMeta", default=[]) or []:
            for wallet in _get(fs, "ListWallet", "ListWalletMeta", "listWallet", "listWalletMeta", default=[]) or []:
                for pkg in _get(wallet, "ListPackage", "ListPackageMeta", "listPackage", "listPackageMeta", default=[]) or []:
                    car_pkgs.append(pkg)

        if eta_date is None or eta_date >= today:
            skipped_blank_or_future.append(
                {"car_code": car_code, "eta": str(raw_eta or ""), "package_count": len(car_pkgs)}
            )
            continue

        car_decl = get_car_declaration_info(sess, car_id, cache=car_cache)
        if car_decl.get("is_multi_declaration"):
            excluded_multi_declaration_cars.append(car_decl)
            continue

        for pkg in car_pkgs:
            oc = str(_get(pkg, "OrderCode", "orderCode", default="")).strip().upper()
            pid = _get(pkg, "Id", "id")
            if not oc or pid is None:
                continue
            entry = overdue_orders.setdefault(
                oc, {"order_code": oc, "eta": eta_date.isoformat(), "car_code": car_code, "packages": [], "deliveries": []}
            )
            entry["packages"].append(
                {
                    "id": int(pid),
                    "code": _get(pkg, "Code", "code", default=""),
                    "order_id": _get(pkg, "OrderId", "orderId"),
                    "order_code": oc,
                    "status": int(_get(pkg, "Status", "status", default=9)),
                }
            )

    results: List[Dict[str, Any]] = []
    if not dry_run:
        for info in overdue_orders.values():
            results.append(transition_order_packages_to_status16(sess, info, staff_id=staff_id))

    if send_telegram and (overdue_orders or results):
        lines = [
            f"🚚 <b>[CMS KHO - STATUS 9 QUÁ HẠN ETA]</b> ({today.strftime('%d/%m/%Y')})",
            f"• Đơn có ETA < hôm nay: <b>{len(overdue_orders)}</b>",
            f"• Đã bỏ qua (chưa có ETA / ETA >= hôm nay): <b>{len(skipped_blank_or_future)}</b> xe",
            f"• Loại trừ (xe hàng nhiều tờ khai): <b>{len(excluded_multi_declaration_cars)}</b> xe",
        ]
        if results:
            ok_cnt = sum(1 for r in results if r.get("ok"))
            lines.append(f"• Chuyển sang 16 thành công: <b>{ok_cnt}/{len(results)}</b>")
        send_telegram_alert("\n".join(lines))

    return {
        "ok": True,
        "today": today.isoformat(),
        "dry_run": dry_run,
        "overdue_count": len(overdue_orders),
        "overdue_orders": list(overdue_orders.values()),
        "excluded_multi_declaration_cars": excluded_multi_declaration_cars,
        "skipped_cars": skipped_blank_or_future,
        "transition_results": results,
    }


def _main() -> int:
    parser = argparse.ArgumentParser(description="Eureka CMS Warehouse Background CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("check-session", help="Kiểm tra cookie phiên CMS hiện tại")

    p_cookie = sub.add_parser("set-cookie", help="Lưu và kiểm tra cookie phiên CMS")
    p_cookie.add_argument("--cookie", default="", help="Chuỗi Cookie từ trình duyệt sau khi đăng nhập CMS")
    p_cookie.add_argument("--cookie-file", default="", help="Đường dẫn file text chứa chuỗi Cookie")

    p_scan = sub.add_parser("scan-done", help="Quét các mã đơn hàng trong thư mục DONE trên OneDrive")
    p_scan.add_argument("--year", type=int, default=None)
    p_scan.add_argument("--lookback-months", type=int, default=2)
    p_scan.add_argument("--base-dir", default=None)

    p_sync = sub.add_parser("sync-done", help="Đối chiếu ổ DONE với CMS -> chuyển 16 + gửi cảnh báo Telegram")
    p_sync.add_argument("--year", type=int, default=None)
    p_sync.add_argument("--lookback-months", type=int, default=2)
    p_sync.add_argument("--staff-id", type=int, default=DEFAULT_STAFF_ID)
    p_sync.add_argument("--dry-run", action="store_true")
    p_sync.add_argument("--no-telegram", action="store_true")
    p_sync.add_argument("--base-dir", default=None)

    p_eta = sub.add_parser("sync-status9-eta", help="Xử lý status=9 có ETA trước hôm nay -> 16")
    p_eta.add_argument("--staff-id", type=int, default=DEFAULT_STAFF_ID)
    p_eta.add_argument("--dry-run", action="store_true")
    p_eta.add_argument("--send-telegram", action="store_true")

    args = parser.parse_args()

    if args.cmd == "check-session":
        out = check_session()
    elif args.cmd == "set-cookie":
        raw = args.cookie
        if not raw and args.cookie_file:
            raw = Path(args.cookie_file).read_text(encoding="utf-8")
        out = save_session_cookie(raw)
    elif args.cmd == "scan-done":
        out = scan_onedrive_done_orders(
            year=args.year, lookback_months=args.lookback_months, base_dir=args.base_dir
        )
    elif args.cmd == "sync-done":
        out = sync_onedrive_done_to_status16(
            year=args.year,
            lookback_months=args.lookback_months,
            staff_id=args.staff_id,
            dry_run=args.dry_run,
            send_telegram=not args.no_telegram,
            base_dir=args.base_dir,
        )
    elif args.cmd == "sync-status9-eta":
        out = process_status9_eta_overdue(
            staff_id=args.staff_id,
            dry_run=args.dry_run,
            send_telegram=args.send_telegram,
        )
    else:
        out = {"ok": False, "error": f"Unknown command {args.cmd}"}

    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0 if out.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(_main())
