"""CMS integration layer wrapping both kho_cms_client and erk_cms_client safely."""

from __future__ import annotations

import calendar
import csv
import importlib.util
import re
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

VN_TZ = timezone(timedelta(hours=7))

KHO_CLIENT_PATH = Path(
    r"C:\Users\thuyn\.gemini\config\skills\eureka-cms-kho-tu-dong\scripts\cms_client.py"
)
ERK_CLIENT_PATH = Path(
    r"C:\Users\thuyn\.gemini\antigravity\scratch\mcp-cms-erk\cms_client.py"
)
ZALO_SENDER_PATH = Path(r"D:\AI AGENT THUY\ZALO REPORT\core\zalo_sender.py")
DOWNLOADS_DIR = Path.home() / "Downloads"

_KHO_MOD = None
_ERK_MOD = None


def _load_module(unique_name: str, file_path: Path):
    spec = importlib.util.spec_from_file_location(unique_name, str(file_path))
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Không thể nạp module từ {file_path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[unique_name] = mod
    spec.loader.exec_module(mod)
    return mod


def get_kho_client():
    global _KHO_MOD
    if _KHO_MOD is None:
        _KHO_MOD = _load_module("kho_cms_client", KHO_CLIENT_PATH)
    return _KHO_MOD


def get_erk_module():
    global _ERK_MOD
    if _ERK_MOD is None:
        _ERK_MOD = _load_module("erk_cms_client", ERK_CLIENT_PATH)
    return _ERK_MOD


def check_all_sessions() -> Dict[str, Any]:
    """Check session validity for both warehouse MCP client and read/export MCP client."""
    kho = get_kho_client()
    erk_mod = get_erk_module()

    kho_res = kho.check_session()
    erk_client = erk_mod.CMSClient()
    erk_res = erk_client.check_session()

    kho_ok = bool(kho_res.get("ok"))
    erk_ok = bool(erk_res.get("authenticated"))

    # Self-healing cross-sync if one client's cookie is valid and the other's expired/missing
    if not kho_ok and erk_ok:
        try:
            erk_header = "; ".join(
                f"{c.name}={c.value}" for c in erk_client.session.cookies if getattr(c, "name", None)
            )
            if erk_header:
                healed = kho.save_session_cookie(erk_header)
                if healed.get("ok"):
                    kho_ok = True
                    kho_res = healed
        except Exception:
            pass
    elif kho_ok and not erk_ok:
        try:
            raw_kho = kho.load_session_cookie()
            if raw_kho:
                erk_client.set_cookie_header(raw_kho, persist=True)
                erk_res = erk_client.check_session()
                erk_ok = bool(erk_res.get("authenticated"))
        except Exception:
            pass

    return {
        "authenticated": kho_ok and erk_ok,
        "any_authenticated": kho_ok or erk_ok,
        "warehouse_session": {
            "ok": kho_ok,
            "error": kho_res.get("error", ""),
            "message": kho_res.get("message", ""),
            "status_count": kho_res.get("status_count", 0),
        },
        "read_session": {
            "ok": erk_ok,
            "reason": erk_res.get("reason", ""),
            "status_code": erk_res.get("status_code"),
        },
    }


def sync_session_cookie(cookie_header: str) -> Dict[str, Any]:
    """Save the user-supplied CMS cookie to both session files and verify immediately."""
    raw = (cookie_header or "").strip()
    if not raw:
        return {"ok": False, "error": "EMPTY_COOKIE", "message": "Chuỗi cookie đang trống."}

    kho = get_kho_client()
    erk_mod = get_erk_module()

    kho_res = kho.save_session_cookie(raw)
    erk_client = erk_mod.CMSClient()
    saved_names = erk_client.set_cookie_header(raw, persist=True)
    erk_check = erk_client.check_session()

    kho_ok = bool(kho_res.get("ok"))
    erk_ok = bool(erk_check.get("authenticated"))
    return {
        "ok": kho_ok and erk_ok,
        "warehouse_session": kho_res,
        "read_session": {**erk_check, "saved_cookie_names": saved_names},
    }


def _parse_dotnet_dt(val: Any) -> Optional[datetime]:
    if not val or not isinstance(val, str):
        return None
    m = re.search(r"/Date\((-?\d+)", val)
    if not m:
        return None
    ms = int(m.group(1))
    if ms <= 0:
        return None
    return datetime.fromtimestamp(ms / 1000.0, tz=VN_TZ)


def scan_shop_shipped_overdue(months: int = 2) -> Dict[str, Any]:
    """Scan status=7 (Shop phát hàng) orders overdue > N months with DEBIT > 0 and export CSV."""
    safe_months = max(1, min(int(months), 24))
    kho = get_kho_client()
    sess = kho.build_http_session()

    now = datetime.now(VN_TZ)
    # Approximate N months as 30*N days (or calendar subtraction)
    m_year = now.year
    m_month = now.month - safe_months
    while m_month <= 0:
        m_month += 12
        m_year -= 1
    max_day = calendar.monthrange(m_year, m_month)[1]
    cutoff = datetime(m_year, m_month, min(now.day, max_day), 23, 59, 59, tzinfo=VN_TZ)

    all_orders: List[Dict[str, Any]] = []
    page = 1
    total_rec = 0
    while True:
        res = kho._post_json(
            sess,
            "/order/search",
            {
                "page": page,
                "pageSize": 100,
                "keyword": "",
                "status": 7,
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
                "checkExactCode": False,
                "checkPrice": False,
                "listCheckId": "",
                "warehouseCDId": "",
                "supId": "",
                "supConId": "",
            },
        )
        obj = res.get("objSearch") or {}
        batch = obj.get("OrderList") or []
        total_rec = int(res.get("totalRecord") or 0)
        if not batch:
            break
        all_orders.extend(batch)
        if len(all_orders) >= total_rec or len(batch) < 100:
            break
        page += 1
        if page > 50:
            break

    overdue_targets = []
    for o in all_orders:
        s_dt = _parse_dotnet_dt(o.get("ShopDeliveryDate"))
        o_dt = _parse_dotnet_dt(o.get("OrderDate"))
        c_dt = _parse_dotnet_dt(o.get("CreateDate"))
        ref_dt = s_dt or o_dt or c_dt
        if ref_dt and ref_dt <= cutoff:
            overdue_targets.append((o, s_dt, o_dt, c_dt))

    def _inspect_one(item):
        o, s_dt, o_dt, c_dt = item
        oid = int(o["Id"])
        s = kho.build_http_session()
        d1 = kho._post_json(s, "/order/GetDebitOrder", {"orderId": oid})
        d2 = kho._post_json(s, "/order/GetOrderFreeTable", {"orderId": oid})
        debit_total_money = float(d1.get("totalMoney") or 0)
        debit_net = float(d1.get("total") or 0)
        free_total_money = float(d2.get("TotalMoney") or 0)
        pay_money = float(d2.get("PayMoney") or 0)
        ref_dt = s_dt or o_dt or c_dt
        return {
            "order_id": oid,
            "order_code": o.get("Code") or "",
            "customer_code": o.get("CustomerCode") or "",
            "customer_name": o.get("CustomerName") or "",
            "sale": o.get("BusinessFullName") or "",
            "order_staff": o.get("OrderFullName") or "",
            "shop_delivery_date": s_dt.strftime("%d/%m/%Y") if s_dt else "",
            "order_date": o_dt.strftime("%d/%m/%Y") if o_dt else "",
            "create_date": c_dt.strftime("%d/%m/%Y") if c_dt else "",
            "overdue_days": (now.date() - ref_dt.date()).days if ref_dt else 0,
            "debit_total_money": round(debit_total_money),
            "debit_net": round(debit_net),
            "free_total_money": round(free_total_money),
            "pay_money": round(pay_money),
            "remain_money": round(free_total_money - pay_money),
            "cms_link": f"https://cms.erktransport.com/order/orderdetail/{oid}",
        }

    checked: List[Dict[str, Any]] = []
    if overdue_targets:
        with ThreadPoolExecutor(max_workers=8) as pool:
            futs = [pool.submit(_inspect_one, it) for it in overdue_targets]
            for f in as_completed(futs):
                checked.append(f.result())

    checked.sort(key=lambda x: x["overdue_days"], reverse=True)
    has_debit = [
        r
        for r in checked
        if r["debit_total_money"] > 0 or r["free_total_money"] > 0 or r["debit_net"] > 0
    ]

    by_kh: Dict[str, Dict[str, Any]] = defaultdict(
        lambda: {"customer_code": "", "sale": "", "orders": 0, "unpaid_orders": 0, "debit": 0, "remain": 0}
    )
    for r in has_debit:
        kh = r["customer_code"] or "N/A"
        row = by_kh[kh]
        row["customer_code"] = kh
        row["sale"] = r["sale"]
        row["orders"] += 1
        row["debit"] += r["debit_total_money"]
        row["remain"] += r["remain_money"]
        if r["remain_money"] > 0:
            row["unpaid_orders"] += 1

    by_customer = sorted(by_kh.values(), key=lambda x: (-x["orders"], -x["remain"]))

    DOWNLOADS_DIR.mkdir(parents=True, exist_ok=True)
    out_name = f"Don_Shop_Phat_Hang_Qua_{safe_months}_Thang_Co_Debit_{now.strftime('%Y-%m-%d_%H%M')}.csv"
    out_path = DOWNLOADS_DIR / out_name
    with out_path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "STT",
                "Mã đơn",
                "Mã KH",
                "Tên KH",
                "Sale",
                "NV Đặt hàng",
                "Ngày Shop phát",
                "Số ngày quá hạn",
                "Ngày đặt hàng xong",
                "Tổng Debit (VNĐ)",
                "Tổng Bảng phí (VNĐ)",
                "Đã thanh toán (VNĐ)",
                "Còn nợ (VNĐ)",
                "Link CMS",
            ]
        )
        for i, r in enumerate(has_debit, 1):
            w.writerow(
                [
                    i,
                    r["order_code"],
                    r["customer_code"],
                    r["customer_name"],
                    r["sale"],
                    r["order_staff"],
                    r["shop_delivery_date"],
                    r["overdue_days"],
                    r["order_date"],
                    r["debit_total_money"],
                    r["free_total_money"],
                    r["pay_money"],
                    r["remain_money"],
                    r["cms_link"],
                ]
            )

    return {
        "ok": True,
        "cutoff_date": cutoff.strftime("%d/%m/%Y"),
        "months": safe_months,
        "total_status7": len(all_orders),
        "overdue_count": len(checked),
        "has_debit_count": len(has_debit),
        "unpaid_count": sum(1 for r in has_debit if r["remain_money"] > 0),
        "sum_debit": sum(r["debit_total_money"] for r in has_debit),
        "sum_paid": sum(r["pay_money"] for r in has_debit),
        "sum_remain": sum(r["remain_money"] for r in has_debit),
        "by_customer": by_customer,
        "orders": has_debit,
        "csv_file": out_name,
        "csv_path": str(out_path),
    }


def get_inbound_today(date_str: str = "") -> Dict[str, Any]:
    """Fetch inbound warehouse stats for a given dd/MM/yyyy date (defaults to today)."""
    erk = get_erk_module()
    client = erk.CMSClient()
    target_date = (date_str or "").strip() or erk.today_vn_str()

    all_packages: List[Dict[str, Any]] = []
    total_record = 0
    total_packages = 0
    total_weight = 0.0
    total_volume = 0.0

    for page_idx in range(1, 6):
        raw = client.search_packages(
            keyword="",
            status=-1,
            from_date=target_date,
            to_date=target_date,
            page=page_idx,
            page_size=200,
        )
        if page_idx == 1:
            total_record = erk.safe_int(raw.get("totalRecord"))

        # Flatten
        page_pkgs: List[Dict[str, Any]] = []
        for car in raw.get("listGrCar") or []:
            for lot in car.get("ListFileSys") or []:
                for wallet in lot.get("ListWallet") or []:
                    for pkg in wallet.get("ListPackage") or []:
                        st = erk.safe_int(pkg.get("Status"), -1)
                        page_pkgs.append(
                            {
                                "status": st,
                                "status_name": erk.PACKAGE_STATUS_MAP.get(st, pkg.get("StatusView") or f"Status {st}"),
                                "num_package": erk.safe_int(pkg.get("NumPackage"), 1),
                                "total_weight_kg": erk.safe_float(pkg.get("TotalWeight")),
                                "total_volume_m3": erk.safe_float(pkg.get("TotalVolumn")),
                            }
                        )
        all_packages.extend(page_pkgs)
        total_packages += erk.safe_int(raw.get("totalPackage"))
        total_weight += erk.safe_float(raw.get("totalWeight"))
        total_volume += erk.safe_float(raw.get("totalVolumn"))
        if len(all_packages) >= total_record or not page_pkgs:
            break

    by_status: Dict[str, Dict[str, Any]] = {}
    for p in all_packages:
        lbl = p["status_name"]
        b = by_status.setdefault(lbl, {"status_name": lbl, "records": 0, "packages": 0, "weight_kg": 0.0, "volume_m3": 0.0})
        b["records"] += 1
        b["packages"] += p["num_package"]
        b["weight_kg"] = round(b["weight_kg"] + p["total_weight_kg"], 2)
        b["volume_m3"] = round(b["volume_m3"] + p["total_volume_m3"], 4)

    global_counts = []
    try:
        global_counts = [
            {"status": it.get("Value"), "name": it.get("Text"), "count": it.get("Count")}
            for it in client.get_package_status_counts()
        ]
    except Exception:
        pass

    return {
        "ok": True,
        "date": target_date,
        "total_record": total_record,
        "total_package": total_packages,
        "total_weight_kg": round(total_weight, 2),
        "total_volume_m3": round(total_volume, 4),
        "by_status_today": list(by_status.values()),
        "global_warehouse_counts": global_counts,
    }


DAILY_NOTES_PATH = Path(r"D:\AI AGENT THUY\AI branding\scratch\daily_notes.md")


def save_daily_note_direct(title: str, content: str, lesson: str = "") -> Dict[str, Any]:
    """Insert a structured daily note entry under today's date heading in daily_notes.md."""
    cleaned_content = (content or "").strip()
    if not cleaned_content:
        raise ValueError("Vui lòng nhập nội dung câu chuyện / sự kiện trong ngày.")
    cleaned_title = (title or "").strip() or "Ghi chú công việc trong ngày"
    cleaned_lesson = (lesson or "").strip() or "(Chờ bổ sung hoặc để Agent 01 phân tích)"

    today_str = datetime.now(VN_TZ).strftime("%d/%m/%Y")
    date_heading = f"## Ngày {today_str}"

    entry_block = (
        f"### Câu chuyện: {cleaned_title}\n"
        f"- **Sự kiện / Câu chuyện nổi bật trong ngày:**\n"
        f"  - {cleaned_content.replace(chr(10), chr(10) + '  - ')}\n"
        f"- **Bài học rút ra hoặc suy ngẫm cá nhân (Góc nhìn Eureka):**\n"
        f"  - {cleaned_lesson}\n"
        f"- **Nguồn ghi:** Eureka Command Center ({datetime.now(VN_TZ).strftime('%H:%M %d/%m/%Y')})\n\n---\n"
    )

    DAILY_NOTES_PATH.parent.mkdir(parents=True, exist_ok=True)
    existing = DAILY_NOTES_PATH.read_text(encoding="utf-8") if DAILY_NOTES_PATH.exists() else "# NHẬT KÝ CÔNG VIỆC HẰNG NGÀY (DAILY NOTES)\n\n---\n"

    if date_heading in existing:
        parts = existing.split(date_heading, 1)
        updated = parts[0] + date_heading + "\n\n" + entry_block + parts[1].lstrip("\r\n")
    else:
        marker = "\n---\n"
        if marker in existing:
            head, tail = existing.split(marker, 1)
            updated = f"{head}{marker}\n{date_heading}\n\n{entry_block}\n{tail.lstrip()}"
        else:
            updated = f"{existing.rstrip()}\n\n{date_heading}\n\n{entry_block}"

    DAILY_NOTES_PATH.write_text(updated, encoding="utf-8")
    return {
        "ok": True,
        "file_path": str(DAILY_NOTES_PATH),
        "date": today_str,
        "title": cleaned_title,
    }


def _month_keys_last_12(now_dt: datetime) -> List[str]:
    keys: List[str] = []
    y, m = now_dt.year, now_dt.month
    for _ in range(12):
        keys.append(f"{m:02d}/{y}")
        m -= 1
        if m <= 0:
            m = 12
            y -= 1
    keys.reverse()
    return keys


def get_customer_360(customer_code: str) -> Dict[str, Any]:
    """Fetch focused Customer 360: real VIP, VIP revenue, current debt, overdue debt count, 12m cargo chart & pause alert."""
    code = (customer_code or "").strip().upper()
    if not code:
        raise ValueError("Vui lòng nhập Mã khách hàng (ví dụ: D689, H768).")

    erk = get_erk_module()
    kho = get_kho_client()
    client = erk.CMSClient()
    sess = kho.build_http_session()
    now_vn = datetime.now(VN_TZ)
    today_date = now_vn.date()

    # 1. Customer search
    c_res = client.search_customers(keyword=code, page=1, page_size=10, check_exact_code=True)
    cust_obj = None
    for grp in c_res.get("listResult") or []:
        for item in grp.get("ListCustomer") or []:
            if str(item.get("Code") or "").strip().upper() == code:
                cust_obj = item
                break
        if cust_obj:
            break

    cid = (cust_obj or {}).get("Id")
    if not cid:
        try:
            r_k = kho._post_json(sess, "/Customer/GetCustomerSearch", {"keyword": code, "page": 1, "pageSize": 10})
            for item in (r_k.get("listResult") or r_k.get("items") or []):
                if str(item.get("Code") or "").strip().upper() == code:
                    cid = item.get("Id")
                    cust_obj = cust_obj or item
                    break
        except Exception:
            pass

    if not cust_obj and not cid:
        raise ValueError(f"Không tìm thấy khách hàng mã '{code}' trên CMS.")

    debit_grace_days = max(erk.safe_int((cust_obj or {}).get("DebitCountDate"), 5), 1)
    balance_available = round(erk.safe_float((cust_obj or {}).get("BalanceAvalible")))

    # 2. Real VIP & Total VIP Revenue (using exact CMS keys totalRevenua / totalRevenuaOld)
    vip_revenue: Dict[str, Any] = {}
    year_now = now_vn.year
    level_names = {0: "BASIC", 1: "PRO", 2: "PREMIUM", 3: "ELITE", 4: "ELITE+"}
    if cid:
        try:
            rv = kho._post_json(sess, "/customer/GetRevenuaVip", {"customerId": int(cid), "year": year_now})
            lv_old = erk.safe_int(rv.get("levelOld"), 0)
            lv_now = erk.safe_int(rv.get("levelNow"), 0)
            lv_real = max(lv_old, lv_now)
            vip_revenue = {
                "year": year_now,
                "level_old": level_names.get(lv_old, str(lv_old)),
                "level_now": level_names.get(lv_now, str(lv_now)),
                "vip_real": level_names.get(lv_real, str(lv_real)),
                "total_revenue_old": round(erk.safe_float(rv.get("totalRevenuaOld"))),
                "total_revenue_now": round(erk.safe_float(rv.get("totalRevenua"))),
            }
        except Exception as exc:
            vip_revenue = {"error": str(exc), "total_revenue_now": 0, "total_revenue_old": 0, "vip_real": "N/A"}

    # 3. Scan customer's orders across pages (up to 500 recent orders)
    prefix = f"{code}-"
    all_orders: List[Dict[str, Any]] = []
    for p_idx in range(1, 6):
        ord_raw = client.search_orders(keyword=prefix, status=-1, page=p_idx, page_size=100)
        batch = ((ord_raw.get("objSearch") or {}).get("OrderList") or [])
        total_rec = erk.safe_int(ord_raw.get("totalRecord"), 0)
        for o in batch:
            oc = str(o.get("Code") or "").strip().upper()
            if oc.startswith(prefix):
                all_orders.append(o)
        if len(batch) < 100 or (p_idx * 100) >= total_rec:
            break

    # 4. Current debt & overdue debt count (active orders not in 12=Hoàn thành, 13=Hoàn thành(L), 15=Hủy)
    active_orders = [o for o in all_orders if erk.safe_int(o.get("Status"), -1) not in (12, 13, 15)]
    debt_targets = active_orders[:40]
    debt_scan_truncated = len(active_orders) > 40

    def _check_debt(o: Dict[str, Any]) -> Dict[str, Any]:
        oid = int(o["Id"])
        st = erk.safe_int(o.get("Status"), -1)
        s = kho.build_http_session()
        ft = kho._post_json(s, "/order/GetOrderFreeTable", {"orderId": oid})
        total_m = float(ft.get("TotalMoney") or 0)
        pay_m = float(ft.get("PayMoney") or 0)
        remain = max(0.0, total_m - pay_m)
        penalty_days = erk.safe_int(ft.get("PenaltyDate"), 0)
        exp_dt = _parse_dotnet_dt(ft.get("ExpiredDate"))
        recv_dt = _parse_dotnet_dt(ft.get("RecieveDate"))

        overdue_days = 0
        is_overdue = False
        if remain > 0:
            if penalty_days > 0:
                is_overdue = True
                overdue_days = penalty_days
            elif exp_dt and exp_dt.date() < today_date:
                is_overdue = True
                overdue_days = (today_date - exp_dt.date()).days
            elif st == 10 and recv_dt and (today_date - recv_dt.date()).days > debit_grace_days:
                is_overdue = True
                overdue_days = (today_date - recv_dt.date()).days - debit_grace_days

        return {
            "order_id": oid,
            "order_code": o.get("Code") or "",
            "status_name": kho.ORDER_STATUS_NAMES.get(st, f"Status {st}"),
            "order_date": erk.parse_dot_net_date(o.get("OrderDate")),
            "total_money": round(total_m),
            "pay_money": round(pay_m),
            "remain": round(remain),
            "is_overdue_debt": is_overdue,
            "overdue_days": overdue_days,
            "cms_link": f"https://cms.erktransport.com/order/orderdetail/{oid}",
        }

    debt_rows: List[Dict[str, Any]] = []
    if debt_targets:
        with ThreadPoolExecutor(max_workers=8) as pool:
            futs = [pool.submit(_check_debt, o) for o in debt_targets]
            for f in as_completed(futs):
                row = f.result()
                if row["remain"] > 0:
                    debt_rows.append(row)

    debt_rows.sort(key=lambda x: (not x["is_overdue_debt"], -x["overdue_days"], -x["remain"]))
    current_debt_vnd = sum(r["remain"] for r in debt_rows)
    overdue_debt_count = sum(1 for r in debt_rows if r["is_overdue_debt"])

    # 5. Pause warning (> 2 months / > 60 days without a new OrderDate)
    latest_order_dt: Optional[datetime] = None
    latest_order_code = ""
    for o in all_orders:
        if erk.safe_int(o.get("Status"), -1) == 15:
            continue
        odt = _parse_dotnet_dt(o.get("OrderDate"))
        if odt and (latest_order_dt is None or odt > latest_order_dt):
            latest_order_dt = odt
            latest_order_code = o.get("Code") or ""

    days_since_last = (today_date - latest_order_dt.date()).days if latest_order_dt else None
    if days_since_last is None:
        pause_warning = {
            "is_paused": True,
            "level": "danger",
            "days_since_last_order": None,
            "last_order_date": "",
            "last_order_code": "",
            "message": "Cảnh báo: Chưa phát sinh đơn hàng đặt hàng xong nào trong 500 đơn gần nhất.",
        }
    elif days_since_last > 60:
        pause_warning = {
            "is_paused": True,
            "level": "danger",
            "days_since_last_order": days_since_last,
            "last_order_date": latest_order_dt.strftime("%d/%m/%Y"),
            "last_order_code": latest_order_code,
            "message": f"Cảnh báo tạm dừng đơn: Đã {days_since_last} ngày (> 2 tháng) kể từ đơn đặt xong gần nhất ({latest_order_code} · {latest_order_dt.strftime('%d/%m/%Y')}).",
        }
    elif days_since_last > 30:
        pause_warning = {
            "is_paused": False,
            "level": "warning",
            "days_since_last_order": days_since_last,
            "last_order_date": latest_order_dt.strftime("%d/%m/%Y"),
            "last_order_code": latest_order_code,
            "message": f"Theo dõi: {days_since_last} ngày chưa có đơn đặt xong mới (gần nhất: {latest_order_code} · {latest_order_dt.strftime('%d/%m/%Y')}).",
        }
    else:
        pause_warning = {
            "is_paused": False,
            "level": "ok",
            "days_since_last_order": days_since_last,
            "last_order_date": latest_order_dt.strftime("%d/%m/%Y"),
            "last_order_code": latest_order_code,
            "message": f"Đang đi đơn đều: Đơn đặt xong gần nhất cách đây {days_since_last} ngày ({latest_order_code} · {latest_order_dt.strftime('%d/%m/%Y')}).",
        }

    # 6. 12-month cargo fluctuation chart (orders + packages weight/volume)
    month_keys = _month_keys_last_12(now_vn)
    m_bucket: Dict[str, Dict[str, Any]] = {
        mk: {"month": mk, "orders": 0, "packages": 0, "weight_kg": 0.0, "volume_m3": 0.0}
        for mk in month_keys
    }
    first_m, first_y = map(int, month_keys[0].split("/"))
    from_12m_str = f"01/{first_m:02d}/{first_y}"
    to_today_str = now_vn.strftime("%d/%m/%Y")

    for o in all_orders:
        if erk.safe_int(o.get("Status"), -1) == 15:
            continue
        dt = _parse_dotnet_dt(o.get("OrderDate")) or _parse_dotnet_dt(o.get("CreateDate"))
        if dt:
            mk = dt.strftime("%m/%Y")
            if mk in m_bucket:
                m_bucket[mk]["orders"] += 1

    # Query warehouse packages for this customer over the last 12 months
    seen_pkg_ids = set()
    for p_idx in range(1, 6):
        raw_p = client.search_packages(
            keyword=prefix,
            status=-1,
            from_date=from_12m_str,
            to_date=to_today_str,
            page=p_idx,
            page_size=200,
        )
        total_p_rec = erk.safe_int(raw_p.get("totalRecord"), 0)
        batch_count = 0
        for car in raw_p.get("listGrCar") or []:
            for lot in car.get("ListFileSys") or []:
                for wallet in lot.get("ListWallet") or []:
                    for pkg in wallet.get("ListPackage") or []:
                        batch_count += 1
                        oc = str(pkg.get("OrderCode") or "").strip().upper()
                        if not oc.startswith(prefix):
                            continue
                        pid = pkg.get("Id")
                        if pid in seen_pkg_ids:
                            continue
                        seen_pkg_ids.add(pid)
                        pdt = _parse_dotnet_dt(pkg.get("Date1")) or _parse_dotnet_dt(pkg.get("Created"))
                        if pdt:
                            mk = pdt.strftime("%m/%Y")
                            if mk in m_bucket:
                                m_bucket[mk]["packages"] += erk.safe_int(pkg.get("NumPackage"), 1)
                                m_bucket[mk]["weight_kg"] = round(
                                    m_bucket[mk]["weight_kg"] + erk.safe_float(pkg.get("TotalWeight")), 2
                                )
                                m_bucket[mk]["volume_m3"] = round(
                                    m_bucket[mk]["volume_m3"] + erk.safe_float(pkg.get("TotalVolumn")), 3
                                )
        if batch_count == 0 or len(seen_pkg_ids) >= total_p_rec or batch_count < 200:
            break

    chart_12m = [m_bucket[mk] for mk in month_keys]

    return {
        "ok": True,
        "customer_code": code,
        "customer_id": cid,
        "full_name": (cust_obj or {}).get("FullName") or "",
        "level_cms": (cust_obj or {}).get("LevelName") or "",
        "sale": (cust_obj or {}).get("UserFullName") or (cust_obj or {}).get("BusinessFullName") or "",
        "balance_available": balance_available,
        "debit_grace_days": debit_grace_days,
        "vip_revenue": vip_revenue,
        "current_debt_vnd": current_debt_vnd,
        "debt_orders_count": len(debt_rows),
        "overdue_debt_count": overdue_debt_count,
        "debt_scan_truncated": debt_scan_truncated,
        "debt_orders": debt_rows[:50],
        "pause_warning": pause_warning,
        "monthly_chart_12m": chart_12m,
    }


def run_sync_onedrive_done(lookback_months: int = 2, dry_run: bool = True, send_telegram: bool = False) -> Dict[str, Any]:
    kho = get_kho_client()
    return kho.sync_onedrive_done_to_status16(
        lookback_months=max(1, min(int(lookback_months), 12)),
        staff_id=kho.DEFAULT_STAFF_ID,
        dry_run=dry_run,
        send_telegram=send_telegram,
    )


def run_clean_status9_eta(dry_run: bool = True, send_telegram: bool = False) -> Dict[str, Any]:
    kho = get_kho_client()
    return kho.process_status9_eta_overdue(
        staff_id=kho.DEFAULT_STAFF_ID,
        dry_run=dry_run,
        send_telegram=send_telegram,
    )


def send_telegram_report(message_text: str, attach_file: Optional[str] = None) -> Dict[str, Any]:
    """Reuse D:\\AI AGENT THUY\\ZALO REPORT\\core\\zalo_sender.py to send Telegram alerts."""
    if not ZALO_SENDER_PATH.exists():
        return {"ok": False, "error": f"Không tìm thấy {ZALO_SENDER_PATH}"}
    zalo_root = str(ZALO_SENDER_PATH.parent.parent)
    if zalo_root not in sys.path:
        sys.path.insert(0, zalo_root)
    mod = _load_module("eureka_zalo_sender", ZALO_SENDER_PATH)
    ok = mod.send_telegram_message(message_text, "Eureka Command Center", attach_file=attach_file)
    return {"ok": bool(ok)}
