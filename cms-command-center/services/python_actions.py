"""Direct Python execution engines for CMS reporting, Customer Awards 2026, and VIP+1 batch upgrades."""

from __future__ import annotations

import calendar
import csv
import glob
import re
import unicodedata
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

import openpyxl

from services import cms_service as cms_svc

VN_TZ = timezone(timedelta(hours=7))
DOWNLOADS_DIR = Path.home() / "Downloads"
EXPORTS_ROOT = DOWNLOADS_DIR / "cms_erk_exports"

EXCLUDED_ORDERS_ALWAYS = {
    "F771-2698",
    "A481-1321",
    "F771-2727",
    *{
        f"I987-{n}"
        for n in (
            170, 169, 154, 167, 166, 168, 171, 185, 186, 187, 184, 178, 181,
            183, 180, 155, 172, 177, 182, 173, 190, 209, 210, 203, 208, 189,
            204, 202, 206, 205, 194, 200, 201, 192, 195, 196, 207, 198,
        )
    },
}
EXCLUDED_ORDERS_CIF = {"J495-19", "J211-2", "J211-3"}
EXCLUDED_CUSTS = {"J984", "J852", "J582"}
MERGE_CUST_MAP = {"I999": "F771"}
DISPLAY_CUST_CODE = {"F771": "F771 (I999)"}

LEVEL_ID_BY_NAME = {"BASIC": 0, "PRO": 1, "PREMIUM": 2, "ELITE": 3}
LEVEL_NAME_BY_ID = {0: "BASIC", 1: "PRO", 2: "PREMIUM", 3: "ELITE", 4: "ELITE+"}


def _nfc(val: Any) -> str:
    if val is None:
        return ""
    return unicodedata.normalize("NFC", str(val))


def _emit(on_progress: Optional[Callable[[str], None]], msg: str) -> None:
    if on_progress:
        try:
            on_progress(msg)
        except Exception:
            pass


def _parse_dt(val: Any) -> Optional[datetime]:
    if not val:
        return None
    if isinstance(val, datetime):
        return val.replace(tzinfo=None)
    if isinstance(val, date):
        return datetime(val.year, val.month, val.day)
    s = str(val).strip()
    if not s:
        return None
    m_ms = re.search(r"/Date\((-?\d+)", s)
    if m_ms:
        ms = int(m_ms.group(1))
        if ms <= 0:
            return None
        return datetime.fromtimestamp(ms / 1000.0, tz=timezone.utc).astimezone(VN_TZ).replace(tzinfo=None)
    for fmt in ("%m/%d/%Y %H:%M:%S", "%m/%d/%Y", "%d/%m/%Y %H:%M:%S", "%d/%m/%Y", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
        try:
            return datetime.strptime(s, fmt)
        except ValueError:
            pass
    return None


def _parse_dmy_strict(raw: str, default: Optional[datetime] = None) -> Optional[datetime]:
    s = (raw or "").strip()
    if not s:
        return default
    for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y"):
        try:
            return datetime.strptime(s, fmt)
        except ValueError:
            pass
    raise ValueError(f"Ngay khong dung dinh dang dd/MM/yyyy: '{s}'")


def _fmt_csv_num(val: float, decimals: int) -> str:
    if val is None or abs(val) < 1e-9:
        return ""
    r = round(val, decimals)
    if abs(r) < 1e-9:
        return ""
    if decimals == 0:
        return str(int(round(val)))
    return f"{r:.{decimals}f}".rstrip("0").rstrip(".")


def _save_csv_with_fallback(target_path: Path, headers: List[str], rows: List[List[Any]]) -> Tuple[Path, bool]:
    """Write UTF-8 BOM CRLF CSV; fallback to _CapNhat suffix if locked in Excel."""
    target_path.parent.mkdir(parents=True, exist_ok=True)
    candidates = [
        target_path,
        target_path.with_name(target_path.stem + "_CapNhat" + target_path.suffix),
        target_path.with_name(f"{target_path.stem}_CapNhat_{datetime.now(VN_TZ).strftime('%H%M%S')}{target_path.suffix}"),
    ]
    for idx, p in enumerate(candidates):
        try:
            with p.open("w", encoding="utf-8-sig", newline="") as f:
                w = csv.writer(f, lineterminator="\r\n")
                w.writerow([_nfc(h) for h in headers])
                w.writerows(rows)
            return p, idx > 0
        except PermissionError:
            continue
    raise PermissionError(f"File {target_path.name} dang bi khoa ghi.")


def mask_company_name(raw_name: str) -> str:
    """Mask >50% of core company/brand words while preserving legal entity prefixes (Unicode NFC)."""
    if not raw_name:
        return ""
    name = " ".join(_nfc(raw_name).strip().rstrip(".").split())
    if not name:
        return ""
    prefixes = [
        (r"^(?:CÔNG\s+TY|CONG\s+TY)\s+TNHH\s+MTV\b", "Công ty TNHH MTV"),
        (r"^(?:CÔNG\s+TY|CONG\s+TY)\s+TNHH\b", "Công ty TNHH"),
        (r"^(?:CÔNG\s+TY|CONG\s+TY)\s+(?:CỔ\s+PHẦN|CP)\b", "Công ty CP"),
        (r"^(?:CÔNG\s+TY|CONG\s+TY)\b", "Công ty"),
        (r"^HỘ\s+KINH\s+DOANH\b", "Hộ KD"),
        (r"^CỬA\s+HÀNG\s+KINH\s+DOANH\b", "Cửa hàng KD"),
        (r"^CỬA\s+HÀNG\b", "Cửa hàng"),
    ]
    out_prefix: List[str] = []
    rest = name
    for pat, repl in prefixes:
        m = re.match(pat, rest, re.I)
        if m:
            out_prefix.append(repl)
            rest = rest[m.end() :].strip()
            break
    if out_prefix:
        desc_patterns = [
            (r"^(?:THƯƠNG\s+MẠI\s*(?:&|VÀ)?\s*DỊCH\s+VỤ|TM\s*(?:&|VÀ)?\s*DV)\b", "TM & DV"),
            (r"^(?:THƯƠNG\s+MẠI\s*(?:&|VÀ)?\s*SẢN\s+XUẤT|TM\s*(?:&|VÀ)?\s*SX)\b", "TM & SX"),
            (r"^(?:SẢN\s+XUẤT\s*(?:&|VÀ)?\s*THƯƠNG\s+MẠI|SX\s*(?:&|VÀ)?\s*TM)\b", "SX & TM"),
            (r"^(?:SẢN\s+XUẤT\s*(?:&|VÀ)?\s*DỊCH\s+VỤ|SX\s*(?:&|VÀ)?\s*DV)\b", "SX & DV"),
            (r"^(?:ĐẦU\s+TƯ\s*(?:&|VÀ)?\s*PHÁT\s+TRIỂN|ĐT\s*(?:&|VÀ)?\s*PT)\b", "ĐT & PT"),
            (r"^(?:ĐẦU\s+TƯ\s*(?:&|VÀ)?\s*THƯƠNG\s+MẠI|ĐT\s*(?:&|VÀ)?\s*TM)\b", "ĐT & TM"),
            (
                r"^(?:XUẤT\s+NHẬP\s+KHẨU|XNK)\s*(?:&|VÀ)?\s*(?:THƯƠNG\s+MẠI|TM)?\s*(?:&|VÀ)?\s*(?:DỊCH\s+VỤ|DV)?\b",
                None,
            ),
            (r"^(?:THƯƠNG\s+MẠI\s+QUỐC\s+TẾ)\b", "TM Quốc Tế"),
            (r"^(?:QUỐC\s+TẾ)\b", "Quốc Tế"),
            (r"^(?:THƯƠNG\s+MẠI)\b", "TM"),
            (r"^(?:CÔNG\s+NGHỆ)\b", "Công Nghệ"),
        ]
        for pat, repl in desc_patterns:
            m = re.match(pat, rest, re.I)
            if m:
                rem = rest[m.end() :].strip()
                if rem:
                    if repl is None:
                        txt = m.group(0).upper()
                        parts = []
                        if "XUẤT NHẬP KHẨU" in txt or "XNK" in txt:
                            parts.append("XNK")
                        if "THƯƠNG MẠI" in txt or "TM" in txt:
                            parts.append("TM")
                        if "DỊCH VỤ" in txt or "DV" in txt:
                            parts.append("DV")
                        out_prefix.append(
                            " & ".join(parts)
                            if len(parts) == 2
                            else (f"{parts[0]} {parts[1]} & {parts[2]}" if len(parts) >= 3 else parts[0])
                        )
                    else:
                        out_prefix.append(repl)
                    rest = rem
                break

    masked_tokens: List[str] = []
    for tok in rest.split():
        clean = tok.strip(".,-()")
        if not clean or clean in ("&", "-"):
            continue
        if clean.isdigit():
            masked_tokens.append(clean)
        else:
            masked_tokens.append(f"{clean[0].upper()}***")
    return _nfc(" ".join(out_prefix + masked_tokens))


# ==============================================================================
# 1. DEBIT PROFIT + VIP REVENUE + % PROFIT MARGIN (DIRECT PYTHON, NO DASHBOARD)
# ==============================================================================
def _index_existing_ytd_files(year: int) -> Tuple[Dict[Tuple[str, str], Path], Dict[int, Path]]:
    """Index existing DSdebitdonhanghoanthanh & DSloinhuan files in ytd_{year}_M* by inspecting row 2."""
    debit_map: Dict[Tuple[str, str], Path] = {}
    rev_map: Dict[int, Path] = {}

    for ydir in sorted(EXPORTS_ROOT.glob(f"ytd_{year}_M*"), key=lambda p: p.stat().st_mtime, reverse=True):
        if not ydir.is_dir():
            continue
        for fp in ydir.glob("DSdebitdonhanghoanthanh*.xlsx"):
            try:
                wb = openpyxl.load_workbook(fp, read_only=True, data_only=True)
                ws = wb.active
                r2 = next(ws.iter_rows(min_row=2, max_row=2, max_col=2, values_only=True), ())
                wb.close()
                txt = str(r2[0] or "") if r2 else ""
                m = re.search(r"(\d{2}/\d{2}/\d{4})\D+(\d{2}/\d{2}/\d{4})", txt)
                if m:
                    key = (m.group(1), m.group(2))
                    debit_map.setdefault(key, fp)
            except Exception:
                pass
        rev_files = sorted(ydir.glob("DSloinhuan*.xlsx"))
        if len(rev_files) == 12 and not rev_map:
            for m_idx, fp in enumerate(rev_files, 1):
                rev_map[m_idx] = fp
    return debit_map, rev_map


def run_profit_debit_ytd(
    year: int = 2026,
    to_month: int = 12,
    force_refresh: bool = False,
    on_progress: Optional[Callable[[str], None]] = None,
) -> Dict[str, Any]:
    """Aggregate pure Debit Profit + Revenue + Profit Margin % directly from CMS in Python."""
    now_vn = datetime.now(VN_TZ)
    safe_year = max(2020, min(int(year or now_vn.year), now_vn.year + 1))
    safe_month = max(1, min(int(to_month or now_vn.month), 12))
    if safe_year == now_vn.year:
        eff_to_month = min(safe_month, now_vn.month)
    elif safe_year > now_vn.year:
        raise ValueError(f"Nam {safe_year} chua phat sinh du lieu.")
    else:
        eff_to_month = safe_month

    erk = cms_svc.get_erk_module()
    cache_dir = EXPORTS_ROOT / f"debit_cache_{safe_year}"
    cache_dir.mkdir(parents=True, exist_ok=True)

    hist_debit, hist_rev = ({}, {}) if force_refresh else _index_existing_ytd_files(safe_year)

    # Build download/load task list
    debit_tasks: List[Tuple[int, str, str, Path, bool]] = []
    rev_tasks: List[Tuple[int, Path, bool]] = []

    for m in range(1, eff_to_month + 1):
        is_closed_month = (safe_year < now_vn.year) or (m < now_vn.month)
        last_day = calendar.monthrange(safe_year, m)[1]
        for s_d, e_d in (
            (f"01/{m:02d}/{safe_year}", f"10/{m:02d}/{safe_year}"),
            (f"11/{m:02d}/{safe_year}", f"20/{m:02d}/{safe_year}"),
            (f"21/{m:02d}/{safe_year}", f"{last_day:02d}/{m:02d}/{safe_year}"),
        ):
            s_tag = datetime.strptime(s_d, "%d/%m/%Y").strftime("%Y%m%d")
            e_tag = datetime.strptime(e_d, "%d/%m/%Y").strftime("%Y%m%d")
            cpath = cache_dir / f"Debit_{s_tag}_{e_tag}.xlsx"
            cached = None
            if not force_refresh and is_closed_month:
                if cpath.exists() and cpath.stat().st_size > 2000:
                    cached = cpath
                elif (s_d, e_d) in hist_debit and hist_debit[(s_d, e_d)].stat().st_size > 2000:
                    cached = hist_debit[(s_d, e_d)]
            debit_tasks.append((m, s_d, e_d, cached or cpath, cached is not None))

        rpath = cache_dir / f"DbRev_{safe_year}_M{m:02d}.xlsx"
        rcached = None
        if not force_refresh and is_closed_month:
            if rpath.exists() and rpath.stat().st_size > 2000:
                rcached = rpath
            elif m in hist_rev and hist_rev[m].stat().st_size > 2000:
                rcached = hist_rev[m]
        rev_tasks.append((m, rcached or rpath, rcached is not None))

    total_steps = len(debit_tasks) + len(rev_tasks)
    completed = 0
    _emit(on_progress, f"Chuan bi tai du lieu {eff_to_month} thang nam {safe_year} ({total_steps} khoi)...")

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
            year=safe_year,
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
            if completed % 4 == 0 or completed == total_steps:
                _emit(on_progress, f"Dang tai & doc du lieu CMS: {completed}/{total_steps} khoi...")

    # Parse Debit Profit orders (deduplicated by order_code)
    _emit(on_progress, "Dang khop ma don & tong hop LN Debit...")
    debit_orders: Dict[str, Tuple[str, str, int, float]] = {}  # ocode -> (cust, sale, month, profit)
    for chunk_m, fp in sorted(debit_files):
        wb = openpyxl.load_workbook(fp, read_only=True, data_only=True)
        ws = wb["Đơn hàng hoàn thành"] if "Đơn hàng hoàn thành" in wb.sheetnames else wb.active
        col_map: Dict[str, int] = {}
        hdr_ready = False
        for idx, row in enumerate(ws.iter_rows(values_only=True)):
            if idx == 3:
                hdr = [str(x).strip() if x is not None else "" for x in row]
                col_map = {h: j for j, h in enumerate(hdr)}
                hdr_ready = True
            elif idx >= 4 and hdr_ready:
                ord_idx = col_map.get("Mã Đơn", 6)
                if ord_idx >= len(row) or not row[ord_idx]:
                    continue
                ocode = _nfc(row[ord_idx]).strip()
                if not ocode or ocode in debit_orders:
                    continue
                cust_idx = col_map.get("Khách hàng", 5)
                cust = (
                    _nfc(row[cust_idx]).strip()
                    if cust_idx < len(row) and row[cust_idx]
                    else ocode.split("-")[0].strip()
                )
                sale_idx = col_map.get("Báo giá", 2)
                sale = _nfc(row[sale_idx]).strip() if sale_idx < len(row) and row[sale_idx] else ""
                ln_idx = col_map.get("Lợi nhuận", len(row) - 1)
                ln_val = erk.safe_float(row[ln_idx] if ln_idx < len(row) else 0)
                dt_idx = col_map.get("Ngày hoàn thành lương", 9)
                dt_val = _parse_dt(row[dt_idx]) if dt_idx < len(row) else None
                ord_m = dt_val.month if (dt_val and dt_val.year == safe_year) else chunk_m
                debit_orders[ocode] = (cust, sale, ord_m, ln_val)
        wb.close()

    # Parse Revenue (Col 11 ONLY — NEVER Dashboard Profit Col 12)
    rev_by_order: Dict[str, float] = {}
    for _, fp in sorted(rev_files):
        wb = openpyxl.load_workbook(fp, read_only=True, data_only=True)
        ws = wb["LỢI NHUẬN ĐƠN"] if "LỢI NHUẬN ĐƠN" in wb.sheetnames else wb.active
        for idx, row in enumerate(ws.iter_rows(values_only=True)):
            if idx < 4 or len(row) < 12 or not row[1]:
                continue
            ocode = _nfc(row[1]).strip()
            if ocode and ocode not in rev_by_order:
                rev_by_order[ocode] = erk.safe_float(row[11])
        wb.close()

    # Aggregate by customer and month
    cust_bucket: Dict[str, Dict[str, Any]] = {}
    month_bucket: Dict[int, Dict[str, Any]] = {
        m: {"month": m, "orders": 0, "revenue_vnd": 0.0, "profit_debit_vnd": 0.0}
        for m in range(1, eff_to_month + 1)
    }

    for ocode, (cust, sale, ord_m, ln_val) in debit_orders.items():
        rev_val = rev_by_order.get(ocode, 0.0)
        cb = cust_bucket.get(cust)
        if cb is None:
            cb = {"customer_code": cust, "sale": sale, "orders": 0, "revenue_vnd": 0.0, "profit_debit_vnd": 0.0}
            cust_bucket[cust] = cb
        if sale:
            cb["sale"] = sale
        cb["orders"] += 1
        cb["revenue_vnd"] += rev_val
        cb["profit_debit_vnd"] += ln_val

        mb = month_bucket.get(ord_m)
        if mb is not None:
            mb["orders"] += 1
            mb["revenue_vnd"] += rev_val
            mb["profit_debit_vnd"] += ln_val

    customers_sorted: List[Dict[str, Any]] = []
    for cb in cust_bucket.values():
        rev_r = round(cb["revenue_vnd"])
        ln_r = round(cb["profit_debit_vnd"])
        margin = round((ln_r / rev_r) * 100.0, 2) if rev_r > 0 else None
        customers_sorted.append(
            {
                "customer_code": cb["customer_code"],
                "sale": cb["sale"],
                "orders": cb["orders"],
                "revenue_vnd": rev_r,
                "profit_debit_vnd": ln_r,
                "margin_pct": margin,
            }
        )
    customers_sorted.sort(key=lambda x: (-x["profit_debit_vnd"], -x["revenue_vnd"], x["customer_code"]))

    monthly_rows: List[Dict[str, Any]] = []
    for m in range(1, eff_to_month + 1):
        mb = month_bucket[m]
        rev_m = round(mb["revenue_vnd"])
        ln_m = round(mb["profit_debit_vnd"])
        monthly_rows.append(
            {
                "month": m,
                "label": f"T{m:02d}/{safe_year}",
                "orders": mb["orders"],
                "revenue_vnd": rev_m,
                "profit_debit_vnd": ln_m,
                "margin_pct": round((ln_m / rev_m) * 100.0, 2) if rev_m > 0 else 0.0,
            }
        )

    total_rev = sum(x["revenue_vnd"] for x in customers_sorted)
    total_ln = sum(x["profit_debit_vnd"] for x in customers_sorted)
    overall_margin = round((total_ln / total_rev) * 100.0, 2) if total_rev > 0 else 0.0

    # Export CSV (strictly NO Dashboard Profit column)
    csv_target = DOWNLOADS_DIR / f"Tong_Hop_LN_Debit_Ty_Suat_{safe_year}_M{eff_to_month:02d}.csv"
    csv_headers = [
        "Ma_KH",
        "Sale_Bao_Gia",
        "So_Don_Hoan_Thanh",
        "Doanh_Thu_VND",
        "Loi_Nhuan_Debit_VND",
        "Ty_Suat_LN_Tren_DT_Pct",
    ]
    csv_rows = [
        [
            c["customer_code"],
            c["sale"],
            c["orders"],
            c["revenue_vnd"],
            c["profit_debit_vnd"],
            c["margin_pct"] if c["margin_pct"] is not None else 0,
        ]
        for c in customers_sorted
    ]
    saved_path, _ = _save_csv_with_fallback(csv_target, csv_headers, csv_rows)

    summary = (
        f"Năm {safe_year} (T01–T{eff_to_month:02d}): {len(customers_sorted)} KH | "
        f"{len(debit_orders):,} đơn hoàn thành | DT: {total_rev:,.0f} đ | "
        f"LN Debit: {total_ln:,.0f} đ | Tỷ suất: {overall_margin:.2f}%."
    )
    return {
        "ok": True,
        "year": safe_year,
        "to_month": eff_to_month,
        "customer_count": len(customers_sorted),
        "unique_orders": len(debit_orders),
        "total_revenue_vnd": total_rev,
        "total_profit_debit_vnd": total_ln,
        "overall_margin_pct": overall_margin,
        "monthly": monthly_rows,
        "top_customers": customers_sorted[:80],
        "csv_file": saved_path.name,
        "summary": summary,
    }


# ==============================================================================
# 2. CUSTOMER AWARDS 2026 (ALL 4 MODES IN DIRECT PYTHON)
# ==============================================================================
def _find_latest_export(folder: Path, prefix: str) -> Optional[Path]:
    files = sorted(folder.glob(f"{prefix}*.xlsx"))
    return files[-1] if files else None


def _ensure_awards_exports(
    need_q1_q3: bool,
    need_vip: bool,
    force_refresh: bool,
    on_progress: Optional[Callable[[str], None]],
) -> Dict[str, Any]:
    """Download/reuse daily CMS exports needed for Customer Awards 2026."""
    now_vn = datetime.now(VN_TZ)
    today_iso = now_vn.strftime("%Y-%m-%d")
    today_dmy = now_vn.strftime("%d/%m/%Y")
    day_dir = EXPORTS_ROOT / today_iso
    day_dir.mkdir(parents=True, exist_ok=True)
    erk = cms_svc.get_erk_module()

    def _get_or_dl(prefix: str, dl_fn: Callable[[Any, Path], Dict[str, Any]], search_historical: bool = False) -> Path:
        if not force_refresh:
            cur = _find_latest_export(day_dir, prefix)
            if cur and cur.stat().st_size > 1500:
                return cur
            if search_historical:
                hist = sorted(EXPORTS_ROOT.glob(f"**/{prefix}*.xlsx"), reverse=True)
                for h in hist:
                    if h.stat().st_size > 1500:
                        return h
        c = erk.CMSClient(timeout=180)
        res = dl_fn(c, day_dir)
        return Path(res["file_path"])

    specs: List[Tuple[str, Callable[[Any, Path], Dict[str, Any]], bool]] = [
        ("contracts_full_", lambda c, d: c.export_contracts_excel("01/01/2020", today_dmy, d, f"contracts_full_{today_iso}.xlsx"), False),
        ("pkg_q4_", lambda c, d: c._post_download("/customer/ExportDbOrderPackage", {"officeId": "", "userId": "", "year": "2026", "month": "", "quarter": "4"}, d, f"pkg_q4_{today_iso}.xlsx"), False),
        ("pkg_m10_", lambda c, d: c._post_download("/customer/ExportDbOrderPackage", {"officeId": "", "userId": "", "year": "2026", "month": "10", "quarter": ""}, d, f"pkg_m10_{today_iso}.xlsx"), False),
        ("pkg_m11_", lambda c, d: c._post_download("/customer/ExportDbOrderPackage", {"officeId": "", "userId": "", "year": "2026", "month": "11", "quarter": ""}, d, f"pkg_m11_{today_iso}.xlsx"), False),
        ("pkg_m12_", lambda c, d: c._post_download("/customer/ExportDbOrderPackage", {"officeId": "", "userId": "", "year": "2026", "month": "12", "quarter": ""}, d, f"pkg_m12_{today_iso}.xlsx"), False),
    ]
    if need_vip:
        specs.extend([
            ("vip_m10_", lambda c, d: c.export_revenue_vip_excel(2026, d, f"vip_m10_{today_iso}.xlsx", month=10), True),
            ("vip_m11_", lambda c, d: c.export_revenue_vip_excel(2026, d, f"vip_m11_{today_iso}.xlsx", month=11), True),
            ("vip_m12_", lambda c, d: c.export_revenue_vip_excel(2026, d, f"vip_m12_{today_iso}.xlsx", month=12), False),
        ])
    if need_q1_q3:
        specs.extend([
            ("pkg_q1_", lambda c, d: c._post_download("/customer/ExportDbOrderPackage", {"officeId": "", "userId": "", "year": "2026", "month": "", "quarter": "1"}, d, f"pkg_q1_{today_iso}.xlsx"), True),
            ("pkg_q2_", lambda c, d: c._post_download("/customer/ExportDbOrderPackage", {"officeId": "", "userId": "", "year": "2026", "month": "", "quarter": "2"}, d, f"pkg_q2_{today_iso}.xlsx"), True),
            ("pkg_q3_", lambda c, d: c._post_download("/customer/ExportDbOrderPackage", {"officeId": "", "userId": "", "year": "2026", "month": "", "quarter": "3"}, d, f"pkg_q3_{today_iso}.xlsx"), True),
        ])

    _emit(on_progress, f"Dang kiem tra / tai {len(specs)} file nguon CMS...")
    paths: Dict[str, Path] = {}
    with ThreadPoolExecutor(max_workers=4) as pool:
        futs = {pool.submit(_get_or_dl, pref, fn, hist): pref for pref, fn, hist in specs}
        done = 0
        for fut in as_completed(futs):
            pref = futs[fut]
            paths[pref] = fut.result()
            done += 1
            if done % 3 == 0 or done == len(specs):
                _emit(on_progress, f"Da nap {done}/{len(specs)} file du lieu CMS...")
    return {"day_dir": day_dir, "paths": paths}


def _load_masked_contracts(contracts_path: Path) -> Dict[str, str]:
    wb = openpyxl.load_workbook(contracts_path, read_only=True, data_only=True)
    ws = wb["Sheet1"] if "Sheet1" in wb.sheetnames else wb.active
    hd_rows = []
    for idx, r in enumerate(ws.iter_rows(values_only=True)):
        if idx >= 4 and r and len(r) > 5 and r[2]:
            cust = _nfc(r[2]).strip()
            name = _nfc(r[5]).strip()
            dt_hl = _parse_dt(r[10] if len(r) > 10 else None) or datetime(1900, 1, 1)
            if name:
                hd_rows.append((dt_hl, cust, name))
    wb.close()
    hd_rows.sort(key=lambda x: x[0])
    out: Dict[str, str] = {}
    for _, cust, name in hd_rows:
        out[cust] = mask_company_name(name)
    return out


def _load_orders_and_customers(pkg_q4_path: Path) -> Dict[str, Any]:
    wb = openpyxl.load_workbook(pkg_q4_path, read_only=True, data_only=True)
    orders_raw = [
        r for idx, r in enumerate(wb["ĐƠN HÀNG"].iter_rows(values_only=True))
        if idx >= 4 and r and len(r) > 5 and r[1]
    ]
    vip_map: Dict[str, str] = {}
    cust_reg_dt: Dict[str, Optional[datetime]] = {}
    cust_sale_map: Dict[str, str] = {}
    for sh in ("KHÁCH HÀNG ĐANG SDDV", "KHÁCH HÀNG MỚI SDDV"):
        if sh not in wb.sheetnames:
            continue
        for idx, r in enumerate(wb[sh].iter_rows(values_only=True)):
            if idx >= 4 and r and len(r) > 2 and r[1]:
                c = _nfc(r[1]).strip()
                v = _nfc(r[2]).strip().upper()
                vip_map[c] = "BASIC" if (not v or v == "BASIC") else f"VIP {v}"
                if len(r) > 4:
                    cust_reg_dt[c] = _parse_dt(r[4])
                if len(r) > 5 and r[5]:
                    cust_sale_map[c] = _nfc(r[5]).strip()
    new_custs = set()
    if "KHÁCH HÀNG MỚI SDDV" in wb.sheetnames:
        new_custs = {
            _nfc(r[1]).strip()
            for idx, r in enumerate(wb["KHÁCH HÀNG MỚI SDDV"].iter_rows(values_only=True))
            if idx >= 4 and r and r[1]
        }
    wb.close()
    return {
        "orders_raw": orders_raw,
        "vip_map": vip_map,
        "cust_reg_dt": cust_reg_dt,
        "cust_sale_map": cust_sale_map,
        "new_custs": new_custs,
    }


def _load_packages_index(priority_paths: List[Path], target_orders: List[str]) -> Dict[str, List[float]]:
    """Aggregate [weight_kg, volume_m3, pkg_count] per order from Excel exports + live CMS fallback."""
    pkgs: Dict[str, List[float]] = defaultdict(lambda: [0.0, 0.0, 0])
    seen_pkg = set()
    other_files = sorted(glob.glob(str(EXPORTS_ROOT / "**" / "*DSkhach_don_kienhang*.xlsx"), recursive=True), reverse=True)

    scan_files: List[Path] = []
    seen_rp = set()
    for f in [str(p) for p in priority_paths if p] + other_files:
        rp = str(Path(f).resolve())
        if rp not in seen_rp and "_CapNhat" not in rp and "BACKUP" not in rp and Path(rp).exists():
            seen_rp.add(rp)
            scan_files.append(Path(rp))

    for fp in scan_files:
        try:
            wb = openpyxl.load_workbook(fp, read_only=True, data_only=True)
            if "KIỆN HÀNG" in wb.sheetnames:
                for idx, r in enumerate(wb["KIỆN HÀNG"].iter_rows(values_only=True)):
                    if idx >= 4 and r and len(r) > 11 and r[1] and r[2]:
                        pcode = _nfc(r[1]).strip()
                        if pcode in seen_pkg:
                            continue
                        seen_pkg.add(pcode)
                        ocode = _nfc(r[2]).strip()
                        tw = 6769.89 if pcode == "P-J758101" else float(r[10] or 0)
                        tm = float(r[11] or 0)
                        pkgs[ocode][0] += tw
                        pkgs[ocode][1] += tm
                        pkgs[ocode][2] += 1
            wb.close()
        except Exception:
            pass

    no_pkg = [oc for oc in set(target_orders) if pkgs[oc][2] == 0 and oc != "J723-7"]
    if no_pkg:
        erk = cms_svc.get_erk_module()

        def _chk_live(oc: str) -> Tuple[str, int, float, float]:
            c = erk.CMSClient(timeout=20)
            res = c.search_packages(keyword=oc, status=-1, page=1, page_size=50)
            ew, ev, ec = 0.0, 0.0, 0
            for car in res.get("listGrCar") or []:
                for lot in car.get("ListFileSys") or []:
                    for w in lot.get("ListWallet") or []:
                        for p in w.get("ListPackage") or []:
                            if _nfc(p.get("OrderCode")).strip() == oc:
                                ec += 1
                                ew += float(p.get("TotalWeight") or 0)
                                ev += float(p.get("TotalVolumn") or 0)
            return oc, ec, ew, ev

        with ThreadPoolExecutor(max_workers=8) as pool:
            for oc, ec, ew, ev in pool.map(_chk_live, no_pkg):
                if ec > 0:
                    pkgs[oc] = [ew, ev, ec]

    # Rule 7 override for J723-7
    pkgs["J723-7"] = [5000.0, 11.0, 1]
    return pkgs


def run_customer_awards(
    mode: str,
    params: Dict[str, Any],
    on_progress: Optional[Callable[[str], None]] = None,
) -> Dict[str, Any]:
    """Run any of the 4 Customer Awards 2026 modes directly in Python."""
    aw_mode = (mode or "ranking").strip()
    force_refresh = bool(params.get("force_refresh", False))
    now_vn = datetime.now(VN_TZ)
    today_dmy = now_vn.strftime("%d/%m/%Y")

    need_vip = aw_mode in ("ranking", "top_week", "month_completed")
    need_q1_q3 = aw_mode == "ranking"

    exp_info = _ensure_awards_exports(need_q1_q3=need_q1_q3, need_vip=need_vip, force_refresh=force_refresh, on_progress=on_progress)
    paths = exp_info["paths"]

    _emit(on_progress, "Dang doc hop dong, don hang & khach hang...")
    masked_map = _load_masked_contracts(paths["contracts_full_"])
    q4_info = _load_orders_and_customers(paths["pkg_q4_"])
    orders_raw = q4_info["orders_raw"]
    vip_map = q4_info["vip_map"]
    cust_reg_dt = q4_info["cust_reg_dt"]
    cust_sale_map = q4_info["cust_sale_map"]
    new_custs = q4_info["new_custs"]

    vip_rev: Dict[str, float] = {}
    if need_vip:
        for vp_key in ("vip_m10_", "vip_m11_", "vip_m12_"):
            vp_path = paths.get(vp_key)
            if not vp_path or not vp_path.exists():
                continue
            wb = openpyxl.load_workbook(vp_path, read_only=True, data_only=True)
            if "Doanh thu ĐƠN (VIP)" in wb.sheetnames:
                for idx, r in enumerate(wb["Doanh thu ĐƠN (VIP)"].iter_rows(values_only=True)):
                    if idx >= 4 and r and len(r) > 8 and r[1]:
                        vip_rev[_nfc(r[1]).strip()] = float(r[8] or 0)
            if "Doanh thu Khách (VIP)" in wb.sheetnames:
                for idx, r in enumerate(wb["Doanh thu Khách (VIP)"].iter_rows(values_only=True)):
                    if idx >= 4 and r and len(r) > 3 and r[1]:
                        c = _nfc(r[1]).strip()
                        if c not in vip_map and r[3]:
                            v = _nfc(r[3]).strip().upper()
                            vip_map[c] = "BASIC" if (not v or v == "BASIC") else f"VIP {v}"
            wb.close()

    q4_start = datetime(2026, 10, 1)

    # ---- MODE: MILESTONE (NHIEM VU CHANG) ----
    if aw_mode == "milestone":
        dt_from = _parse_dmy_strict(params.get("from_date", ""))
        dt_to = _parse_dmy_strict(params.get("to_date", "") or today_dmy).replace(hour=23, minute=59, second=59)
        min_ord = max(1, int(params.get("min_orders") or 2))
        note = str(params.get("milestone_note") or "").strip()

        by_cust: Dict[str, Dict[str, Any]] = defaultdict(lambda: {"orders": [], "sale": ""})
        for r in orders_raw:
            ocode = _nfc(r[1]).strip()
            raw_cust = ocode.split("-")[0].strip()
            cust = MERGE_CUST_MAP.get(raw_cust, raw_cust)
            # Rule 6: KEEP 3 CIF orders in milestone; exclude cancelled & always-excluded orders/custs
            if ocode in EXCLUDED_ORDERS_ALWAYS or raw_cust in EXCLUDED_CUSTS or cust in EXCLUDED_CUSTS:
                continue
            st = _nfc(r[5]).strip().lower()
            if "hủy" in st:
                continue
            od = _parse_dt(r[3])
            if od and dt_from <= od <= dt_to:
                by_cust[cust]["orders"].append(ocode)
                sale = _nfc(r[7] if len(r) > 7 else "").strip() or cust_sale_map.get(cust, "")
                if sale:
                    by_cust[cust]["sale"] = sale

        exact_rows: List[Dict[str, Any]] = []
        above_rows: List[Dict[str, Any]] = []
        for cust, info in by_cust.items():
            ocodes = sorted(set(info["orders"]))
            cnt = len(ocodes)
            if cnt < min_ord:
                continue
            item = {
                "customer_code": DISPLAY_CUST_CODE.get(cust, cust),
                "masked_name": masked_map.get(cust, ""),
                "vip": vip_map.get(cust, "BASIC"),
                "sale": info["sale"] or cust_sale_map.get(cust, ""),
                "order_count": cnt,
                "order_codes": ", ".join(ocodes),
                "group": f"Dung {min_ord} don" if cnt == min_ord else f"Tu {min_ord + 1} don tro len",
            }
            if cnt == min_ord:
                exact_rows.append(item)
            else:
                above_rows.append(item)

        exact_rows.sort(key=lambda x: (-x["order_count"], x["customer_code"]))
        above_rows.sort(key=lambda x: (-x["order_count"], x["customer_code"]))
        all_rows = exact_rows + above_rows

        fname = f"Nhiem_Vu_Chang_{dt_from.strftime('%Y-%m-%d')}_{dt_to.strftime('%Y-%m-%d')}.csv"
        saved_path, _ = _save_csv_with_fallback(
            DOWNLOADS_DIR / fname,
            ["STT", "Nhom", "Ma_KH", "Ten_Khach_Hang", "Hang_VIP", "Sale_Hien_Tai", "So_Don", "Danh_Sach_Ma_Don"],
            [
                [i, r["group"], r["customer_code"], r["masked_name"], r["vip"], r["sale"], r["order_count"], r["order_codes"]]
                for i, r in enumerate(all_rows, 1)
            ],
        )
        summary = (
            f"Nhiệm vụ chặng ({dt_from.strftime('%d/%m/%Y')} - {dt_to.strftime('%d/%m/%Y')}, >= {min_ord} đơn): "
            f"Tổng {len(all_rows)} KH đạt mốc ({len(exact_rows)} đúng {min_ord} đơn, {len(above_rows)} từ {min_ord + 1} đơn trở lên)."
        )
        return {
            "ok": True,
            "mode": "milestone",
            "from_date": dt_from.strftime("%d/%m/%Y"),
            "to_date": dt_to.strftime("%d/%m/%Y"),
            "min_orders": min_ord,
            "milestone_note": note,
            "total_qualified": len(all_rows),
            "exact_count": len(exact_rows),
            "above_count": len(above_rows),
            "group_exact": exact_rows,
            "group_above": above_rows,
            "csv_file": saved_path.name,
            "summary": summary,
        }

    # ---- MODE: MONTH COMPLETED (DON HOAN THANH TRONG THANG, DAT TU 01/10/2026) ----
    if aw_mode == "month_completed":
        m_str = str(params.get("month_check") or now_vn.strftime("%m/%Y")).strip()
        m_match = re.match(r"^(\d{1,2})/(\d{4})$", m_str)
        if not m_match:
            raise ValueError(f"Thang kiem tra phai co dang MM/YYYY (nhan duoc '{m_str}')")
        chk_m, chk_y = int(m_match.group(1)), int(m_match.group(2))
        if not 1 <= chk_m <= 12:
            raise ValueError(f"Thang khong hop le: {chk_m}")

        eligible = []
        for r in orders_raw:
            ocode = _nfc(r[1]).strip()
            raw_cust = ocode.split("-")[0].strip()
            cust = MERGE_CUST_MAP.get(raw_cust, raw_cust)
            # Rule 6: KEEP 3 CIF orders for Lucky Wheel / month_completed
            if ocode in EXCLUDED_ORDERS_ALWAYS or raw_cust in EXCLUDED_CUSTS or cust in EXCLUDED_CUSTS:
                continue
            od = _parse_dt(r[3])
            cd = _parse_dt(r[4])
            st = _nfc(r[5]).strip().lower()
            if od and od >= q4_start and "hoàn thành" in st and cd and cd.year == chk_y and cd.month == chk_m:
                fee = vip_rev.get(ocode, 0.0)
                if fee < 0:
                    continue
                eligible.append((ocode, cust, fee))

        _emit(on_progress, f"Dang doi chieu kien hang cho {len(eligible)} don hoan thanh...")
        pkgs = _load_packages_index([paths.get("pkg_q4_"), paths.get("pkg_m12_"), paths.get("pkg_m11_"), paths.get("pkg_m10_")], [e[0] for e in eligible])

        by_cust: Dict[str, Dict[str, Any]] = defaultdict(lambda: {"orders": [], "kg": 0.0, "m3": 0.0, "fee": 0.0})
        for ocode, cust, fee in eligible:
            by_cust[cust]["orders"].append(ocode)
            by_cust[cust]["kg"] += pkgs[ocode][0]
            by_cust[cust]["m3"] += pkgs[ocode][1]
            by_cust[cust]["fee"] += fee

        ranked = sorted(by_cust.items(), key=lambda x: (-len(x[1]["orders"]), -round(x[1]["fee"]), x[0]))
        rows = [
            {
                "rank": idx,
                "masked_name": masked_map.get(c, ""),
                "customer_code": DISPLAY_CUST_CODE.get(c, c),
                "vip": vip_map.get(c, "BASIC"),
                "orders": len(d["orders"]),
                "weight_kg": round(d["kg"], 2),
                "volume_m3": round(d["m3"], 4),
                "fee_vnd": round(d["fee"]),
                "order_codes": ", ".join(sorted(d["orders"])),
            }
            for idx, (c, d) in enumerate(ranked, 1)
        ]

        fname = f"Don_Hoan_Thanh_T{chk_m:02d}_{chk_y}.csv"
        saved_path, _ = _save_csv_with_fallback(
            DOWNLOADS_DIR / fname,
            ["Hang", "Ten_Khach_Hang", "Ma_KH", "Hang_VIP", "So_Don_Hoan_Thanh", "Tai_Trong_Kg", "The_Tich_M3", "Phi_DV_VIP_VND", "Danh_Sach_Ma_Don"],
            [
                [r["rank"], r["masked_name"], r["customer_code"], r["vip"], r["orders"], _fmt_csv_num(r["weight_kg"], 2), _fmt_csv_num(r["volume_m3"], 4), _fmt_csv_num(r["fee_vnd"], 0), r["order_codes"]]
                for r in rows
            ],
        )
        total_fee = sum(r["fee_vnd"] for r in rows)
        summary = f"Tháng {chk_m:02d}/{chk_y} (đặt từ 01/10/2026): {len(eligible)} đơn hoàn thành | {len(rows)} KH | Tổng phí DV VIP: {total_fee:,.0f} đ."
        return {
            "ok": True,
            "mode": "month_completed",
            "month_check": f"{chk_m:02d}/{chk_y}",
            "total_orders": len(eligible),
            "total_customers": len(rows),
            "total_fee_vnd": total_fee,
            "rows": rows[:80],
            "csv_file": saved_path.name,
            "summary": summary,
        }

    # ---- MODES: RANKING OR TOP_WEEK ----
    if aw_mode == "top_week":
        dt_from = _parse_dmy_strict(params.get("from_date", ""))
        dt_to = _parse_dmy_strict(params.get("to_date", "") or today_dmy).replace(hour=23, minute=59, second=59)
    else:
        dt_from = q4_start
        dt_to = _parse_dmy_strict(params.get("complete_to_date", "") or today_dmy).replace(hour=23, minute=59, second=59)

    excluded_set = EXCLUDED_ORDERS_ALWAYS | EXCLUDED_ORDERS_CIF
    eligible = []
    for r in orders_raw:
        ocode = _nfc(r[1]).strip()
        raw_cust = ocode.split("-")[0].strip()
        cust = MERGE_CUST_MAP.get(raw_cust, raw_cust)
        if ocode in excluded_set or raw_cust in EXCLUDED_CUSTS or cust in EXCLUDED_CUSTS:
            continue
        od = _parse_dt(r[3])
        cd = _parse_dt(r[4])
        st = _nfc(r[5]).strip().lower()
        if od and od >= q4_start and "hoàn thành" in st and cd and dt_from <= cd <= dt_to:
            fee = vip_rev.get(ocode, 0.0)
            if fee < 0:
                continue
            eligible.append((ocode, cust, fee))

    _emit(on_progress, f"Dang tong hop kien hang cho {len(eligible)} don hop le...")
    pkgs = _load_packages_index([paths.get("pkg_q4_"), paths.get("pkg_m12_"), paths.get("pkg_m11_"), paths.get("pkg_m10_")], [e[0] for e in eligible])

    custs: Dict[str, Dict[str, Any]] = defaultdict(lambda: {"orders": 0, "kg": 0.0, "m3": 0.0, "fee": 0.0, "codes": []})
    for ocode, cust, fee in eligible:
        custs[cust]["orders"] += 1
        custs[cust]["kg"] += pkgs[ocode][0]
        custs[cust]["m3"] += pkgs[ocode][1]
        custs[cust]["fee"] += fee
        custs[cust]["codes"].append(ocode)

    ranked = sorted(
        custs.items(),
        key=lambda x: (-round(x[1]["fee"]), -round(x[1]["kg"], 2), -round(x[1]["m3"], 4), -x[1]["orders"], x[0]),
    )

    gifts: Dict[str, str] = {}
    if aw_mode == "top_week":
        for i, lbl in enumerate(("Top 1 Tuần", "Top 2 Tuần", "Top 3 Tuần")):
            if i < len(ranked):
                gifts[ranked[i][0]] = lbl
        out_name = f"Bang_Xep_Hang_Eureka_Tuan_{dt_from.strftime('%Y-%m-%d')}_{dt_to.strftime('%Y-%m-%d')}.csv"
    else:
        # Strict 8-award allocation: 1 largest prize per customer
        top3_labels = ("Laptop Surface 35Tr", "iPad Air M3 20Tr", "Máy Lọc Dyson 10Tr")
        for i, lbl in enumerate(top3_labels):
            if i < len(ranked):
                gifts[ranked[i][0]] = lbl
        taken = {ranked[i][0] for i in range(min(3, len(ranked)))}

        rem = [(c, d) for c, d in ranked if c not in taken]
        if rem:
            w_m3 = max(rem, key=lambda x: (x[1]["m3"], x[1]["fee"]))[0]
            gifts[w_m3] = "Kỷ Lục Thể Tích (M³)"
            taken.add(w_m3)

        rem = [(c, d) for c, d in ranked if c not in taken]
        if rem:
            w_kg = max(rem, key=lambda x: (x[1]["kg"], x[1]["fee"]))[0]
            gifts[w_kg] = "Kỷ Lục Tải Trọng (Kg)"
            taken.add(w_kg)

        rem_new = [(c, d) for c, d in ranked if c not in taken and c in new_custs]
        if not rem_new:
            rem_new = [(c, d) for c, d in ranked if c not in taken and c.startswith("K")]
        if rem_new:
            w_new = max(rem_new, key=lambda x: (x[1]["fee"], x[1]["orders"]))[0]
            gifts[w_new] = "Khách Hàng Mới Tiêu Biểu"
            taken.add(w_new)

        rem = [(c, d) for c, d in ranked if c not in taken and d["orders"] > 1]
        if rem:
            w_ord = max(rem, key=lambda x: (x[1]["orders"], x[1]["fee"]))[0]
            gifts[w_ord] = "Kỷ Lục Số Đơn"
            taken.add(w_ord)

        # Returning award: check Q1-Q3 placed orders (01/01-30/09/2026)
        placed_jan_sep = set()
        for qk in ("pkg_q1_", "pkg_q2_", "pkg_q3_", "pkg_q4_"):
            qp = paths.get(qk)
            if not qp or not qp.exists():
                continue
            wb_q = openpyxl.load_workbook(qp, read_only=True, data_only=True)
            if "ĐƠN HÀNG" in wb_q.sheetnames:
                for idx, r in enumerate(wb_q["ĐƠN HÀNG"].iter_rows(values_only=True)):
                    if idx >= 4 and r and len(r) > 3 and r[1]:
                        od_q = _parse_dt(r[3])
                        if od_q and datetime(2026, 1, 1) <= od_q <= datetime(2026, 9, 30, 23, 59, 59):
                            placed_jan_sep.add(_nfc(r[1]).strip().split("-")[0].strip())
            wb_q.close()

        rem_ret = [
            (c, d)
            for c, d in ranked
            if c not in taken
            and c not in placed_jan_sep
            and c not in new_custs
            and not c.startswith("K")
            and (cust_reg_dt.get(c) is not None and cust_reg_dt[c] < datetime(2026, 1, 1))
        ]
        if rem_ret:
            w_ret = max(rem_ret, key=lambda x: (x[1]["fee"], x[1]["kg"], x[1]["m3"], x[1]["orders"]))[0]
            gifts[w_ret] = "Tái Hợp Tác Ấn Tượng"
            taken.add(w_ret)

        out_name = f"Bang_Xep_Hang_Eureka_{dt_to.strftime('%Y-%m-%d')}.csv"

    csv_headers = [
        "Hạng",
        "Tên Khách Hàng",
        "Mã Khách Hàng",
        "Hạng VIP",
        "Tổng Đơn",
        "Tải Trọng (Kg)",
        "Thể Tích (M³)",
        "Phí Dịch Vụ (VNĐ)",
        "Quà Tạm Tính",
    ]
    ui_rows: List[Dict[str, Any]] = []
    csv_rows: List[List[Any]] = []
    award_rows: List[Dict[str, Any]] = []
    for idx, (c, d) in enumerate(ranked, 1):
        gift = gifts.get(c, "")
        row_obj = {
            "rank": idx,
            "masked_name": masked_map.get(c, ""),
            "customer_code": DISPLAY_CUST_CODE.get(c, c),
            "vip": vip_map.get(c, "BASIC"),
            "orders": d["orders"],
            "weight_kg": round(d["kg"], 2),
            "volume_m3": round(d["m3"], 4),
            "fee_vnd": round(d["fee"]),
            "gift": gift,
            "order_codes": ", ".join(sorted(d["codes"])[:15]),
        }
        csv_rows.append(
            [
                idx,
                row_obj["masked_name"],
                row_obj["customer_code"],
                row_obj["vip"],
                row_obj["orders"],
                _fmt_csv_num(d["kg"], 2),
                _fmt_csv_num(d["m3"], 4),
                _fmt_csv_num(d["fee"], 0),
                gift,
            ]
        )
        if idx <= 80:
            ui_rows.append(row_obj)
        if gift:
            award_rows.append(row_obj)

    saved_path, _ = _save_csv_with_fallback(DOWNLOADS_DIR / out_name, csv_headers, csv_rows)
    total_fee = sum(round(d["fee"]) for _, d in ranked)
    total_kg = round(sum(d["kg"] for _, d in ranked), 2)
    total_m3 = round(sum(d["m3"] for _, d in ranked), 2)

    lbl_mode = "Top Tuần" if aw_mode == "top_week" else "Bảng Xếp Hạng tổng"
    summary = (
        f"Customer Awards ({lbl_mode} {dt_from.strftime('%d/%m/%Y')} - {dt_to.strftime('%d/%m/%Y')}): "
        f"{len(eligible)} đơn hợp lệ | {len(ranked)} KH | Tổng phí DV VIP: {total_fee:,.0f} đ | File: {saved_path.name}."
    )
    return {
        "ok": True,
        "mode": aw_mode,
        "from_date": dt_from.strftime("%d/%m/%Y"),
        "to_date": dt_to.strftime("%d/%m/%Y"),
        "total_orders": len(eligible),
        "total_customers": len(ranked),
        "total_fee_vnd": total_fee,
        "total_weight_kg": total_kg,
        "total_volume_m3": total_m3,
        "awards": award_rows,
        "rows": ui_rows,
        "csv_file": saved_path.name,
        "summary": summary,
    }


# ==============================================================================
# 3. VIP+1 BATCH UPGRADE (DRY-RUN & EXECUTE IN DIRECT PYTHON, STRICT SECTION 5)
# ==============================================================================
def _extract_customer_codes_from_csv(csv_path: Path) -> List[str]:
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        rows = list(reader)
    if not rows:
        return []
    hdr = [h.strip().lower() for h in rows[0]]
    code_col = None
    for idx, h in enumerate(hdr):
        if any(k in h for k in ("mã kh", "ma_kh", "mã khách", "ma kh", "customer_code", "code")):
            code_col = idx
            break

    codes: List[str] = []
    seen = set()
    for r in rows[1:]:
        if not r:
            continue
        raw = str(r[code_col]).strip() if (code_col is not None and code_col < len(r)) else " ".join(r)
        for m in re.finditer(r"\b([A-Za-z]\d{1,4})\b", raw):
            c = m.group(1).upper()
            if c not in seen:
                seen.add(c)
                codes.append(c)
    return codes


def _parse_target_month(target_month: str) -> Tuple[int, int, date, date]:
    m = re.match(r"^(\d{1,2})/(\d{4})$", (target_month or "").strip())
    if not m:
        raise ValueError(f"Thang hieu luc phai co dang MM/YYYY (nhan duoc '{target_month}')")
    mm, yy = int(m.group(1)), int(m.group(2))
    if not 1 <= mm <= 12:
        raise ValueError(f"Thang khong hop le: {mm}")
    last_day = calendar.monthrange(yy, mm)[1]
    return mm, yy, date(yy, mm, 1), date(yy, mm, last_day)


def _find_exact_customer(client: Any, code: str) -> Optional[Dict[str, Any]]:
    res = client.search_customers(keyword=code, page=1, page_size=20, check_exact_code=True)
    for grp in res.get("listResult") or []:
        for item in grp.get("ListCustomer") or []:
            if str(item.get("Code") or "").strip().upper() == code:
                return item
    return None


def _get_existing_vip_packages(client: Any, code: str, cid: int) -> List[Dict[str, Any]]:
    res = client._post_json(
        "/VipMonitor/SearchCustomerVip",
        {
            "page": 1,
            "pageSize": 50,
            "keyword": code,
            "fromDate": "",
            "toDate": "",
            "customerId": str(cid),
            "isEnd": False,
            "month": "",
            "levelId": "",
            "status": -1,
        },
    )
    return [p for p in (res.get("listResult") or []) if int(p.get("CustomerId") or 0) == cid]


def run_vip_upgrade_dry_run(
    csv_path: Path,
    target_month: str,
    on_progress: Optional[Callable[[str], None]] = None,
) -> Dict[str, Any]:
    """Check real VIP, existing packages, and classify customers into 4 Dry-Run groups."""
    mm, yy, p_start, p_end = _parse_target_month(target_month)
    cms_one_month_end = p_start + timedelta(days=29)
    today_d = datetime.now(VN_TZ).date()

    codes = _extract_customer_codes_from_csv(csv_path)
    if not codes:
        raise ValueError(f"Khong tim thay Ma KH nao trong file {csv_path.name}")

    erk = cms_svc.get_erk_module()
    _emit(on_progress, f"Dang quet VIP thuc te & goi hien co cho {len(codes)} KH...")

    def _inspect_cust(code: str) -> Dict[str, Any]:
        c = erk.CMSClient(timeout=25)
        cust = _find_exact_customer(c, code)
        if not cust:
            return {"customer_code": code, "action": "error", "reason": "Khong tim thay tren CMS"}
        cid = int(cust["Id"])
        rv = c._post_json("/customer/GetRevenuaVip", {"customerId": cid, "year": yy})
        lv_old = str(rv.get("levelOld") or "BASIC").strip().upper()
        lv_now = str(rv.get("levelNow") or "BASIC").strip().upper()
        real_id = max(LEVEL_ID_BY_NAME.get(lv_old, 0), LEVEL_ID_BY_NAME.get(lv_now, 0))
        real_name = LEVEL_NAME_BY_ID.get(real_id, "BASIC")

        if real_id >= 3:
            return {
                "customer_code": code,
                "customer_id": cid,
                "real_vip": real_name,
                "target_vip": "ELITE+",
                "target_level_id": 4,
                "action": "manual_elite_plus",
                "start_date": "",
                "status": None,
                "reason": "ELITE -> ELITE+ can nhap tay (CMS khong ho tro)",
            }

        target_id = real_id + 1
        target_name = LEVEL_NAME_BY_ID[target_id]
        existing = _get_existing_vip_packages(c, code, cid)

        max_end: Optional[date] = None
        for pkg in existing:
            st_pkg = int(pkg.get("Status") if pkg.get("Status") is not None else -1)
            lv_pkg = int(pkg.get("LevelId") if pkg.get("LevelId") is not None else -1)
            if st_pkg not in (0, 1, 2) or lv_pkg < target_id:
                continue
            sdt = _parse_dt(pkg.get("StartDate"))
            edt = _parse_dt(pkg.get("EndDate"))
            if edt is None and sdt is not None and pkg.get("Month"):
                edt = sdt + timedelta(days=30 * int(pkg["Month"]) - 1)
            if edt is not None:
                ed_date = edt.date()
                if max_end is None or ed_date > max_end:
                    max_end = ed_date

        if max_end is not None and max_end >= cms_one_month_end:
            return {
                "customer_code": code,
                "customer_id": cid,
                "real_vip": real_name,
                "target_vip": target_name,
                "target_level_id": target_id,
                "action": "skip_covered",
                "start_date": "",
                "status": None,
                "reason": f"Da co goi >= {target_name} phu den {max_end.strftime('%d/%m/%Y')}",
            }

        if max_end is not None and max_end >= p_start:
            new_start = max_end + timedelta(days=1)
            act = "create_topup"
            reason = f"Goi cu het {max_end.strftime('%d/%m/%Y')}, tao bu tu {new_start.strftime('%d/%m/%Y')}"
        else:
            new_start = p_start
            act = "create_new"
            reason = f"Tao moi 1 thang tu {new_start.strftime('%d/%m/%Y')}"

        cms_status = 1 if new_start > today_d else 2
        return {
            "customer_code": code,
            "customer_id": cid,
            "real_vip": real_name,
            "target_vip": target_name,
            "target_level_id": target_id,
            "action": act,
            "start_date": new_start.strftime("%d/%m/%Y"),
            "status": cms_status,
            "reason": reason,
        }

    plan_rows: List[Dict[str, Any]] = []
    with ThreadPoolExecutor(max_workers=6) as pool:
        futs = [pool.submit(_inspect_cust, cd) for cd in codes]
        done = 0
        for fut in as_completed(futs):
            plan_rows.append(fut.result())
            done += 1
            if done % 15 == 0 or done == len(codes):
                _emit(on_progress, f"Da kiem tra {done}/{len(codes)} KH tren CMS...")

    plan_rows.sort(key=lambda x: (x["action"], x["customer_code"]))
    counts = defaultdict(int)
    for row in plan_rows:
        counts[row["action"]] += 1

    csv_target = DOWNLOADS_DIR / f"DryRun_Nang_VIP_{mm:02d}_{yy}.csv"
    saved_path, _ = _save_csv_with_fallback(
        csv_target,
        ["Ma_KH", "CustomerId", "VIP_Thuc_Te", "Muc_Tieu", "Phan_Loai", "Ngay_Bat_Dau", "Status_CMS", "Ghi_Chu"],
        [
            [r["customer_code"], r.get("customer_id", ""), r.get("real_vip", ""), r.get("target_vip", ""), r["action"], r["start_date"], r.get("status", ""), r["reason"]]
            for r in plan_rows
        ],
    )

    day31_note = ""
    if p_end.day == 31:
        day31_note = f" Lưu ý: tháng {mm:02d}/{yy} có 31 ngày, CMS mặc định +29 ngày nên tạo từ 01/{mm:02d} sẽ kết thúc ngày 30/{mm:02d}."

    summary = (
        f"Dry-Run VIP+1 ({mm:02d}/{yy}): {len(codes)} KH | "
        f"Tạo mới: {counts['create_new']} | Tạo bù: {counts['create_topup']} | "
        f"Bỏ qua đủ hạn: {counts['skip_covered']} | ELITE+ nhập tay: {counts['manual_elite_plus']}.{day31_note}"
    )
    return {
        "ok": True,
        "target_month": f"{mm:02d}/{yy}",
        "counts": dict(counts),
        "plan_rows": plan_rows,
        "csv_file": saved_path.name,
        "day31_note": day31_note.strip(),
        "summary": summary,
    }


def run_vip_upgrade_execute(
    plan_rows: List[Dict[str, Any]],
    target_month: str,
    on_progress: Optional[Callable[[str], None]] = None,
) -> Dict[str, Any]:
    """Execute AddMonitorVip for approved create_new & create_topup rows with duplicate check."""
    mm, yy, _, _ = _parse_target_month(target_month)
    erk = cms_svc.get_erk_module()
    targets = [r for r in plan_rows if r.get("action") in ("create_new", "create_topup")]
    _emit(on_progress, f"Dang thuc thi nang VIP+1 cho {len(targets)} KH tren CMS...")

    c = erk.CMSClient(timeout=30)
    results: List[Dict[str, Any]] = []
    ok_cnt, skip_cnt, err_cnt = 0, 0, 0

    for idx, row in enumerate(targets, 1):
        code = row["customer_code"]
        cid = int(row["customer_id"])
        lv_id = int(row["target_level_id"])
        s_date_str = row["start_date"]
        cms_status = int(row["status"])
        s_date = datetime.strptime(s_date_str, "%d/%m/%Y").date()

        # Re-check duplicate safety right before write
        existing = _get_existing_vip_packages(c, code, cid)
        already_dup = False
        for pkg in existing:
            if int(pkg.get("Status") or -1) in (0, 1, 2) and int(pkg.get("LevelId") or -1) >= lv_id:
                sdt = _parse_dt(pkg.get("StartDate"))
                edt = _parse_dt(pkg.get("EndDate"))
                if edt is None and sdt and pkg.get("Month"):
                    edt = sdt + timedelta(days=30 * int(pkg["Month"]) - 1)
                if sdt and edt and sdt.date() <= s_date <= edt.date():
                    already_dup = True
                    break

        if already_dup:
            skip_cnt += 1
            results.append({**row, "exec_status": "SKIPPED_DUP", "cms_msg": "Da co goi trung khoang ngay"})
            continue

        resp = c._post_json(
            "/VipMonitor/AddMonitorVip",
            {"customerId": cid, "date": s_date_str, "levelId": lv_id, "month": 1, "status": cms_status},
        )
        rc = int(resp.get("code") or 0)
        msg = str(resp.get("text") or "")
        if rc > 0:
            ok_cnt += 1
            results.append({**row, "exec_status": "CREATED", "cms_msg": msg})
        else:
            err_cnt += 1
            results.append({**row, "exec_status": "FAILED", "cms_msg": msg or str(resp)})

        if idx % 10 == 0 or idx == len(targets):
            _emit(on_progress, f"Da xu ly {idx}/{len(targets)} KH (Thanh cong: {ok_cnt}, Bo qua: {skip_cnt}, Loi: {err_cnt})...")

    csv_target = DOWNLOADS_DIR / f"KetQua_Nang_VIP_{mm:02d}_{yy}.csv"
    saved_path, _ = _save_csv_with_fallback(
        csv_target,
        ["Ma_KH", "CustomerId", "Muc_Tieu", "Ngay_Bat_Dau", "Status_CMS", "Ket_Qua", "Phan_Hoi_CMS"],
        [
            [r["customer_code"], r["customer_id"], r["target_vip"], r["start_date"], r["status"], r["exec_status"], r["cms_msg"]]
            for r in results
        ],
    )
    summary = f"Hoàn tất nâng VIP+1 ({mm:02d}/{yy}): Tạo mới thành công {ok_cnt}/{len(targets)} KH | Bỏ qua trùng: {skip_cnt} | Lỗi: {err_cnt}."
    return {
        "ok": err_cnt == 0,
        "target_month": f"{mm:02d}/{yy}",
        "created_count": ok_cnt,
        "skipped_count": skip_cnt,
        "error_count": err_cnt,
        "rows": results[:80],
        "csv_file": saved_path.name,
        "summary": summary,
    }
