"""Direct Python engines for Chặng 4 (Quản trị PKD): P3 Management & Sales KPI, Report v22 (+ .xlsx), and PKD Library."""

from __future__ import annotations

import calendar
import csv
import hashlib
import re
import threading
import unicodedata
import xml.etree.ElementTree as ET
import zipfile
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from services import cms_service as cms_svc
from services import marketing_actions as mkt_act

VN_TZ = timezone(timedelta(hours=7))
BASE_DIR = Path(__file__).resolve().parent.parent
KNOWLEDGE_DIR = Path(r"D:\AI AGENT THUY\AI agent Kinh doanh\knowledge")
DOWNLOADS_DIR = Path.home() / "Downloads"

ONEDRIVE_ROOT = Path(r"C:\Users\thuyn\OneDrive - EUREKA TRADE AND IMPORT EXPORT COMPANY LIMITED")
P3_MGMT_XLSX = (
    ONEDRIVE_ROOT
    / "Phòng Nhân sự - Eureka - ĐÁNH GIÁ BỘ PHẬN KINH DOANH"
    / "Đánh giá P3_ BP Quản lý.xlsx"
)
V22_XLSX = Path(
    r"D:\AI AGENT THUY\AI Agent 2\KE_HOACH_KINH_DOANH_2027\reports\CEO_REVIEW_2027\SO_LIEU_KE_HOACH_2027_v22.xlsx"
)
PKD_TEMPLATES_DIR = (
    ONEDRIVE_ROOT
    / "Phòng Kinh doanh - Eureka - Tài liệu"
    / "1. Biểu mẫu PKD"
)


def _resolve_pkd_templates_dir() -> Path:
    if PKD_TEMPLATES_DIR.exists():
        return PKD_TEMPLATES_DIR
    if ONEDRIVE_ROOT.exists():
        for parent in ONEDRIVE_ROOT.glob("*Kinh doanh*"):
            if not parent.is_dir():
                continue
            for child in parent.iterdir():
                if child.is_dir():
                    nfc_name = unicodedata.normalize("NFC", child.name).lower()
                    if "biểu mẫu pkd" in nfc_name:
                        return child
    return PKD_TEMPLATES_DIR

PKD_ORDER = ["PKD 1", "PKD 2", "PKD 3", "Khác"]

DEFAULT_ANNUAL_2026_PLAN: Dict[str, Dict[str, float]] = {
    "PKD 1": {"10t_2025": 6_708_416_111.0, "plan_2026": 11_019_835_598.0},
    "PKD 2": {"10t_2025": 3_664_878_041.0, "plan_2026": 6_395_003_051.0},
    "PKD 3": {"10t_2025": 6_779_234_318.0, "plan_2026": 11_259_177_515.0},
    "Khác": {"10t_2025": 905_761_093.0, "plan_2026": 300_000_000.0},
    "Tổng công ty": {"10t_2025": 18_058_289_563.0, "plan_2026": 28_974_016_164.0},
}

_DOC_INDEX_LOCK = threading.Lock()
_DOC_INDEX_CACHE: Dict[str, Dict[str, Any]] = {}


def _safe_num(val: Any, default: float = 0.0) -> float:
    return mkt_act._safe_float(val, default)


def _norm_pkd(raw_label: str) -> str:
    s = (raw_label or "").strip().lower()
    if "pkd 1" in s or "pkd1" in s or "kinh doanh-01" in s or "kinh doanh 1" in s:
        return "PKD 1"
    if "pkd 2" in s or "pkd2" in s or "kinh doanh-02" in s or "kinh doanh 2" in s:
        return "PKD 2"
    if "pkd 3" in s or "pkd3" in s or "kinh doanh-03" in s or "kinh doanh 3" in s:
        return "PKD 3"
    if "tổng" in s or "toàn" in s:
        return "Tổng công ty"
    return "Khác"


def _read_v22_reference() -> Dict[str, Any]:
    """Read 2026 annual plan & 10T/2025 baseline + 18-sheet catalog from v22 workbook."""
    plans = {k: dict(v) for k, v in DEFAULT_ANNUAL_2026_PLAN.items()}
    sheets_catalog: List[Dict[str, Any]] = []
    if not V22_XLSX.exists():
        return {"plans": plans, "sheets_catalog": sheets_catalog, "file_exists": False}

    wb = openpyxl.load_workbook(V22_XLSX, data_only=True, read_only=True)
    try:
        if "B2_Ket_Qua_2026" in wb.sheetnames:
            ws = wb["B2_Ket_Qua_2026"]
            for r in ws.iter_rows(min_row=6, max_row=11, values_only=True):
                if not r or not r[0]:
                    break
                lbl = str(r[0]).strip()
                low = lbl.lower()
                key = None
                if low.startswith("pkd 1"):
                    key = "PKD 1"
                elif low.startswith("pkd 2"):
                    key = "PKD 2"
                elif low.startswith("pkd 3"):
                    key = "PKD 3"
                elif low.startswith("khác"):
                    key = "Khác"
                elif low.startswith("tổng"):
                    key = "Tổng công ty"
                if key:
                    v_2025 = _safe_num(r[1], plans[key]["10t_2025"]) if len(r) > 1 else plans[key]["10t_2025"]
                    v_plan = _safe_num(r[3], plans[key]["plan_2026"]) if len(r) > 3 else plans[key]["plan_2026"]
                    if v_plan > 0:
                        plans[key] = {"10t_2025": v_2025, "plan_2026": v_plan}

        if "00_Muc_Luc" in wb.sheetnames:
            ws_ml = wb["00_Muc_Luc"]
            for r in ws_ml.iter_rows(min_row=1, max_row=40, values_only=True):
                if not r or len(r) < 2:
                    continue
                c0 = str(r[0] or "").strip()
                c1 = str(r[1] or "").strip()
                if c0.startswith("B") or c0.startswith("00"):
                    sheets_catalog.append({
                        "sheet": c0,
                        "title": c1 or c0,
                        "desc": str(r[2] or "").strip() if len(r) > 2 else "",
                    })
        if not sheets_catalog:
            for sh in wb.sheetnames:
                sheets_catalog.append({"sheet": sh, "title": sh, "desc": ""})
    finally:
        wb.close()

    return {"plans": plans, "sheets_catalog": sheets_catalog, "file_exists": True}


def _parse_dslo_pkd_and_sales(
    fp: Path,
    office_map: Dict[str, str],
) -> Dict[str, Any]:
    """Parse DSloinhuan Excel using Profit r[12] as Doanh số, grouped by PKD, Sale & Customer."""
    wb = openpyxl.load_workbook(fp, data_only=True, read_only=True)
    ws = wb.active

    def _empty_bucket() -> Dict[str, Any]:
        return {
            "profit": 0.0,
            "vip_rev": 0.0,
            "orders": 0,
            "custs": set(),
            "first_custs": set(),
            "cust_profit": defaultdict(float),
        }

    pkd_map: Dict[str, Dict[str, Any]] = {k: _empty_bucket() for k in PKD_ORDER}
    sale_map: Dict[str, Dict[str, Any]] = {}
    cust_map: Dict[str, Dict[str, Any]] = {}

    try:
        for i, r in enumerate(ws.iter_rows(values_only=True), 1):
            if i <= 4 or not r or len(r) < 13 or not r[1]:
                continue
            ocode = str(r[1]).strip()
            ccode = ocode.split("-")[0].strip().upper()
            if not ccode:
                continue

            sale_raw = mkt_act._strip_emoji(r[5] if len(r) > 5 else "")
            if not sale_raw:
                sale_raw = mkt_act._strip_emoji(r[4] if len(r) > 4 else "")
            sale_name = sale_raw or "Chưa gắn Sale"

            pkd = office_map.get(sale_name.lower(), "Khác")
            if pkd not in pkd_map:
                pkd = "Khác"

            vip_rev = _safe_num(r[11], 0.0)
            profit = _safe_num(r[12], 0.0)
            is_first = ocode.endswith("-1")

            pb = pkd_map[pkd]
            pb["profit"] += profit
            pb["vip_rev"] += vip_rev
            pb["orders"] += 1
            pb["custs"].add(ccode)
            pb["cust_profit"][ccode] += profit
            if is_first:
                pb["first_custs"].add(ccode)

            sb = sale_map.get(sale_name)
            if sb is None:
                sb = {
                    "sale_name": sale_name,
                    "pkd": pkd,
                    "profit": 0.0,
                    "vip_rev": 0.0,
                    "orders": 0,
                    "custs": set(),
                    "first_custs": set(),
                    "cust_profit": defaultdict(float),
                }
                sale_map[sale_name] = sb
            sb["profit"] += profit
            sb["vip_rev"] += vip_rev
            sb["orders"] += 1
            sb["custs"].add(ccode)
            sb["cust_profit"][ccode] += profit
            if is_first:
                sb["first_custs"].add(ccode)

            cb = cust_map.get(ccode)
            if cb is None:
                cb = {
                    "ccode": ccode,
                    "sale_name": sale_name,
                    "pkd": pkd,
                    "profit": 0.0,
                    "vip_rev": 0.0,
                    "orders": 0,
                    "first_orders": 0,
                }
                cust_map[ccode] = cb
            cb["profit"] += profit
            cb["vip_rev"] += vip_rev
            cb["orders"] += 1
            if is_first:
                cb["first_orders"] += 1
            if sale_name != "Chưa gắn Sale":
                cb["sale_name"] = sale_name
                cb["pkd"] = pkd
    finally:
        wb.close()

    return {
        "by_pkd": pkd_map,
        "by_sale": sale_map,
        "by_cust": cust_map,
    }


def _read_mgmt_p3_excel(month: int, year: int) -> List[Dict[str, Any]]:
    """Read Đánh giá P3_ BP Quản lý.xlsx for sheet T{month:02d}-{year}."""
    roles_default = [
        {"role": "Giám đốc kinh doanh", "scope": "ALL"},
        {"role": "Trưởng PKD 1", "scope": "PKD 1"},
        {"role": "Trưởng PKD 2", "scope": "PKD 2"},
        {"role": "Trưởng PKD 3", "scope": "PKD 3"},
    ]
    if not P3_MGMT_XLSX.exists():
        return [
            {
                **rd,
                "excel_exists": False,
                "excel_scored": False,
                "excel_score": None,
                "criteria_templates": [],
            }
            for rd in roles_default
        ]

    sh_name = f"T{month:02d}-{year}"
    wb = openpyxl.load_workbook(P3_MGMT_XLSX, data_only=True, read_only=True)
    try:
        if sh_name not in wb.sheetnames:
            return [
                {
                    **rd,
                    "excel_exists": False,
                    "excel_scored": False,
                    "excel_score": None,
                    "criteria_templates": [],
                }
                for rd in roles_default
            ]
        ws = wb[sh_name]
        rows = list(ws.iter_rows(min_row=1, max_row=65, values_only=True))
    finally:
        wb.close()

    parsed: List[Dict[str, Any]] = []
    idx = 0
    while idx < len(rows):
        r = rows[idx]
        c1 = str(r[1] if r and len(r) > 1 and r[1] is not None else "").strip()
        low = c1.lower()
        scope = None
        role_title = c1
        if "giám đốc" in low:
            scope = "ALL"
            role_title = "Giám đốc kinh doanh"
        elif "pkd1" in low or "pkd 1" in low or "kinh doanh 1" in low:
            scope = "PKD 1"
            role_title = "Trưởng PKD 1"
        elif "pkd2" in low or "pkd 2" in low or "kinh doanh 2" in low:
            scope = "PKD 2"
            role_title = "Trưởng PKD 2"
        elif "pkd3" in low or "pkd 3" in low or "kinh doanh 3" in low:
            scope = "PKD 3"
            role_title = "Trưởng PKD 3"

        if scope is not None:
            w_val = _safe_num(r[2] if len(r) > 2 else None, 1.0)
            kpi_col = _safe_num(r[7] if len(r) > 7 else None, 0.0)
            if w_val <= 0 or kpi_col <= 0:
                excel_scored = False
                excel_score = None
            else:
                raw_score = min(w_val, kpi_col) if kpi_col > 0 else w_val
                excel_scored = True
                excel_score = round(raw_score * 100.0, 1)

            templates: List[Dict[str, Any]] = []
            for offset in range(1, 12):
                if idx + offset >= len(rows):
                    break
                sub = rows[idx + offset]
                sub_text = str(sub[1] if sub and len(sub) > 1 and sub[1] is not None else "").strip()
                sub_low = sub_text.lower()
                if not sub_text or any(k in sub_low for k in ("giám đốc", "trưởng pkd", "trưởng phòng")):
                    break
                templates.append({
                    "group": str(sub[0] or "").strip(),
                    "text": sub_text,
                    "weight": round(_safe_num(sub[2] if len(sub) > 2 else None, 0.0), 4),
                    "excel_kpi": _safe_num(sub[7] if len(sub) > 7 else None, 0.0),
                })
            parsed.append({
                "role": role_title,
                "scope": scope,
                "excel_exists": True,
                "excel_scored": excel_scored,
                "excel_score": excel_score,
                "criteria_templates": templates,
            })
            idx += 1 + len(templates)
        else:
            idx += 1

    return parsed or [
        {**rd, "excel_exists": False, "excel_scored": False, "excel_score": None, "criteria_templates": []}
        for rd in roles_default
    ]


# ---------------------------------------------------------------------------
# MODULE A: NHAN SU & DANH GIA P3 PKD
# ---------------------------------------------------------------------------

def _resolve_order_pkd(od: Dict[str, Any], office_map: Dict[str, str]) -> str:
    for field in ("sale_name", "lead_name", "user_source"):
        name = str(od.get(field) or "").strip().lower()
        if name and name in office_map:
            return office_map[name]
    return "Khác"


def _aggregate_debit_orders(
    orders_iter: Any,
    office_map: Dict[str, str],
) -> Dict[str, Any]:
    """Aggregate CMS Debit Profit orders by PKD, Sale & Customer."""
    def _empty_bucket() -> Dict[str, Any]:
        return {
            "profit": 0.0,
            "vip_rev": 0.0,
            "orders": 0,
            "custs": set(),
            "first_custs": set(),
            "cust_profit": defaultdict(float),
        }

    pkd_map: Dict[str, Dict[str, Any]] = {k: _empty_bucket() for k in PKD_ORDER}
    sale_map: Dict[str, Dict[str, Any]] = {}
    cust_map: Dict[str, Dict[str, Any]] = {}

    for od in orders_iter:
        ccode = od["ccode"]
        if not ccode:
            continue
        sale_name = od.get("sale_name") or "Chưa gắn Sale"
        pkd = _resolve_order_pkd(od, office_map)
        if pkd not in pkd_map:
            pkd = "Khác"

        vip_rev = float(od.get("vip_rev") or 0.0)
        profit = float(od.get("profit") or 0.0)
        is_first = bool(od.get("is_first"))

        pb = pkd_map[pkd]
        pb["profit"] += profit
        pb["vip_rev"] += vip_rev
        pb["orders"] += 1
        pb["custs"].add(ccode)
        pb["cust_profit"][ccode] += profit
        if is_first:
            pb["first_custs"].add(ccode)

        sb = sale_map.get(sale_name)
        if sb is None:
            sb = {
                "sale_name": sale_name,
                "pkd": pkd,
                "profit": 0.0,
                "vip_rev": 0.0,
                "orders": 0,
                "custs": set(),
                "first_custs": set(),
                "cust_profit": defaultdict(float),
            }
            sale_map[sale_name] = sb
        sb["profit"] += profit
        sb["vip_rev"] += vip_rev
        sb["orders"] += 1
        sb["custs"].add(ccode)
        sb["cust_profit"][ccode] += profit
        if is_first:
            sb["first_custs"].add(ccode)

        cb = cust_map.get(ccode)
        if cb is None:
            cb = {
                "ccode": ccode,
                "sale_name": sale_name,
                "pkd": pkd,
                "profit": 0.0,
                "vip_rev": 0.0,
                "orders": 0,
                "first_orders": 0,
            }
            cust_map[ccode] = cb
        cb["profit"] += profit
        cb["vip_rev"] += vip_rev
        cb["orders"] += 1
        if is_first:
            cb["first_orders"] += 1
        if sale_name != "Chưa gắn Sale":
            cb["sale_name"] = sale_name
            cb["pkd"] = pkd

    return {
        "by_pkd": pkd_map,
        "by_sale": sale_map,
        "by_cust": cust_map,
    }


def run_quantri_p3_pkd(
    month: int = 11,
    year: int = 2026,
    pkd_filter: str = "ALL",
    force_refresh: bool = False,
    on_progress: Optional[Callable[[str], None]] = None,
) -> Dict[str, Any]:
    def prog(msg: str):
        if on_progress:
            on_progress(msg)

    m_sel = max(1, min(12, int(month or 11)))
    y_sel = max(2024, min(2030, int(year or 2026)))
    pkd_clean = (pkd_filter or "ALL").strip() or "ALL"

    prog(f"Đang tải phân bổ nhân sự PKD & dữ liệu Debit chuẩn T{m_sel:02d}/{y_sel} từ CMS...")
    office_map = mkt_act.get_cms_user_office_map(force_refresh=force_refresh)
    debit_orders, _ = mkt_act.load_cms_debit_orders(
        y_sel, [m_sel], force_refresh=force_refresh, on_progress=prog
    )
    if not debit_orders:
        raise RuntimeError(f"Không có dữ liệu Debit hoàn thành tháng {m_sel:02d}/{y_sel} trên CMS.")
    curr_parsed = _aggregate_debit_orders(debit_orders.values(), office_map)

    prog(f"Đang tải tỷ lệ giữ chân KH từ /customerreport/CustomerCareReport T{m_sel:02d}/{y_sel}...")
    care_ret = mkt_act.fetch_cms_care_retention(m_sel, y_sel, force_refresh=force_refresh)

    prog(f"Đang quét phễu L0 -> L1 theo Sale/PKD cho T{m_sel:02d}/{y_sel}...")
    last_day = calendar.monthrange(y_sel, m_sel)[1]
    from_str = f"01/{m_sel:02d}/{y_sel}"
    to_str = f"{last_day:02d}/{m_sel:02d}/{y_sel}"
    funnel = mkt_act._fetch_l0_l1_dataset(from_str, to_str, force_refresh=force_refresh, on_progress=None)

    l0_by_pkd: Dict[str, Dict[str, int]] = defaultdict(lambda: {"l0": 0, "l1": 0, "l2": 0})
    l0_by_sale: Dict[str, Dict[str, int]] = defaultdict(lambda: {"l0": 0, "l1": 0, "l2": 0})
    for c in funnel["contacts"]:
        sname = c.get("sale_name") or "Chưa phân Sale"
        spkd = office_map.get(sname.strip().lower(), "Khác")
        l0_by_pkd[spkd]["l0"] += 1
        l0_by_sale[sname]["l0"] += 1
        l0_by_pkd["ALL"]["l0"] += 1
        if c.get("is_l1"):
            l0_by_pkd[spkd]["l1"] += 1
            l0_by_sale[sname]["l1"] += 1
            l0_by_pkd["ALL"]["l1"] += 1
        if c.get("is_l2"):
            l0_by_pkd[spkd]["l2"] += 1
            l0_by_sale[sname]["l2"] += 1
            l0_by_pkd["ALL"]["l2"] += 1

    v22_ref = _read_v22_reference()
    plans = v22_ref["plans"]

    # Build PKD Overview rows (PKD 1, PKD 2, PKD 3, Khác + Total)
    pkd_summary: List[Dict[str, Any]] = []
    tot_profit = 0.0
    tot_vip = 0.0
    tot_orders = 0
    tot_custs: set[str] = set()
    tot_new_custs: set[str] = set()
    tot_new_profit = 0.0

    scope_stats: Dict[str, Dict[str, Any]] = {}
    care_by_pkd = care_ret.get("by_pkd") or {}
    care_by_sale = care_ret.get("by_sale") or {}

    for pkd_name in PKD_ORDER:
        pb = curr_parsed["by_pkd"][pkd_name]
        p_profit = pb["profit"]
        p_vip = pb["vip_rev"]
        p_orders = pb["orders"]
        p_custs = pb["custs"]
        p_new = pb["first_custs"]
        p_new_profit = sum(pb["cust_profit"][c] for c in p_new)

        ret_pct = care_by_pkd.get(pkd_name)

        plan_month = round(plans[pkd_name]["plan_2026"] / 12.0)
        kpi_pct = round(p_profit / plan_month * 100.0, 1) if plan_month > 0 else 0.0
        l_stat = l0_by_pkd[pkd_name]
        l_conv = round(l_stat["l1"] / l_stat["l0"] * 100.0, 1) if l_stat["l0"] else 0.0

        # Active sales in this PKD achieving >= 40tr Profit
        pkd_sales_all = [
            sb for sb in curr_parsed["by_sale"].values()
            if sb["pkd"] == pkd_name and sb["sale_name"] != "Chưa gắn Sale" and sb["orders"] > 0
        ]
        sales_over_40 = sum(1 for sb in pkd_sales_all if sb["profit"] >= 40_000_000.0)
        sales_pct_40 = round(sales_over_40 / len(pkd_sales_all) * 100.0, 1) if pkd_sales_all else 0.0

        row = {
            "pkd": pkd_name,
            "profit_vnd": round(p_profit),
            "vip_rev_vnd": round(p_vip),
            "plan_month_vnd": plan_month,
            "plan_kpi_pct": kpi_pct,
            "orders": p_orders,
            "active_custs": len(p_custs),
            "new_cust_cnt": len(p_new),
            "new_cust_profit_vnd": round(p_new_profit),
            "retention_pct": ret_pct,
            "l0_count": l_stat["l0"],
            "l1_count": l_stat["l1"],
            "l0_l1_pct": l_conv,
            "active_sales_cnt": len(pkd_sales_all),
            "sales_over_40m_cnt": sales_over_40,
            "sales_over_40m_pct": sales_pct_40,
        }
        scope_stats[pkd_name] = row
        if mkt_act._match_pkd_filter(pkd_name, pkd_clean):
            pkd_summary.append(row)

        tot_profit += p_profit
        tot_vip += p_vip
        tot_orders += p_orders
        tot_custs |= p_custs
        tot_new_custs |= p_new
        tot_new_profit += p_new_profit

    tot_plan_month = round(plans["Tổng công ty"]["plan_2026"] / 12.0)
    tot_ret_pct = care_ret.get("all")
    all_sales_active = [
        sb for sb in curr_parsed["by_sale"].values()
        if sb["sale_name"] != "Chưa gắn Sale" and sb["orders"] > 0
    ]
    all_over_40 = sum(1 for sb in all_sales_active if sb["profit"] >= 40_000_000.0)
    all_l_stat = l0_by_pkd["ALL"]
    scope_stats["ALL"] = {
        "pkd": "Toàn công ty",
        "profit_vnd": round(tot_profit),
        "vip_rev_vnd": round(tot_vip),
        "plan_month_vnd": tot_plan_month,
        "plan_kpi_pct": round(tot_profit / tot_plan_month * 100.0, 1) if tot_plan_month else 0.0,
        "orders": tot_orders,
        "active_custs": len(tot_custs),
        "new_cust_cnt": len(tot_new_custs),
        "new_cust_profit_vnd": round(tot_new_profit),
        "retention_pct": tot_ret_pct,
        "l0_count": all_l_stat["l0"],
        "l1_count": all_l_stat["l1"],
        "l0_l1_pct": round(all_l_stat["l1"] / all_l_stat["l0"] * 100.0, 1) if all_l_stat["l0"] else 0.0,
        "active_sales_cnt": len(all_sales_active),
        "sales_over_40m_cnt": all_over_40,
        "sales_over_40m_pct": round(all_over_40 / len(all_sales_active) * 100.0, 1) if all_sales_active else 0.0,
    }

    # Build Sales NVKD KPI table
    sales_rows: List[Dict[str, Any]] = []
    for sname, sb in curr_parsed["by_sale"].items():
        if not mkt_act._match_pkd_filter(sb["pkd"], pkd_clean):
            continue
        s_ret = care_by_sale.get(sname.strip().lower())
        s_new_prof = sum(sb["cust_profit"][c] for c in sb["first_custs"])
        sl = l0_by_sale.get(sname, {"l0": 0, "l1": 0, "l2": 0})
        sl_conv = round(sl["l1"] / sl["l0"] * 100.0, 1) if sl["l0"] else None
        sales_rows.append({
            "sale_name": sname,
            "pkd": sb["pkd"],
            "profit_vnd": round(sb["profit"]),
            "vip_rev_vnd": round(sb["vip_rev"]),
            "orders": sb["orders"],
            "active_custs": len(sb["custs"]),
            "new_cust_cnt": len(sb["first_custs"]),
            "new_cust_profit_vnd": round(s_new_prof),
            "retention_pct": s_ret,
            "l0_count": sl["l0"],
            "l1_count": sl["l1"],
            "l0_l1_pct": sl_conv,
            "over_40m": sb["profit"] >= 40_000_000.0,
        })
    sales_rows.sort(key=lambda x: (-x["profit_vnd"], -x["new_cust_cnt"], -x["orders"]))
    for idx, sr in enumerate(sales_rows, 1):
        sr["rank"] = idx

    # Build Management P3 Auto-Score cards (aligned to Đánh giá P3_ BP Quản lý.xlsx)
    prog("Đang đối chiếu Đánh giá P3 Quản lý từ OneDrive HR...")
    mgmt_excel = _read_mgmt_p3_excel(m_sel, y_sel)
    mgmt_cards: List[Dict[str, Any]] = []
    for m_item in mgmt_excel:
        sc = m_item["scope"]
        if pkd_clean.upper() != "ALL" and sc != pkd_clean:
            continue
        st = scope_stats.get(sc, scope_stats["ALL"])
        criteria_eval: List[Dict[str, Any]] = []
        auto_sum = 0.0

        for tpl in m_item["criteria_templates"]:
            txt = tpl["text"]
            tlow = txt.lower()
            w = tpl["weight"] or 0.1
            earned = w
            actual_str = "Định tính (chưa trừ)"
            status_str = "Định tính (100%)"

            if "doanh thu" in tlow and "90%" in tlow:
                pct = st["plan_kpi_pct"]
                passed = pct >= 90.0
                earned = w if passed else round(w * min(1.0, max(0.0, pct / 90.0)), 4)
                actual_str = f"{st['profit_vnd']:,.0f} đ ({pct}% KH)"
                status_str = "Đạt (>=90%)" if passed else f"Chưa đạt ({pct}%)"
            elif "40tr" in tlow or "80% nhân sự" in tlow:
                pct40 = st["sales_over_40m_pct"]
                passed = pct40 >= 80.0
                earned = w if passed else round(w * min(1.0, max(0.0, pct40 / 80.0)), 4)
                actual_str = f"{st['sales_over_40m_cnt']}/{st['active_sales_cnt']} NV ({pct40}% >=40tr)"
                status_str = "Đạt (>=80%)" if passed else f"Chưa đạt ({pct40}%)"
            elif "lead sang khách" in tlow or "chuyển đổi từ lead" in tlow:
                conv = st["l0_l1_pct"]
                tgt_conv = 5.0
                passed = (st["l0_count"] == 0) or (conv >= tgt_conv)
                earned = w if passed else round(w * min(1.0, max(0.0, conv / tgt_conv)), 4)
                actual_str = f"{st['l1_count']}/{st['l0_count']} L0->L1 ({conv}%)"
                status_str = "Đạt (>=5%)" if passed or st["l0_count"] == 0 else f"Chưa đạt ({conv}%)"
            elif "giữ chân khách" in tlow:
                ret = st["retention_pct"]
                if ret is None:
                    earned = w
                    actual_str = "Chưa đủ T-1"
                    status_str = "Tham khảo"
                else:
                    passed = ret >= 75.0
                    earned = w if passed else round(w * min(1.0, max(0.0, ret / 75.0)), 4)
                    actual_str = f"{ret}%"
                    status_str = "Đạt (>=75%)" if passed else f"Chưa đạt ({ret}%)"

            auto_sum += earned
            criteria_eval.append({
                "criteria": txt,
                "weight_pct": round(w * 100.0, 1),
                "earned_pct": round(earned * 100.0, 1),
                "actual": actual_str,
                "status": status_str,
            })

        auto_score = round(min(100.0, auto_sum * 100.0), 1) if criteria_eval else round(min(100.0, st["plan_kpi_pct"]), 1)
        mgmt_cards.append({
            "role": m_item["role"],
            "scope": sc if sc != "ALL" else "Toàn công ty",
            "profit_vnd": st["profit_vnd"],
            "plan_month_vnd": st["plan_month_vnd"],
            "plan_kpi_pct": st["plan_kpi_pct"],
            "auto_score": auto_score,
            "excel_scored": m_item["excel_scored"],
            "excel_score": m_item["excel_score"],
            "retention_pct": st["retention_pct"],
            "l0_l1_pct": st["l0_l1_pct"],
            "sales_over_40m_txt": f"{st['sales_over_40m_cnt']}/{st['active_sales_cnt']}",
            "criteria": criteria_eval,
        })

    DOWNLOADS_DIR.mkdir(parents=True, exist_ok=True)
    ts_str = datetime.now(VN_TZ).strftime("%Y%m%d_%H%M%S")
    csv_name = f"quantri_p3_pkd_T{m_sel:02d}_{y_sel}_{pkd_clean.replace(' ', '')}_{ts_str}.csv"
    csv_path = DOWNLOADS_DIR / csv_name
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["PHAN 1: TONG HOP PKD (DOANH SO = LOI NHUAN)", f"T{m_sel:02d}/{y_sel}", f"Loc: {pkd_clean}"])
        w.writerow(["PKD", "Loi_Nhuan_VND", "DT_VIP_Tham_Khao_VND", "Ke_Hoach_Thang_v22", "Ty_Le_KH_Pct", "Don", "KH_Active", "KH_Moi_-1", "LN_KH_Moi_VND", "Giu_Chan_Pct", "L0", "L1", "L0_L1_Pct", "Sale_>=40tr"])
        for r in pkd_summary:
            w.writerow([
                r["pkd"], r["profit_vnd"], r["vip_rev_vnd"], r["plan_month_vnd"], r["plan_kpi_pct"],
                r["orders"], r["active_custs"], r["new_cust_cnt"], r["new_cust_profit_vnd"],
                r["retention_pct"] if r["retention_pct"] is not None else "-",
                r["l0_count"], r["l1_count"], r["l0_l1_pct"],
                f"{r['sales_over_40m_cnt']}/{r['active_sales_cnt']}",
            ])
        w.writerow([])
        w.writerow(["PHAN 2: DANH GIA P3 QUAN LY"])
        w.writerow(["Chuc_Danh", "Pham_Vi", "Loi_Nhuan_VND", "Ty_Le_KH_Pct", "Diem_P3_Tu_Dong", "Diem_Excel_HR"])
        for mc in mgmt_cards:
            w.writerow([mc["role"], mc["scope"], mc["profit_vnd"], mc["plan_kpi_pct"], mc["auto_score"], mc["excel_score"] or "Chưa chấm"])
        w.writerow([])
        w.writerow(["PHAN 3: KPI CHI TIET TUNG SALE NVKD"])
        w.writerow(["Hang", "Sale_NVKD", "PKD", "Loi_Nhuan_VND", "DT_VIP_VND", "Don", "KH_Active", "KH_Moi_-1", "LN_KH_Moi_VND", "Giu_Chan_Pct", "L0", "L1", "L0_L1_Pct"])
        for s in sales_rows:
            w.writerow([
                s["rank"], s["sale_name"], s["pkd"], s["profit_vnd"], s["vip_rev_vnd"], s["orders"],
                s["active_custs"], s["new_cust_cnt"], s["new_cust_profit_vnd"],
                s["retention_pct"] if s["retention_pct"] is not None else "-",
                s["l0_count"], s["l1_count"], s["l0_l1_pct"] if s["l0_l1_pct"] is not None else "-",
            ])

    active_scope = scope_stats.get(pkd_clean if pkd_clean in scope_stats else "ALL", scope_stats["ALL"])
    top_sale = sales_rows[0] if sales_rows else None
    top_txt = f" | Top 1: {top_sale['sale_name']} ({top_sale['profit_vnd']:,.0f} đ)" if top_sale else ""
    summary = (
        f"P3 PKD [{pkd_clean}] T{m_sel:02d}/{y_sel}: Lợi nhuận {active_scope['profit_vnd']:,.0f} đ "
        f"({active_scope['plan_kpi_pct']}% KH tháng) | {len(sales_rows)} Sale | "
        f"KH mới (-1): {active_scope['new_cust_cnt']}{top_txt}"
    )

    return {
        "month": m_sel,
        "year": y_sel,
        "pkd_filter": pkd_clean,
        "overview": active_scope,
        "pkd_summary": pkd_summary,
        "mgmt_cards": mgmt_cards,
        "sales_rows": sales_rows,
        "csv_file": csv_name,
        "summary": summary,
    }


# ---------------------------------------------------------------------------
# MODULE B: BAO CAO NAM FORMAT v22 + MULTI-SHEET EXCEL
# ---------------------------------------------------------------------------

def _classify_customer_tier(profit: float) -> str:
    if profit >= 200_000_000.0:
        return "Kim cương (>= 200tr LN)"
    if profit >= 50_000_000.0:
        return "Vàng (50tr - 200tr LN)"
    if profit >= 15_000_000.0:
        return "Bạc (15tr - 50tr LN)"
    return "Tiêu chuẩn (< 15tr LN)"


def _style_header_row(ws: Any, row_idx: int, col_count: int) -> None:
    fill = PatternFill(start_color="0F2744", end_color="0F2744", fill_type="solid")
    font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    align = Alignment(horizontal="center", vertical="center", wrap_text=True)
    thin = Side(border_style="thin", color="CBD5E1")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    for col in range(1, col_count + 1):
        cell = ws.cell(row=row_idx, column=col)
        cell.fill = fill
        cell.font = font
        cell.alignment = align
        cell.border = border
    ws.row_dimensions[row_idx].height = 24


def _autofit_sheet(ws: Any) -> None:
    for col in ws.columns:
        max_len = 10
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            val_str = str(cell.value or "")
            if len(val_str) > max_len:
                max_len = min(42, len(val_str))
        ws.column_dimensions[col_letter].width = max_len + 3


def run_quantri_report_v22(
    year: int = 2026,
    to_month: int = 12,
    pkd_filter: str = "ALL",
    force_refresh: bool = False,
    on_progress: Optional[Callable[[str], None]] = None,
) -> Dict[str, Any]:
    def prog(msg: str):
        if on_progress:
            on_progress(msg)

    y_sel = max(2024, min(2030, int(year or 2026)))
    m_to = max(1, min(12, int(to_month or 12)))
    pkd_clean = (pkd_filter or "ALL").strip() or "ALL"

    prog(f"Đang nạp sơ đồ PKD & dữ liệu Debit chuẩn CMS cho {y_sel} (T01..T{m_to:02d})...")
    office_map = mkt_act.get_cms_user_office_map(force_refresh=force_refresh)
    v22_ref = _read_v22_reference()
    plans = v22_ref["plans"]

    debit_orders, _ = mkt_act.load_cms_debit_orders(
        y_sel, list(range(1, m_to + 1)), force_refresh=force_refresh, on_progress=prog
    )
    orders_by_month: Dict[int, List[Dict[str, Any]]] = defaultdict(list)
    for od in debit_orders.values():
        orders_by_month[int(od["month"])].append(od)

    # Accumulators YTD
    pkd_ytd: Dict[str, Dict[str, Any]] = {
        k: {"profit": 0.0, "vip_rev": 0.0, "orders": 0, "custs": set(), "new_custs": set()}
        for k in PKD_ORDER
    }
    sale_ytd: Dict[str, Dict[str, Any]] = {}
    cust_ytd: Dict[str, Dict[str, Any]] = {}
    monthly_trend: List[Dict[str, Any]] = []
    cum_profit = 0.0
    prev_m_profit: Optional[float] = None
    months_loaded = 0

    for mm in range(1, m_to + 1):
        m_orders_list = orders_by_month.get(mm, [])
        if not m_orders_list:
            continue
        months_loaded += 1
        parsed = _aggregate_debit_orders(m_orders_list, office_map)

        m_profit = 0.0
        m_vip = 0.0
        m_orders = 0
        m_custs: set[str] = set()
        m_new: set[str] = set()

        for pkd_name in PKD_ORDER:
            pb = parsed["by_pkd"][pkd_name]
            pkd_ytd[pkd_name]["profit"] += pb["profit"]
            pkd_ytd[pkd_name]["vip_rev"] += pb["vip_rev"]
            pkd_ytd[pkd_name]["orders"] += pb["orders"]
            pkd_ytd[pkd_name]["custs"] |= pb["custs"]
            pkd_ytd[pkd_name]["new_custs"] |= pb["first_custs"]

            if mkt_act._match_pkd_filter(pkd_name, pkd_clean):
                m_profit += pb["profit"]
                m_vip += pb["vip_rev"]
                m_orders += pb["orders"]
                m_custs |= pb["custs"]
                m_new |= pb["first_custs"]

        for sname, sb in parsed["by_sale"].items():
            if not mkt_act._match_pkd_filter(sb["pkd"], pkd_clean):
                continue
            ys = sale_ytd.get(sname)
            if ys is None:
                ys = {
                    "sale_name": sname,
                    "pkd": sb["pkd"],
                    "profit": 0.0,
                    "vip_rev": 0.0,
                    "orders": 0,
                    "custs": set(),
                    "new_custs": set(),
                }
                sale_ytd[sname] = ys
            ys["profit"] += sb["profit"]
            ys["vip_rev"] += sb["vip_rev"]
            ys["orders"] += sb["orders"]
            ys["custs"] |= sb["custs"]
            ys["new_custs"] |= sb["first_custs"]

        for ccode, cb in parsed["by_cust"].items():
            if not mkt_act._match_pkd_filter(cb["pkd"], pkd_clean):
                continue
            yc = cust_ytd.get(ccode)
            if yc is None:
                yc = {
                    "ccode": ccode,
                    "sale_name": cb["sale_name"],
                    "pkd": cb["pkd"],
                    "profit": 0.0,
                    "vip_rev": 0.0,
                    "orders": 0,
                    "first_orders": 0,
                }
                cust_ytd[ccode] = yc
            yc["profit"] += cb["profit"]
            yc["vip_rev"] += cb["vip_rev"]
            yc["orders"] += cb["orders"]
            yc["first_orders"] += cb["first_orders"]
            if cb["sale_name"] != "Chưa gắn Sale":
                yc["sale_name"] = cb["sale_name"]
                yc["pkd"] = cb["pkd"]

        cum_profit += m_profit
        mom_pct = (
            round((m_profit - prev_m_profit) / prev_m_profit * 100.0, 1)
            if prev_m_profit and prev_m_profit > 0
            else None
        )
        prev_m_profit = m_profit
        margin_pct = round(m_profit / m_vip * 100.0, 1) if m_vip > 0 else 0.0
        monthly_trend.append({
            "month": mm,
            "label": f"T{mm:02d}/{y_sel}",
            "orders": m_orders,
            "active_custs": len(m_custs),
            "new_cust_cnt": len(m_new),
            "profit_vnd": round(m_profit),
            "vip_rev_vnd": round(m_vip),
            "margin_pct": margin_pct,
            "mom_pct": mom_pct,
            "cum_profit_vnd": round(cum_profit),
        })

    # Table 1: B2_Ket_Qua_2026 PKD Breakdown
    by_pkd_rows: List[Dict[str, Any]] = []
    tot_p = 0.0
    tot_v = 0.0
    tot_o = 0
    tot_c: set[str] = set()
    tot_nc: set[str] = set()
    for pkd_name in PKD_ORDER:
        yd = pkd_ytd[pkd_name]
        p = yd["profit"]
        v = yd["vip_rev"]
        plan_val = round(plans[pkd_name]["plan_2026"])
        base_25 = round(plans[pkd_name]["10t_2025"])
        margin = round(p / v * 100.0, 1) if v > 0 else 0.0
        ach_pct = round(p / plan_val * 100.0, 1) if plan_val > 0 else 0.0
        avg_m = round(p / months_loaded) if months_loaded else 0
        row = {
            "pkd": pkd_name,
            "orders": yd["orders"],
            "active_custs": len(yd["custs"]),
            "new_cust_cnt": len(yd["new_custs"]),
            "vip_rev_vnd": round(v),
            "profit_vnd": round(p),
            "margin_pct": margin,
            "avg_month_profit_vnd": avg_m,
            "plan_2026_vnd": plan_val,
            "ach_2026_pct": ach_pct,
            "base_10t_2025_vnd": base_25,
        }
        if mkt_act._match_pkd_filter(pkd_name, pkd_clean):
            by_pkd_rows.append(row)
        tot_p += p
        tot_v += v
        tot_o += yd["orders"]
        tot_c |= yd["custs"]
        tot_nc |= yd["new_custs"]

    tot_plan = round(plans["Tổng công ty"]["plan_2026"])
    tot_2025 = round(plans["Tổng công ty"]["10t_2025"])
    total_row = {
        "pkd": "Tổng công ty",
        "orders": tot_o,
        "active_custs": len(tot_c),
        "new_cust_cnt": len(tot_nc),
        "vip_rev_vnd": round(tot_v),
        "profit_vnd": round(tot_p),
        "margin_pct": round(tot_p / tot_v * 100.0, 1) if tot_v > 0 else 0.0,
        "avg_month_profit_vnd": round(tot_p / months_loaded) if months_loaded else 0,
        "plan_2026_vnd": tot_plan,
        "ach_2026_pct": round(tot_p / tot_plan * 100.0, 1) if tot_plan > 0 else 0.0,
        "base_10t_2025_vnd": tot_2025,
    }
    if pkd_clean.upper() == "ALL":
        by_pkd_rows.append(total_row)

    # Filtered totals for summary cards
    scope_profit = sum(r["profit_vnd"] for r in by_pkd_rows if r["pkd"] != "Tổng công ty") if pkd_clean.upper() != "ALL" else total_row["profit_vnd"]
    scope_vip = sum(r["vip_rev_vnd"] for r in by_pkd_rows if r["pkd"] != "Tổng công ty") if pkd_clean.upper() != "ALL" else total_row["vip_rev_vnd"]
    scope_orders = sum(r["orders"] for r in by_pkd_rows if r["pkd"] != "Tổng công ty") if pkd_clean.upper() != "ALL" else total_row["orders"]
    scope_plan = round(plans.get(pkd_clean, plans["Tổng công ty"])["plan_2026"]) if pkd_clean.upper() != "ALL" else total_row["plan_2026_vnd"]
    scope_ach = round(scope_profit / scope_plan * 100.0, 1) if scope_plan > 0 else 0.0

    # Table 3: Customer Tiers + Top 25
    tier_order = [
        "Kim cương (>= 200tr LN)",
        "Vàng (50tr - 200tr LN)",
        "Bạc (15tr - 50tr LN)",
        "Tiêu chuẩn (< 15tr LN)",
    ]
    tier_buckets: Dict[str, Dict[str, Any]] = {
        t: {"tier": t, "cust_cnt": 0, "orders": 0, "profit": 0.0} for t in tier_order
    }
    all_cust_list = list(cust_ytd.values())
    all_cust_profit_sum = sum(c["profit"] for c in all_cust_list)
    for c in all_cust_list:
        t = _classify_customer_tier(c["profit"])
        tier_buckets[t]["cust_cnt"] += 1
        tier_buckets[t]["orders"] += c["orders"]
        tier_buckets[t]["profit"] += c["profit"]

    customer_tiers: List[Dict[str, Any]] = []
    for t in tier_order:
        tb = tier_buckets[t]
        customer_tiers.append({
            "tier": t,
            "cust_cnt": tb["cust_cnt"],
            "orders": tb["orders"],
            "profit_vnd": round(tb["profit"]),
            "share_pct": round(tb["profit"] / all_cust_profit_sum * 100.0, 1) if all_cust_profit_sum > 0 else 0.0,
        })

    all_cust_list.sort(key=lambda c: (-c["profit"], -c["orders"]))
    top_customers: List[Dict[str, Any]] = []
    for idx, c in enumerate(all_cust_list[:25], 1):
        top_customers.append({
            "rank": idx,
            "ccode": c["ccode"],
            "sale_name": c["sale_name"],
            "pkd": c["pkd"],
            "orders": c["orders"],
            "profit_vnd": round(c["profit"]),
            "vip_rev_vnd": round(c["vip_rev"]),
            "tier": _classify_customer_tier(c["profit"]),
            "share_pct": round(c["profit"] / all_cust_profit_sum * 100.0, 1) if all_cust_profit_sum > 0 else 0.0,
        })

    # Table 4: YTD Sale Ranking
    sale_rows: List[Dict[str, Any]] = []
    sale_tot_p = sum(s["profit"] for s in sale_ytd.values())
    for s in sorted(sale_ytd.values(), key=lambda x: (-x["profit"], -x["orders"])):
        sale_rows.append({
            "rank": len(sale_rows) + 1,
            "sale_name": s["sale_name"],
            "pkd": s["pkd"],
            "orders": s["orders"],
            "active_custs": len(s["custs"]),
            "new_cust_cnt": len(s["new_custs"]),
            "profit_vnd": round(s["profit"]),
            "vip_rev_vnd": round(s["vip_rev"]),
            "share_pct": round(s["profit"] / sale_tot_p * 100.0, 1) if sale_tot_p > 0 else 0.0,
        })

    # Export Multi-Sheet Excel (.xlsx) & CSV
    prog("Đang xuất báo cáo đa sheet Excel (.xlsx chuẩn v22) & CSV...")
    DOWNLOADS_DIR.mkdir(parents=True, exist_ok=True)
    ts_str = datetime.now(VN_TZ).strftime("%Y%m%d_%H%M%S")
    pkd_tag = pkd_clean.replace(" ", "")
    xlsx_name = f"BaoCao_QuanTri_v22_{y_sel}_T01_T{m_to:02d}_{pkd_tag}_{ts_str}.xlsx"
    xlsx_path = DOWNLOADS_DIR / xlsx_name

    wb = openpyxl.Workbook()
    ws1 = wb.active
    ws1.title = "B2_Tong_Hop_PKD"
    ws1.append([f"BAO CAO KET QUA KINH DOANH YTD {y_sel} (T01 - T{m_to:02d}) | LOC: {pkd_clean} | FORMAT v22"])
    ws1["A1"].font = Font(name="Calibri", size=13, bold=True, color="0F2744")
    ws1.append(["Luu y: Doanh so duoc tinh bang LOI NHUAN DEBIT CHUAN (DSdebitdonhanghoanthanh) tren CMS, khong dung Dashboard Profit"])
    ws1.append(["PKD", "So don", "KH Active", "KH Moi (-1)", "DT VIP (tham khao)", "Loi nhuan YTD", "Bien LN (%)", "TB thang YTD", "Ke hoach Nam 2026 (v22)", "Hoan thanh KH (%)", "Nen 10T/2025"])
    _style_header_row(ws1, 3, 11)
    for r in by_pkd_rows:
        ws1.append([
            r["pkd"], r["orders"], r["active_custs"], r["new_cust_cnt"],
            r["vip_rev_vnd"], r["profit_vnd"], r["margin_pct"], r["avg_month_profit_vnd"],
            r["plan_2026_vnd"], r["ach_2026_pct"], r["base_10t_2025_vnd"],
        ])
    for row_cells in ws1.iter_rows(min_row=4, max_row=ws1.max_row):
        for idx_c in (2, 3, 4, 5, 6, 8, 9, 11):
            row_cells[idx_c - 1].number_format = "#,##0"
    _autofit_sheet(ws1)

    ws2 = wb.create_sheet("Xu_Huong_Thang")
    ws2.append(["Thang", "So don", "KH Active", "KH Moi (-1)", "Loi nhuan (VND)", "DT VIP (tham khao)", "Bien LN (%)", "Tang truong MoM (%)", "Luy ke LN YTD (VND)"])
    _style_header_row(ws2, 1, 9)
    for mrow in monthly_trend:
        ws2.append([
            mrow["label"], mrow["orders"], mrow["active_custs"], mrow["new_cust_cnt"],
            mrow["profit_vnd"], mrow["vip_rev_vnd"], mrow["margin_pct"],
            mrow["mom_pct"] if mrow["mom_pct"] is not None else "-", mrow["cum_profit_vnd"],
        ])
    for row_cells in ws2.iter_rows(min_row=2, max_row=ws2.max_row):
        for idx_c in (2, 3, 4, 5, 6, 9):
            row_cells[idx_c - 1].number_format = "#,##0"
    _autofit_sheet(ws2)

    ws3 = wb.create_sheet("Phan_Tang_KH")
    ws3.append(["Phan tang Khach hang", "So KH", "So don", "Tong Loi nhuan YTD", "Ty trong (%)"])
    _style_header_row(ws3, 1, 5)
    for tr in customer_tiers:
        ws3.append([tr["tier"], tr["cust_cnt"], tr["orders"], tr["profit_vnd"], tr["share_pct"]])
    for row_cells in ws3.iter_rows(min_row=2, max_row=ws3.max_row):
        row_cells[1].number_format = "#,##0"
        row_cells[2].number_format = "#,##0"
        row_cells[3].number_format = "#,##0"
    _autofit_sheet(ws3)

    ws4 = wb.create_sheet("Top_25_Khach_Hang")
    ws4.append(["Hang", "Ma KH", "Sale phu trach", "PKD", "So don", "Loi nhuan YTD", "DT VIP", "Phan tang", "Ty trong (%)"])
    _style_header_row(ws4, 1, 9)
    for cr in top_customers:
        ws4.append([
            cr["rank"], cr["ccode"], cr["sale_name"], cr["pkd"],
            cr["orders"], cr["profit_vnd"], cr["vip_rev_vnd"], cr["tier"], cr["share_pct"],
        ])
    for row_cells in ws4.iter_rows(min_row=2, max_row=ws4.max_row):
        for idx_c in (5, 6, 7):
            row_cells[idx_c - 1].number_format = "#,##0"
    _autofit_sheet(ws4)

    ws5 = wb.create_sheet("Xep_Hang_Sale_YTD")
    ws5.append(["Hang", "Sale NVKD", "PKD", "So don", "KH Active", "KH Moi (-1)", "Loi nhuan YTD", "DT VIP", "Ty trong (%)"])
    _style_header_row(ws5, 1, 9)
    for sr in sale_rows:
        ws5.append([
            sr["rank"], sr["sale_name"], sr["pkd"], sr["orders"],
            sr["active_custs"], sr["new_cust_cnt"], sr["profit_vnd"], sr["vip_rev_vnd"], sr["share_pct"],
        ])
    for row_cells in ws5.iter_rows(min_row=2, max_row=ws5.max_row):
        for idx_c in (4, 5, 6, 7, 8):
            row_cells[idx_c - 1].number_format = "#,##0"
    _autofit_sheet(ws5)

    wb.save(xlsx_path)

    csv_name = f"BaoCao_QuanTri_v22_{y_sel}_T01_T{m_to:02d}_{pkd_tag}_{ts_str}.csv"
    csv_path = DOWNLOADS_DIR / csv_name
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["B2_KET_QUA_PKD", f"{y_sel} T01-T{m_to:02d}", f"Loc: {pkd_clean}"])
        w.writerow(["PKD", "Orders", "Active_KH", "New_KH_-1", "Profit_YTD_VND", "VIP_Rev_VND", "Margin_Pct", "Plan_2026_VND", "Ach_2026_Pct"])
        for r in by_pkd_rows:
            w.writerow([r["pkd"], r["orders"], r["active_custs"], r["new_cust_cnt"], r["profit_vnd"], r["vip_rev_vnd"], r["margin_pct"], r["plan_2026_vnd"], r["ach_2026_pct"]])
        w.writerow([])
        w.writerow(["XU_HUONG_THANG"])
        w.writerow(["Thang", "Orders", "Active_KH", "New_KH", "Profit_VND", "VIP_Rev_VND", "MoM_Pct", "Luy_Ke_LN"])
        for mrow in monthly_trend:
            w.writerow([mrow["label"], mrow["orders"], mrow["active_custs"], mrow["new_cust_cnt"], mrow["profit_vnd"], mrow["vip_rev_vnd"], mrow["mom_pct"] if mrow["mom_pct"] is not None else "-", mrow["cum_profit_vnd"]])

    summary = (
        f"Báo cáo năm v22 [{pkd_clean}] T01-T{m_to:02d}/{y_sel}: Lợi nhuận YTD {scope_profit:,.0f} đ "
        f"({scope_ach}% KH 2026) | {scope_orders:,} đơn | {len(cust_ytd):,} KH active"
    )

    return {
        "year": y_sel,
        "to_month": m_to,
        "months_loaded": months_loaded,
        "pkd_filter": pkd_clean,
        "scope_summary": {
            "profit_vnd": round(scope_profit),
            "vip_rev_vnd": round(scope_vip),
            "orders": scope_orders,
            "active_custs": len(cust_ytd),
            "plan_2026_vnd": scope_plan,
            "ach_2026_pct": scope_ach,
            "margin_pct": round(scope_profit / scope_vip * 100.0, 1) if scope_vip > 0 else 0.0,
        },
        "by_pkd": by_pkd_rows,
        "monthly_trend": monthly_trend,
        "customer_tiers": customer_tiers,
        "top_customers": top_customers,
        "sale_ytd_ranking": sale_rows[:60],
        "v22_sheets": v22_ref["sheets_catalog"],
        "xlsx_file": xlsx_name,
        "csv_file": csv_name,
        "summary": summary,
    }


# ---------------------------------------------------------------------------
# MODULE C: THU VIEN SOP, POLICY & BIEU MAU PKD
# ---------------------------------------------------------------------------

def _scan_library_sources() -> List[Dict[str, Any]]:
    roots: List[Tuple[str, Path]] = [
        ("SOP & Quy trình Chung", KNOWLEDGE_DIR / "shared" / "sop"),
        ("Quy chuẩn Kinh doanh", KNOWLEDGE_DIR / "shared"),
        ("Cẩm nang & Đào tạo Sale", KNOWLEDGE_DIR / "sales"),
        ("Bảng giá & Cước phí", KNOWLEDGE_DIR / "pricing_tariffs"),
        ("Biểu mẫu PKD (OneDrive)", _resolve_pkd_templates_dir()),
    ]
    explicit_files: List[Tuple[str, Path]] = [
        ("Biểu mẫu & Báo cáo Chuẩn", P3_MGMT_XLSX),
        ("Biểu mẫu & Báo cáo Chuẩn", V22_XLSX),
    ]

    docs: List[Dict[str, Any]] = []
    seen_paths: set[str] = set()
    allowed_exts = {".md", ".txt", ".docx", ".xlsx", ".pdf", ".csv", ".json"}

    def _add_file(cat: str, fp: Path, root_label: str) -> None:
        if not fp.is_file():
            return
        name = fp.name
        if name.startswith("~$") or name.startswith(".") or name.endswith(".tmp"):
            return
        ext = fp.suffix.lower()
        if ext not in allowed_exts:
            return
        norm_p = str(fp.resolve())
        if norm_p.lower() in seen_paths:
            return
        seen_paths.add(norm_p.lower())
        stat = fp.stat()
        doc_id = hashlib.sha1(norm_p.lower().encode("utf-8")).hexdigest()[:12]
        previewable = ext in {".md", ".txt", ".docx", ".xlsx", ".csv", ".json"}
        docs.append({
            "doc_id": doc_id,
            "name": name,
            "category": cat,
            "ext": ext.lstrip(".").upper(),
            "size_kb": round(stat.st_size / 1024.0, 1),
            "modified": datetime.fromtimestamp(stat.st_mtime, VN_TZ).strftime("%d/%m/%Y %H:%M"),
            "location": root_label,
            "path": norm_p,
            "previewable": previewable,
        })

    for cat, rdir in roots:
        if not rdir.exists():
            continue
        # Only walk non-shared/sop subdirectories cleanly so shared/sop isn't duplicated under shared
        if cat == "Quy chuẩn Kinh doanh":
            for fp in sorted(rdir.glob("*")):
                _add_file(cat, fp, str(rdir))
        else:
            for fp in sorted(rdir.rglob("*")):
                _add_file(cat, fp, str(rdir))

    for cat, epath in explicit_files:
        if epath.exists():
            _add_file(cat, epath, str(epath.parent))

    docs.sort(key=lambda d: (d["category"], d["name"].lower()))
    with _DOC_INDEX_LOCK:
        _DOC_INDEX_CACHE.clear()
        for d in docs:
            _DOC_INDEX_CACHE[d["doc_id"]] = d
    return docs


def list_pkd_library(query: str = "", category: str = "ALL") -> Dict[str, Any]:
    docs = _scan_library_sources()
    q_low = (query or "").strip().lower()
    cat_clean = (category or "ALL").strip()

    cats: List[str] = sorted({d["category"] for d in docs})
    filtered: List[Dict[str, Any]] = []
    for d in docs:
        if cat_clean and cat_clean.upper() != "ALL" and d["category"] != cat_clean:
            continue
        if q_low and (q_low not in d["name"].lower() and q_low not in d["category"].lower()):
            continue
        filtered.append({k: v for k, v in d.items() if k != "path"})

    return {
        "ok": True,
        "total": len(filtered),
        "all_total": len(docs),
        "categories": cats,
        "docs": filtered,
    }


def resolve_pkd_library_path(doc_id: str) -> Optional[Tuple[Path, Dict[str, Any]]]:
    if not doc_id:
        return None
    with _DOC_INDEX_LOCK:
        entry = _DOC_INDEX_CACHE.get(doc_id)
    if entry is None:
        _scan_library_sources()
        with _DOC_INDEX_LOCK:
            entry = _DOC_INDEX_CACHE.get(doc_id)
    if not entry:
        return None
    fp = Path(entry["path"])
    return (fp, entry) if fp.is_file() else None


def _extract_docx_text(fp: Path) -> str:
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    blocks: List[str] = []
    with zipfile.ZipFile(fp, "r") as zf:
        if "word/document.xml" not in zf.namelist():
            return "(Không tìm thấy word/document.xml trong file Word)"
        xml_bytes = zf.read("word/document.xml")
    root = ET.fromstring(xml_bytes)
    body = root.find("w:body", ns)
    if body is None:
        return ""
    for child in body:
        tag = child.tag.split("}")[-1]
        if tag == "p":
            texts = [t.text for t in child.findall(".//w:t", ns) if t.text]
            line = "".join(texts).strip()
            if line:
                blocks.append(line)
        elif tag == "tbl":
            for tr in child.findall(".//w:tr", ns):
                cells = []
                for tc in tr.findall("./w:tc", ns):
                    t_parts = [t.text for t in tc.findall(".//w:t", ns) if t.text]
                    cells.append("".join(t_parts).strip().replace("\n", " "))
                if any(cells):
                    blocks.append(" | ".join(cells))
            blocks.append("")
    return "\n".join(blocks)


def _extract_xlsx_preview(fp: Path) -> str:
    wb = openpyxl.load_workbook(fp, data_only=True, read_only=True)
    lines: List[str] = [f"Sheets ({len(wb.sheetnames)}): {', '.join(wb.sheetnames)}", ""]
    try:
        for sname in wb.sheetnames[:2]:
            ws = wb[sname]
            lines.append(f"=== Sheet: {sname} (30 dòng đầu) ===")
            row_cnt = 0
            for r in ws.iter_rows(max_row=30, values_only=True):
                vals = [str(c).strip() if c is not None else "" for c in r[:12]]
                if any(vals):
                    lines.append(" | ".join(vals))
                    row_cnt += 1
            if row_cnt == 0:
                lines.append("(Sheet trống)")
            lines.append("")
    finally:
        wb.close()
    return "\n".join(lines)


def read_pkd_library_doc(doc_id: str) -> Dict[str, Any]:
    resolved = resolve_pkd_library_path(doc_id)
    if not resolved:
        return {"ok": False, "error": "Không tìm thấy tài liệu trong thư viện PKD."}
    fp, entry = resolved
    ext = fp.suffix.lower()
    content = ""
    mode = "text"
    try:
        if ext in {".md", ".txt", ".csv", ".json"}:
            content = fp.read_text(encoding="utf-8", errors="replace")
            mode = "markdown" if ext == ".md" else "text"
        elif ext == ".docx":
            content = _extract_docx_text(fp)
            mode = "text"
        elif ext == ".xlsx":
            content = _extract_xlsx_preview(fp)
            mode = "text"
        else:
            content = f"Định dạng {ext} chưa hỗ trợ xem trực tiếp trên trình duyệt. Vui lòng bấm 'Tải xuống file gốc'."
            mode = "binary"
    except Exception as ex:
        return {"ok": False, "error": f"Lỗi đọc file: {ex}"}

    truncated = False
    if len(content) > 100_000:
        content = content[:100_000] + "\n\n... (Nội dung quá dài, đã rút gọn bản xem trước - hãy tải file gốc để xem đầy đủ)"
        truncated = True

    return {
        "ok": True,
        "doc": {k: v for k, v in entry.items() if k != "path"},
        "mode": mode,
        "truncated": truncated,
        "content": content,
    }
