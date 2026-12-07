"""Direct Python engines for Phase 2 (Kinh doanh): Quick Quote, Outlook Leads, XNK Policy, Pre-Doc Check."""

from __future__ import annotations

import csv
import html
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import time
import unicodedata
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

import pandas as pd

VN_TZ = timezone(timedelta(hours=7))
BASE_DIR = Path(__file__).resolve().parent.parent
AGENT_KD_DIR = Path(r"D:\AI AGENT THUY\AI agent Kinh doanh")
SCRIPTS_DIR = AGENT_KD_DIR / "scripts"
KNOWLEDGE_RULES_DIR = AGENT_KD_DIR / "knowledge" / "customs_rules"
REPORTS_DIR = AGENT_KD_DIR / "reports"
EXPORTS_DIR = Path.home() / "Downloads" / "cms_erk_exports"
NLM_EXE = Path(r"C:\Users\thuyn\.local\bin\nlm.exe")

# Ensure cms-command-center is importable
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from services import cms_service as cms_svc

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

_EMOJI_RE = re.compile(
    "[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0000FE00-\U0000FE0F\u200d]+",
    flags=re.UNICODE,
)


def _strip_emoji(text: str) -> str:
    return _EMOJI_RE.sub("", str(text or "")).strip()


def _safe_float(val: Any, default: float = 0.0) -> float:
    if val is None or val == "":
        return default
    if isinstance(val, (int, float)):
        return float(val)
    s = str(val).strip().replace(",", "").replace(" ", "")
    try:
        return float(s)
    except Exception:
        return default


def _safe_int(val: Any, default: int = 0) -> int:
    try:
        return int(round(_safe_float(val, float(default))))
    except Exception:
        return default


def _clean_hs(val: Any) -> str:
    if val is None:
        return ""
    s = str(val).strip()
    if s.lower() in ("nan", "none", ""):
        return ""
    if s.endswith(".0"):
        s = s[:-2]
    return re.sub(r"[^0-9]", "", s)


def _format_hs(hs: str) -> str:
    c = _clean_hs(hs)
    if len(c) == 8:
        return f"{c[:4]}.{c[4:6]}.{c[6:]}"
    if len(c) == 6:
        return f"{c[:4]}.{c[4:]}"
    return c or hs


def _fmt_vnd(v: float) -> str:
    return f"{int(round(v)):,}"


def _load_script_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Không thể nạp script: {path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _parse_cms_dt(val: Any) -> Optional[datetime]:
    if not val:
        return None
    s = str(val).strip()
    m = re.search(r"/Date\((-?\d+)\)/", s)
    if m:
        ms = int(m.group(1))
        if ms > 0:
            return datetime.fromtimestamp(ms / 1000.0, tz=timezone.utc).astimezone(VN_TZ)
    return None


# ===========================================================================
# 1. QUICK QUOTATION (LCL & FCL — PKD 1 SO STANDARD LOGIC)
# ===========================================================================

DEFAULT_TARIFFS: Dict[str, Any] = {
    "phiUTBase": 400_000,
    "riskThreshold": 100_000_000,
    "riskRate": 0.01,
    "costQTQC": 1_000_000,
    "costQTBT": 700_000,
    "vipRates": {
        "QC-HN-M3": [1_850_000, 1_665_000, 1_480_000, 1_295_000],
        "QC-HN-KG": [9_000, 8_100, 7_200, 6_300],
        "QC-HCM-M3": [2_600_000, 2_340_000, 2_080_000, 1_820_000],
        "QC-HCM-KG": [12_500, 11_250, 10_000, 8_750],
        "BT-HN-M3": [1_450_000, 1_305_000, 1_160_000, 1_015_000],
        "BT-HN-KG": [9_000, 8_100, 7_200, 6_300],
        "BT-HCM-M3": [2_150_000, 1_935_000, 1_720_000, 1_505_000],
        "BT-HCM-KG": [12_500, 11_250, 10_000, 8_750],
    },
    "flexibleM3": {
        "QC-HN": [1_850_000, 1_700_000, 1_600_000, 1_500_000, 1_400_000, 1_300_000, 1_200_000],
        "QC-HCM": [2_600_000, 2_200_000, 2_100_000, 2_000_000, 1_900_000, 1_800_000, 1_700_000],
        "BT-HN": [1_450_000, 1_400_000, 1_300_000, 1_200_000, 1_100_000, 1_000_000, 900_000],
        "BT-HCM": [2_150_000, 1_900_000, 1_800_000, 1_700_000, 1_600_000, 1_500_000, 1_400_000],
    },
    "flexibleKG": {
        "QC-HN": [9_000, 8_000, 7_000, 6_000, 5_000, 4_000],
        "QC-HCM": [12_500, 11_500, 10_500, 9_500, 8_500, 7_500],
        "BT-HN": [9_000, 8_000, 7_000, 6_000, 5_000, 4_000],
        "BT-HCM": [12_500, 11_500, 10_500, 9_500, 8_500, 7_500],
    },
}

VIP_INDEX = {"BASIC": 0, "VIP BASIC": 0, "PRO": 1, "VIP PRO": 1, "PREMIUM": 2, "VIP PREMIUM": 2, "ELITE": 3, "VIP ELITE": 3}


def _lookup_flex_m3(route: str, cbm: float) -> int:
    rates = DEFAULT_TARIFFS["flexibleM3"].get(route, [])
    if not rates:
        return 0
    if cbm < 1:
        return rates[0]
    if cbm < 2:
        return rates[1]
    if cbm < 5:
        return rates[2]
    if cbm < 10:
        return rates[3]
    if cbm < 20:
        return rates[4]
    if cbm < 30:
        return rates[5]
    return rates[6] if len(rates) > 6 else rates[-1]


def _lookup_flex_kg(route: str, kg: float) -> int:
    rates = DEFAULT_TARIFFS["flexibleKG"].get(route, [])
    if not rates:
        return 0
    if kg < 300:
        return rates[0]
    if kg < 500:
        return rates[1]
    if kg < 1500:
        return rates[2]
    if kg < 5000:
        return rates[3]
    if kg < 10000:
        return rates[4]
    return rates[5] if len(rates) > 5 else rates[-1]


def _normalize_quote_items(raw_items: Any, rate_usd: float, rate_rmb: float) -> List[Dict[str, Any]]:
    if not isinstance(raw_items, list) or not raw_items:
        raise ValueError("Vui lòng nhập ít nhất 1 mặt hàng có giá trị > 0.")
    out: List[Dict[str, Any]] = []
    for idx, it in enumerate(raw_items, start=1):
        if not isinstance(it, dict):
            continue
        name = str(it.get("name") or f"Mặt hàng {idx}").strip() or f"Mặt hàng {idx}"
        qty = max(0.0, _safe_float(it.get("qty"), 1.0))
        raw_val = max(0.0, _safe_float(it.get("value"), 0.0))
        currency = str(it.get("currency") or "VND").strip().upper()
        if currency == "USD":
            val_vnd = raw_val * rate_usd
        elif currency in ("RMB", "CNY"):
            currency = "RMB"
            val_vnd = raw_val * rate_rmb
        else:
            currency = "VND"
            val_vnd = raw_val
        tax_nk = max(0.0, _safe_float(it.get("tax_nk_pct"), 0.0)) / 100.0
        tax_other = max(0.0, _safe_float(it.get("tax_other_pct"), 0.0)) / 100.0
        vat = max(0.0, _safe_float(it.get("vat_pct"), 8.0)) / 100.0
        out.append(
            {
                "index": idx,
                "name": name,
                "qty": qty,
                "raw_value": raw_val,
                "currency": currency,
                "value": val_vnd,
                "tax_nk": tax_nk,
                "tax_other": tax_other,
                "vat": vat,
            }
        )
    if not out or sum(x["value"] for x in out) <= 0:
        raise ValueError("Tổng giá trị hàng hóa phải lớn hơn 0.")
    return out


def run_quick_quote(params: Dict[str, Any]) -> Dict[str, Any]:
    """Calculate LCL or FCL quotation matching PKD 'Uoc Tinh 1 So' rules and export CSV."""
    quote_type = str(params.get("quote_type") or "LCL").strip().upper()
    if quote_type not in ("LCL", "FCL"):
        quote_type = "LCL"

    rate_usd = max(1.0, _safe_float(params.get("rate_usd"), 26_500.0))
    rate_rmb = max(1.0, _safe_float(params.get("rate_rmb"), 3_975.0))
    items = _normalize_quote_items(params.get("items"), rate_usd, rate_rmb)
    total_value = sum(x["value"] for x in items)
    item_count = len(items)

    EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
    ts_str = datetime.now(VN_TZ).strftime("%Y%m%d_%H%M%S")

    if quote_type == "LCL":
        kho_tq = "Quảng Châu" if "quảng" in str(params.get("kho_tq") or "").lower() else "Bằng Tường"
        kho_vn = "Hà Nội" if "hà nội" in str(params.get("kho_vn") or "").lower() else "Hồ Chí Minh"
        vip_raw = str(params.get("vip_level") or "BASIC").strip().upper()
        if vip_raw not in VIP_INDEX:
            vip_raw = "BASIC"
        vip_idx = VIP_INDEX[vip_raw]
        vip_label = ["VIP BASIC", "VIP PRO", "VIP PREMIUM", "VIP ELITE"][vip_idx]

        cbm = max(0.0, _safe_float(params.get("cbm"), 0.0))
        kg = max(0.0, _safe_float(params.get("kg"), 0.0))
        if cbm <= 0 and kg <= 0:
            raise ValueError("Vui lòng nhập Số khối (m3) hoặc Cân nặng (kg) lớn hơn 0.")

        route_code = ("QC" if kho_tq == "Quảng Châu" else "BT") + "-" + ("HN" if kho_vn == "Hà Nội" else "HCM")
        vip_rate_m3 = DEFAULT_TARIFFS["vipRates"][f"{route_code}-M3"][vip_idx]
        vip_rate_kg = DEFAULT_TARIFFS["vipRates"][f"{route_code}-KG"][vip_idx]
        cost_vip_m3 = cbm * vip_rate_m3
        cost_vip_kg = kg * vip_rate_kg
        cost_vip = max(cost_vip_m3, cost_vip_kg) if (cbm > 0 and kg > 0) else (cost_vip_m3 if cbm > 0 else cost_vip_kg)

        lh_rate_m3 = _lookup_flex_m3(route_code, cbm)
        lh_rate_kg = _lookup_flex_kg(route_code, kg)
        cost_lh_m3 = cbm * lh_rate_m3
        cost_lh_kg = kg * lh_rate_kg
        cost_lh = max(cost_lh_m3, cost_lh_kg) if (cbm > 0 and kg > 0) else (cost_lh_m3 if cbm > 0 else cost_lh_kg)

        cuoc_vc_auto = min(cost_vip, cost_lh)
        cuoc_vc_override = params.get("cuoc_vc_override")
        total_cuoc_vc = max(0.0, _safe_float(cuoc_vc_override, cuoc_vc_auto)) if cuoc_vc_override not in (None, "") else cuoc_vc_auto

        if cost_vip <= cost_lh:
            win_scheme = f"Cước VIP ({vip_label})"
            win_unit = "m3" if cost_vip_m3 >= cost_vip_kg else "kg"
            win_rate = vip_rate_m3 if win_unit == "m3" else vip_rate_kg
        else:
            win_scheme = "Cước Linh hoạt theo mốc"
            win_unit = "m3" if cost_lh_m3 >= cost_lh_kg else "kg"
            win_rate = lh_rate_m3 if win_unit == "m3" else lh_rate_kg

        phi_ut_auto = float(item_count * DEFAULT_TARIFFS["phiUTBase"])
        phi_ut_override = params.get("phi_ut_override")
        total_phi_ut = max(0.0, _safe_float(phi_ut_override, phi_ut_auto)) if phi_ut_override not in (None, "") else phi_ut_auto

        total_phi_vc_tq = max(0.0, _safe_float(params.get("phi_vc_tq"), 0.0))
        total_phi_khac_tq = max(0.0, _safe_float(params.get("phi_khac_tq"), 0.0))
        total_phi_khac_vn = max(0.0, _safe_float(params.get("phi_khac_vn"), 0.0))
        total_chiet_khau = max(0.0, _safe_float(params.get("chiet_khau"), 0.0))
        supplier_payment = max(0.0, _safe_float(params.get("supplier_payment"), 0.0))

        k_applied = max(cbm, kg / 250.0)
        s_risk = total_value + total_phi_ut + total_phi_vc_tq + total_phi_khac_tq - total_chiet_khau
        threshold = float(DEFAULT_TARIFFS["riskThreshold"])
        rate_rr = float(DEFAULT_TARIFFS["riskRate"])
        phi_rr_auto = round((s_risk - k_applied * threshold) * rate_rr) if (k_applied > 0 and (s_risk / k_applied) > threshold) else 0
        phi_rr_override = params.get("phi_rr_override")
        total_phi_rr = max(0.0, _safe_float(phi_rr_override, float(phi_rr_auto))) if phi_rr_override not in (None, "") else float(phi_rr_auto)

        rows: List[Dict[str, Any]] = []
        for it in items:
            ratio = it["value"] / total_value
            c1 = it["value"]
            c2 = max(0.0, total_cuoc_vc - total_chiet_khau) * ratio
            c3 = total_phi_ut / item_count
            c4 = total_phi_rr * ratio
            c5 = total_phi_khac_tq * ratio
            c6 = total_phi_vc_tq * ratio
            c7 = c2 - c6
            c8 = total_phi_khac_vn * ratio
            c9 = c1 + c3 + c5 + c6
            c13 = c9 * it["tax_nk"] + (c9 + c9 * it["tax_nk"]) * it["tax_other"]
            c14 = (c13 + c9) * it["vat"] + (c7 + c8 + c4) * it["vat"]
            c15 = c2 + c3 + c4 + c5 + c8 + c13
            c16 = (c14 / it["vat"] + c14) if it["vat"] > 0 else 0.0
            c17 = c16 - c1
            unit_dap = (c9 / it["qty"] / rate_usd) if (it["qty"] > 0 and rate_usd > 0) else 0.0
            unit_inv = ((c16 - c14) / it["qty"]) if it["qty"] > 0 else 0.0
            rows.append(
                {
                    "index": it["index"],
                    "name": it["name"],
                    "qty": it["qty"],
                    "currency": it["currency"],
                    "tax_nk_pct": round(it["tax_nk"] * 100, 2),
                    "tax_other_pct": round(it["tax_other"] * 100, 2),
                    "vat_pct": round(it["vat"] * 100, 2),
                    "c1_value_vnd": round(c1),
                    "c2_freight_vnd": round(c2),
                    "c3_trust_vnd": round(c3),
                    "c4_risk_vnd": round(c4),
                    "c5_other_tq_vnd": round(c5),
                    "c6_vc_tq_vnd": round(c6),
                    "c7_vc_vn_vnd": round(c7),
                    "c8_other_vn_vnd": round(c8),
                    "c9_cif_dap_vnd": round(c9),
                    "c13_direct_tax_vnd": round(c13),
                    "c14_vat_vnd": round(c14),
                    "c15_cost_no_vat_vnd": round(c15),
                    "c16_invoice_vnd": round(c16),
                    "c17_transfer_more_vnd": round(c17),
                    "unit_dap_usd": round(unit_dap, 2),
                    "unit_invoice_vnd": round(unit_inv),
                }
            )

        rate_qt = DEFAULT_TARIFFS["costQTQC"] if kho_tq == "Quảng Châu" else DEFAULT_TARIFFS["costQTBT"]
        cost_price = (cbm * rate_qt) + (item_count * DEFAULT_TARIFFS["phiUTBase"]) + total_phi_khac_tq + total_phi_khac_vn
        selling_price = max(0.0, total_cuoc_vc - total_chiet_khau) + total_phi_ut + total_phi_rr + total_phi_khac_tq + total_phi_khac_vn
        expected_profit = selling_price - cost_price
        profit_margin = (expected_profit / selling_price * 100.0) if selling_price > 0 else 0.0

        sum_c13 = sum(r["c13_direct_tax_vnd"] for r in rows)
        sum_c14 = sum(r["c14_vat_vnd"] for r in rows)
        sum_c15 = sum(r["c15_cost_no_vat_vnd"] for r in rows)
        sum_c16 = sum(r["c16_invoice_vnd"] for r in rows)
        sum_c17 = sum(r["c17_transfer_more_vnd"] for r in rows)
        total_taxes = sum_c13 + sum_c14

        payment_2 = round((total_value + total_taxes) * 1.02 - supplier_payment)
        balance_3 = round(selling_price + total_taxes - payment_2)

        csv_name = f"Bao_Gia_Nhanh_LCL_{ts_str}.csv"
        csv_path = EXPORTS_DIR / csv_name
        with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow([
                "STT", "Ten_Mat_Hang", "SL", "Gia_Tri_Hang_VND", "Cuoc_VC_TQ_VN",
                "Phi_Uy_Thac", "Phi_Rui_Ro", "Phi_Khac_TQ", "Phi_Khac_VN",
                "Gia_CIF_DAP_VND", "Thue_NK_Khac_VND", "Thue_VAT_VND",
                "Tong_CP_Chua_VAT", "Gia_Tri_Xuat_HD_VND", "Chuyen_Them_VND",
                "Don_Gia_DAP_USD", "Don_Gia_Xuat_HD_VND",
            ])
            for r in rows:
                w.writerow([
                    r["index"], r["name"], r["qty"], r["c1_value_vnd"], r["c2_freight_vnd"],
                    r["c3_trust_vnd"], r["c4_risk_vnd"], r["c5_other_tq_vnd"], r["c8_other_vn_vnd"],
                    r["c9_cif_dap_vnd"], r["c13_direct_tax_vnd"], r["c14_vat_vnd"],
                    r["c15_cost_no_vat_vnd"], r["c16_invoice_vnd"], r["c17_transfer_more_vnd"],
                    r["unit_dap_usd"], r["unit_invoice_vnd"],
                ])

        copy_lines = [
            f"BAO GIA DICH VU GOM CONT CHINH NGACH (LCL) - EUREKA LOGISTICS",
            f"Tuyen kho: {kho_tq} -> {kho_vn} | Hang khach: {vip_label}",
            f"Thong so hang: {item_count} muc hang | {kg:,.2f} kg | {cbm:,.3f} m3 (Khoi ap dung K={k_applied:,.3f} m3)",
            f"Tri gia hang hoa: {_fmt_vnd(total_value)} VND",
            f"1. Cuoc VC TQ-VN: {_fmt_vnd(total_cuoc_vc)} VND ({win_scheme}, theo {win_unit}: {_fmt_vnd(win_rate)} VND/{win_unit})",
            f"   (So sanh: VIP {_fmt_vnd(cost_vip)} VND vs Linh hoat {_fmt_vnd(cost_lh)} VND)",
            f"2. Phi uy thac: {_fmt_vnd(total_phi_ut)} VND ({item_count} muc x 400,000 VND)",
            f"3. Phi phong ngua rui ro hang gia tri cao: {_fmt_vnd(total_phi_rr)} VND",
            f"4. Tam tinh Thue NK/Khac + VAT: {_fmt_vnd(total_taxes)} VND (NK/Khac: {_fmt_vnd(sum_c13)} | VAT: {_fmt_vnd(sum_c14)})",
            f"=> Tong chi phi dich vu + thue (gia ban + thue): {_fmt_vnd(selling_price + total_taxes)} VND",
            f"=> Gia tri xuat hoa don (da VAT): {_fmt_vnd(sum_c16)} VND",
        ]
        summary = (
            f"Báo giá LCL ({kho_tq} -> {kho_vn} · {vip_label}): {item_count} mục, {kg:,.1f} kg, {cbm:,.2f} m³ | "
            f"Cước VC {_fmt_vnd(total_cuoc_vc)} đ + UT {_fmt_vnd(total_phi_ut)} đ + RR {_fmt_vnd(total_phi_rr)} đ | "
            f"Thuế {_fmt_vnd(total_taxes)} đ | Xuất HĐ {_fmt_vnd(sum_c16)} đ"
        )
        return {
            "quote_type": "LCL",
            "route": f"{kho_tq} -> {kho_vn}",
            "vip_level": vip_label,
            "cbm": cbm,
            "kg": kg,
            "k_applied": round(k_applied, 3),
            "item_count": item_count,
            "total_value_vnd": round(total_value),
            "cuoc_vc_vnd": round(total_cuoc_vc),
            "cost_vip_vnd": round(cost_vip),
            "cost_lh_vnd": round(cost_lh),
            "win_scheme": win_scheme,
            "win_unit": win_unit,
            "win_rate": win_rate,
            "phi_ut_vnd": round(total_phi_ut),
            "phi_rr_vnd": round(total_phi_rr),
            "phi_vc_tq_vnd": round(total_phi_vc_tq),
            "phi_khac_tq_vnd": round(total_phi_khac_tq),
            "phi_khac_vn_vnd": round(total_phi_khac_vn),
            "chiet_khau_vnd": round(total_chiet_khau),
            "total_direct_tax_vnd": sum_c13,
            "total_vat_vnd": sum_c14,
            "total_taxes_vnd": total_taxes,
            "total_cost_no_vat_vnd": sum_c15,
            "total_invoice_vnd": sum_c16,
            "total_transfer_more_vnd": sum_c17,
            "selling_price_vnd": round(selling_price),
            "cost_price_vnd": round(cost_price),
            "expected_profit_vnd": round(expected_profit),
            "profit_margin_pct": round(profit_margin, 2),
            "payment_1_supplier_vnd": round(supplier_payment),
            "payment_2_invoice_vnd": payment_2,
            "balance_payment_3_vnd": balance_3,
            "rows": rows,
            "copy_text": "\n".join(copy_lines),
            "csv_file": csv_name,
            "summary": summary,
        }

    # --- FCL MODE ---
    phi_nd_tq = max(0.0, _safe_float(params.get("fcl_phi_nd_tq"), 0.0))
    phi_nd_vn = max(0.0, _safe_float(params.get("fcl_phi_nd_vn"), 0.0))
    phi_ut = max(0.0, _safe_float(params.get("fcl_phi_ut"), 0.0))
    phi_qt = max(0.0, _safe_float(params.get("fcl_phi_qt"), 0.0))
    phi_vc_vn = max(0.0, _safe_float(params.get("fcl_phi_vc_vn"), 0.0))

    rows = []
    for it in items:
        ratio = it["value"] / total_value
        c1 = it["value"]
        c2 = phi_nd_tq * ratio
        c3 = phi_nd_vn * ratio
        c4 = phi_ut * ratio
        c5 = phi_qt * ratio
        c6 = phi_vc_vn * ratio
        c7 = c1 + c2 + c3 + c4
        c8 = c7 + c5
        c12 = c8 * it["tax_nk"] + (c8 + c8 * it["tax_nk"]) * it["tax_other"]
        c13 = (c12 + c8) * it["vat"] + c6 * it["vat"]
        c14 = c2 + c3 + c4 + c5 + c6 + c12
        c15 = (c13 / it["vat"] + c13) if it["vat"] > 0 else 0.0
        c16 = c15 - c1
        unit_exw = (c7 / it["qty"] / rate_usd) if (it["qty"] > 0 and rate_usd > 0) else 0.0
        unit_inv = ((c15 - c13) / it["qty"]) if it["qty"] > 0 else 0.0
        rows.append(
            {
                "index": it["index"],
                "name": it["name"],
                "qty": it["qty"],
                "currency": it["currency"],
                "c1_value_vnd": round(c1),
                "c2_nd_tq_vnd": round(c2),
                "c3_nd_vn_vnd": round(c3),
                "c4_ut_vnd": round(c4),
                "c5_qt_vnd": round(c5),
                "c6_vc_vn_vnd": round(c6),
                "c7_exw_vnd": round(c7),
                "c8_cif_vnd": round(c8),
                "c12_direct_tax_vnd": round(c12),
                "c13_vat_vnd": round(c13),
                "c14_cost_no_vat_vnd": round(c14),
                "c15_invoice_vnd": round(c15),
                "c16_transfer_more_vnd": round(c16),
                "unit_exw_usd": round(unit_exw, 2),
                "unit_invoice_vnd": round(unit_inv),
            }
        )

    selling_price = phi_nd_tq + phi_nd_vn + phi_ut + phi_qt + phi_vc_vn
    sum_c12 = sum(r["c12_direct_tax_vnd"] for r in rows)
    sum_c13 = sum(r["c13_vat_vnd"] for r in rows)
    sum_c14 = sum(r["c14_cost_no_vat_vnd"] for r in rows)
    sum_c15 = sum(r["c15_invoice_vnd"] for r in rows)
    sum_c16 = sum(r["c16_transfer_more_vnd"] for r in rows)
    total_taxes = sum_c12 + sum_c13

    csv_name = f"Bao_Gia_Nhanh_FCL_{ts_str}.csv"
    csv_path = EXPORTS_DIR / csv_name
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "STT", "Ten_Mat_Hang", "SL", "Gia_Tri_Hang_VND", "Phi_ND_TQ", "Phi_ND_VN",
            "Phi_Uy_Thac", "Phi_QT_VC_QT", "Phi_VC_VN", "Gia_EXW_VND", "Gia_CIF_VND",
            "Thue_NK_Khac_VND", "Thue_VAT_VND", "Tong_CP_Chua_VAT",
            "Gia_Tri_Xuat_HD_VND", "Chuyen_Them_VND", "Don_Gia_EXW_USD", "Don_Gia_Xuat_HD_VND",
        ])
        for r in rows:
            w.writerow([
                r["index"], r["name"], r["qty"], r["c1_value_vnd"], r["c2_nd_tq_vnd"], r["c3_nd_vn_vnd"],
                r["c4_ut_vnd"], r["c5_qt_vnd"], r["c6_vc_vn_vnd"], r["c7_exw_vnd"], r["c8_cif_vnd"],
                r["c12_direct_tax_vnd"], r["c13_vat_vnd"], r["c14_cost_no_vat_vnd"],
                r["c15_invoice_vnd"], r["c16_transfer_more_vnd"], r["unit_exw_usd"], r["unit_invoice_vnd"],
            ])

    copy_lines = [
        f"BAO GIA NGUYEN CONT (FCL) - EUREKA LOGISTICS",
        f"So muc hang: {item_count} | Tri gia hang: {_fmt_vnd(total_value)} VND",
        f"Tong phi dich vu (ND TQ + ND VN + UT + QT + VC VN): {_fmt_vnd(selling_price)} VND",
        f"Tong thue (NK/Khac + VAT): {_fmt_vnd(total_taxes)} VND (NK/Khac: {_fmt_vnd(sum_c12)} | VAT: {_fmt_vnd(sum_c13)})",
        f"=> Gia tri xuat hoa don (da VAT): {_fmt_vnd(sum_c15)} VND",
        f"=> So tien chuyen them sau hang: {_fmt_vnd(sum_c16)} VND",
    ]
    summary = (
        f"Báo giá FCL: {item_count} mục | Trị giá {_fmt_vnd(total_value)} đ | "
        f"Phí DV {_fmt_vnd(selling_price)} đ | Thuế {_fmt_vnd(total_taxes)} đ | Xuất HĐ {_fmt_vnd(sum_c15)} đ"
    )
    return {
        "quote_type": "FCL",
        "item_count": item_count,
        "total_value_vnd": round(total_value),
        "selling_price_vnd": round(selling_price),
        "total_direct_tax_vnd": sum_c12,
        "total_vat_vnd": sum_c13,
        "total_taxes_vnd": total_taxes,
        "total_cost_no_vat_vnd": sum_c14,
        "total_invoice_vnd": sum_c15,
        "total_transfer_more_vnd": sum_c16,
        "rows": rows,
        "copy_text": "\n".join(copy_lines),
        "csv_file": csv_name,
        "summary": summary,
    }


# ===========================================================================
# 2. OUTLOOK CLASSIC LEAD SCANNER (PYTHON COM MAPI)
# ===========================================================================

_OUTLOOK_SCANNER_MOD = None
_OUTLOOK_EXPORTER_MOD = None


def _get_outlook_modules():
    global _OUTLOOK_SCANNER_MOD, _OUTLOOK_EXPORTER_MOD
    if _OUTLOOK_SCANNER_MOD is None:
        _OUTLOOK_SCANNER_MOD = _load_script_module(
            "outlook_lead_scanner", SCRIPTS_DIR / "scan_outlook_classic_leads.py"
        )
    if _OUTLOOK_EXPORTER_MOD is None:
        _OUTLOOK_EXPORTER_MOD = _load_script_module(
            "outlook_lead_exporter", SCRIPTS_DIR / "export_outlook_leads_report.py"
        )
    return _OUTLOOK_SCANNER_MOD, _OUTLOOK_EXPORTER_MOD


def check_outlook_status(account: str = "thuyn@erktransport.com") -> Dict[str, Any]:
    """Check if Outlook Classic MAPI COM is ready in worker thread context."""
    import pythoncom

    pythoncom.CoInitialize()
    try:
        scanner, _ = _get_outlook_modules()
        res = scanner.scan_inbox(account=account, mode="check", days=7, batch_label="")
        return {
            "ok": res.get("status") == "OUTLOOK_READY",
            "status": res.get("status", "UNKNOWN"),
            "account": res.get("account", account),
            "inbox_name": res.get("inbox_name", ""),
            "total_items": res.get("total_items", 0),
            "newest_received": res.get("newest_received", ""),
            "oldest_received": res.get("oldest_received", ""),
            "error": res.get("error", ""),
        }
    except Exception as exc:
        return {"ok": False, "status": "OUTLOOK_NOT_READY", "account": account, "error": str(exc)}
    finally:
        pythoncom.CoUninitialize()


SUPPORT_ORDER_HINTS = (
    "đơn hàng", "mã đơn", "vận đơn", "mvđ", "tracking", "giao hàng", "nhận hàng",
    "hóa đơn", "debit", "công nợ", "khiếu nại", "hỗ trợ", "support", "tờ khai",
    "lô hàng", "xe hàng", "order", "shipment", "delivery", "invoice", "complaint",
    "customs", "kiểm hóa", "thông quan",
)
EVENT_SPAM_HINTS = (
    "ssessments", "complimentary pass", "webinar", "conference", "summit",
    "hội nghị", "hội thảo", "tài trợ", "sponsorship", "sponsor", "giải thưởng",
    "award", "triển lãm", "exhibition", "expo", "gala", "unsubscribe",
    "bản tin", "newsletter", "xem trước bài trình bày", "preview presentations",
)

APPROVED_OUTLOOK_CATEGORIES = [
    "Khách hỏi báo giá / tư vấn XNK",
    "Yêu cầu hỗ trợ đơn hàng / CSKH",
    "Đối tác / Hợp tác / NCC chào hàng",
    "Email khác gửi vào support@ (đã loại spam/hội thảo)",
]


def _classify_support_email(scanner: Any, subject: str, sender_name: str, sender_email: str, body: str) -> Optional[Tuple[str, str, str]]:
    """Classify Outlook email into the 4 user-approved categories, rejecting spam/events."""
    subj_l = (subject or "").lower()
    body_l = (body or "")[:3000].lower()
    full_l = f"{subj_l} {sender_name.lower()} {sender_email.lower()} {body_l}"

    if any(h in full_l for h in EVENT_SPAM_HINTS):
        return None
    if any(h in full_l for h in getattr(scanner, "SAAS_SOFTWARE_HINTS", ())):
        return None
    if any(h in sender_email.lower() for h in getattr(scanner, "SYSTEM_EMAIL_HINTS", ())):
        return None
    if any(h in subj_l for h in getattr(scanner, "SYSTEM_SUBJECT_HINTS", ())):
        return None

    text_sb = f"{subj_l} {body_l}"
    if any(h in text_sb for h in getattr(scanner, "QUOTE_CONSULT_HINTS", ())):
        return (
            "Khách hỏi báo giá / tư vấn XNK",
            "Cao",
            "Kiểm tra nhu cầu báo giá / tư vấn tuyến TQ-VN và phản hồi khách.",
        )
    if any(h in text_sb for h in SUPPORT_ORDER_HINTS):
        return (
            "Yêu cầu hỗ trợ đơn hàng / CSKH",
            "Cao",
            "Kiểm tra mã đơn / chứng từ liên quan và chuyển CSKH/Doc xử lý.",
        )
    if (
        any(h in text_sb for h in getattr(scanner, "PARTNERSHIP_HINTS", ()))
        or any(h in full_l for h in getattr(scanner, "INTL_LOGISTICS_HINTS", ()))
        or any(h in full_l for h in getattr(scanner, "PHYSICAL_SUPPLIER_HINTS", ()))
    ):
        return (
            "Đối tác / Hợp tác / NCC chào hàng",
            "Trung bình",
            "Xem hồ sơ đối tác/NCC chào giá để đánh giá cơ hội hợp tác.",
        )
    return (
        "Email khác gửi vào support@ (đã loại spam/hội thảo)",
        "Trung bình",
        "Đọc nhanh nội dung để phân loại và xử lý nếu cần.",
    )


def _fetch_outlook_table_with_recipients(scanner: Any, folder: Any) -> List[Dict[str, Any]]:
    table = folder.GetTable()
    try:
        table.Columns.RemoveAll()
    except Exception:
        pass
    wanted = [
        "EntryID",
        "ConversationID",
        "MessageClass",
        "Subject",
        "SenderName",
        "ReceivedTime",
        "UnRead",
        "To",
        "CC",
        scanner.PR_SENDER_EMAIL_ADDRESS,
        scanner.PR_SENDER_SMTP_ADDRESS,
        scanner.PR_CONVERSATION_INDEX,
    ]
    added: List[str] = []
    for col in wanted:
        try:
            table.Columns.Add(col)
            added.append(col)
        except Exception:
            pass
    rows: List[Dict[str, Any]] = []
    while not table.EndOfTable:
        for raw in table.GetArray(500):
            item: Dict[str, Any] = {}
            for idx, col in enumerate(added):
                if idx < len(raw):
                    item[col] = raw[idx]
            rows.append(item)
    return rows


def run_outlook_leads(
    account: str = "thuyn@erktransport.com",
    mode: str = "weekly",
    days: int = 7,
    merge_excel: bool = True,
    filter_source: str = "support_group",
    on_progress: Optional[Callable[[str], None]] = None,
) -> Dict[str, Any]:
    """Scan Outlook Classic Inbox (default support@erktransport.com group) via COM MAPI."""
    import pythoncom
    import win32com.client

    def prog(msg: str):
        if on_progress:
            on_progress(msg)

    mode_clean = "all" if str(mode).strip().lower() == "all" else "weekly"
    days_clean = max(1, min(365, _safe_int(days, 7)))
    acc_clean = (account or "thuyn@erktransport.com").strip() or "thuyn@erktransport.com"
    source_clean = "all_inbox" if str(filter_source or "").strip().lower() == "all_inbox" else "support_group"

    pythoncom.CoInitialize()
    try:
        scanner, exporter = _get_outlook_modules()
        outlook = win32com.client.Dispatch("Outlook.Application")
        namespace = outlook.GetNamespace("MAPI")
        store, inbox, resolved_account = scanner._resolve_inbox(namespace, acc_clean)

        today_str = datetime.now(VN_TZ).strftime("%d/%m/%Y")
        today_iso = datetime.now(VN_TZ).strftime("%Y-%m-%d")
        batch_label = f"Quét {source_clean} {today_str}" if mode_clean == "all" else f"{source_clean} {today_str} ({days_clean} ngày)"

        prog(f"Đang đọc bảng Inbox Outlook ({resolved_account} · {source_clean})...")
        inbox_rows = _fetch_outlook_table_with_recipients(scanner, inbox)
        now_local = datetime.now()
        cutoff = now_local - timedelta(days=days_clean) if mode_clean == "weekly" else None

        total_in_window = 0
        excluded_non_support = 0
        excluded_spam_internal = 0
        candidate_rows: List[Tuple[datetime, Dict[str, Any]]] = []

        for row in inbox_rows:
            rec_dt = scanner._to_local_naive(row.get("ReceivedTime"))
            if cutoff is not None and (rec_dt is None or rec_dt < cutoff):
                continue
            msg_class = str(row.get("MessageClass") or "")
            if msg_class and not msg_class.startswith("IPM.Note"):
                continue
            total_in_window += 1

            to_str = str(row.get("To") or "")
            cc_str = str(row.get("CC") or "")
            if source_clean == "support_group":
                rcpt_l = f"{to_str} {cc_str}".lower()
                if ("support@erktransport.com" not in rcpt_l) and ("support-eureka" not in rcpt_l):
                    excluded_non_support += 1
                    continue

            sender_email = str(row.get(scanner.PR_SENDER_SMTP_ADDRESS) or row.get(scanner.PR_SENDER_EMAIL_ADDRESS) or "")
            sender_name = str(row.get("SenderName") or "")
            subj = str(row.get("Subject") or "")
            if "@erktransport.com" in sender_email.lower() and "support" not in sender_email.lower():
                excluded_spam_internal += 1
                continue
            if any(h in sender_name.lower() for h in ("sharepoint", "microsoft teams", "onedrive")):
                excluded_spam_internal += 1
                continue
            if any(h in subj.lower() for h in EVENT_SPAM_HINTS):
                excluded_spam_internal += 1
                continue

            candidate_rows.append((rec_dt or datetime.min, row))

        candidate_rows.sort(key=lambda pair: pair[0], reverse=True)
        prog(f"Đang phân tích {len(candidate_rows)} email phù hợp phạm vi...")

        category_counts: Dict[str, int] = {k: 0 for k in APPROVED_OUTLOOK_CATEGORIES}
        leads: List[Dict[str, Any]] = []

        for rec_dt, row in candidate_rows:
            entry_id = str(row.get("EntryID") or "")
            if not entry_id:
                continue
            try:
                mail_item = namespace.GetItemFromID(entry_id)
            except Exception:
                continue

            subject = _strip_emoji(str(getattr(mail_item, "Subject", "") or row.get("Subject") or ""))
            sender_name = _strip_emoji(str(getattr(mail_item, "SenderName", "") or row.get("SenderName") or ""))
            fallback_email = str(row.get(scanner.PR_SENDER_SMTP_ADDRESS) or row.get(scanner.PR_SENDER_EMAIL_ADDRESS) or "")
            sender_email = scanner._resolve_smtp_from_item(mail_item, fallback_email)
            body_text = str(getattr(mail_item, "Body", "") or "")
            to_line = _strip_emoji(str(getattr(mail_item, "To", "") or row.get("To") or ""))
            cc_line = _strip_emoji(str(getattr(mail_item, "CC", "") or row.get("CC") or ""))
            unread = bool(row.get("UnRead", getattr(mail_item, "UnRead", False)))

            classified = _classify_support_email(scanner, subject, sender_name, sender_email, body_text)
            if classified is None:
                excluded_spam_internal += 1
                continue

            cat, prio, action = classified
            category_counts[cat] = category_counts.get(cat, 0) + 1
            leads.append(
                {
                    "batch": batch_label,
                    "entry_id": entry_id,
                    "priority": prio,
                    "category": cat,
                    "received_time": scanner._format_dt(rec_dt),
                    "original_status": "Chưa đọc" if unread else "Đã đọc",
                    "tab": str(inbox.Name),
                    "to_line": to_line,
                    "cc_line": cc_line,
                    "sender_name": sender_name,
                    "sender_email": sender_email,
                    "subject": subject,
                    "summary": _strip_emoji(scanner._clean_text(body_text, limit=360)),
                    "body_preview": _strip_emoji(body_text[:3500]),
                    "action": action,
                }
            )

        meta = {
            "account": resolved_account,
            "filter_source": source_clean,
            "scan_time": datetime.now(VN_TZ).strftime("%d/%m/%Y %H:%M") + " (GMT+7)",
            "scan_window": "Toàn bộ hộp thư đến" if mode_clean == "all" else f"{days_clean} ngày gần nhất",
            "batch_label": batch_label,
            "tabs_checked": f"Outlook Classic - {inbox.Name} ({'support@erktransport.com' if source_clean == 'support_group' else 'Toàn bộ Inbox'})",
            "total_24h": total_in_window,
            "multi_turn_excluded_count": excluded_non_support,
            "single_excluded_count": excluded_spam_internal,
            "potential_leads_count": len(leads),
            "category_counts": category_counts,
            "technical_notes": [
                "Quét trực tiếp Outlook Classic COM MAPI, giữ nguyên trạng thái Đã đọc / Chưa đọc.",
                "Lọc email gửi tới group support@erktransport.com (mặc định), loại bỏ spam/hội thảo/nội bộ và phân 4 nhóm chuẩn.",
            ],
        }

        EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
        csv_name = f"Mail_Support_Outlook_{today_iso}.csv"
        csv_path = EXPORTS_DIR / csv_name
        with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow([
                "STT", "Dot_Quet", "Uu_Tien", "Nhom_Tieu_Chi", "Thoi_Gian_Nhan",
                "Trang_Thai", "Nguoi_Gui", "Email", "Gui_Toi_To_CC", "Tieu_De", "Tom_Tat", "Hanh_Dong_Goi_Y",
            ])
            for idx, item in enumerate(leads, start=1):
                w.writerow([
                    idx, item["batch"], item["priority"], item["category"], item["received_time"],
                    item["original_status"], item["sender_name"], item["sender_email"],
                    f"To: {item['to_line']} | CC: {item['cc_line']}",
                    item["subject"], item["summary"], item["action"],
                ])

        prog(f"Đang xuất Excel 2 sheet ({len(leads)} email)...")
        json_tmp_path = EXPORTS_DIR / f"outlook_leads_tmp_{today_iso}.json"
        json_tmp_path.write_text(json.dumps({"metadata": meta, "potential_leads": leads}, ensure_ascii=False, indent=2), encoding="utf-8")

        xlsx_copy_name = f"BAO_CAO_MAIL_TIEM_NANG_OUTLOOK_{today_iso}.xlsx"
        xlsx_copy_path = EXPORTS_DIR / xlsx_copy_name
        exporter.export_report(json_tmp_path, xlsx_copy_path, merge=False)

        master_xlsx = REPORTS_DIR / "BAO_CAO_MAIL_TIEM_NANG_OUTLOOK.xlsx"
        excel_locked_warning = ""
        master_updated = False
        if merge_excel:
            try:
                exporter.export_report(json_tmp_path, master_xlsx, merge=True)
                master_updated = True
            except (SystemExit, PermissionError):
                excel_locked_warning = (
                    f"File tổng hợp '{master_xlsx.name}' đang mở trong Excel nên chưa ghi đè trực tiếp; "
                    f"đã lưu bản mới vào Downloads\\cms_erk_exports\\{xlsx_copy_name}."
                )

        src_desc = "group support@erktransport.com" if source_clean == "support_group" else "toàn bộ Inbox"
        summary = (
            f"Lọc Outlook ({src_desc}): Quét {total_in_window} email | "
            f"Khác nhóm/spam đã loại: {excluded_non_support + excluded_spam_internal} | "
            f"Phù hợp: {len(leads)} email"
        )
        return {
            "metadata": meta,
            "filter_source": source_clean,
            "category_counts": category_counts,
            "leads": leads[:250],
            "total_leads": len(leads),
            "csv_file": csv_name,
            "xlsx_file": xlsx_copy_name,
            "master_xlsx": str(master_xlsx),
            "master_updated": master_updated,
            "excel_locked_warning": excel_locked_warning,
            "summary": summary,
        }
    finally:
        pythoncom.CoUninitialize()


def get_outlook_email_body(entry_id: str) -> Dict[str, Any]:
    """Read full email content from Outlook Classic by EntryID without modifying UnRead."""
    import pythoncom
    import win32com.client

    eid = str(entry_id or "").strip()
    if not eid:
        raise ValueError("Thiếu EntryID email.")

    pythoncom.CoInitialize()
    try:
        scanner, _ = _get_outlook_modules()
        outlook = win32com.client.Dispatch("Outlook.Application")
        ns = outlook.GetNamespace("MAPI")
        item = ns.GetItemFromID(eid)
        rec_dt = scanner._to_local_naive(getattr(item, "ReceivedTime", None))
        sender_email = scanner._resolve_smtp_from_item(item, "")
        attachments = []
        try:
            for att in item.Attachments:
                attachments.append(str(getattr(att, "FileName", "") or ""))
        except Exception:
            pass
        body_raw = str(getattr(item, "Body", "") or "")
        if not body_raw.strip():
            html_raw = str(getattr(item, "HTMLBody", "") or "")
            if html_raw.strip():
                txt = re.sub(r"(?is)<(style|script)\b[^>]*>.*?</\1>", "", html_raw)
                txt = re.sub(r"(?i)<br\s*/?>", "\n", txt)
                txt = re.sub(r"(?i)</(p|div|tr|li|h[1-6])>", "\n", txt)
                txt = re.sub(r"<[^>]+>", " ", txt)
                txt = html.unescape(txt).replace("\r\n", "\n").replace("\r", "\n")
                txt = re.sub(r"[ \t]+", " ", txt)
                txt = re.sub(r"\n{3,}", "\n\n", txt)
                body_raw = txt.strip()
        body_clean = _strip_emoji(body_raw)[:15000]
        if not body_clean.strip():
            body_clean = "(Email không có nội dung văn bản thuần — vui lòng bấm 'Mở trực tiếp trên Outlook Classic' để xem nguyên bản.)"
        return {
            "ok": True,
            "entry_id": eid,
            "subject": _strip_emoji(str(getattr(item, "Subject", "") or "")),
            "sender_name": _strip_emoji(str(getattr(item, "SenderName", "") or "")),
            "sender_email": sender_email,
            "to_line": _strip_emoji(str(getattr(item, "To", "") or "")),
            "cc_line": _strip_emoji(str(getattr(item, "CC", "") or "")),
            "received_time": scanner._format_dt(rec_dt),
            "unread": bool(getattr(item, "UnRead", False)),
            "attachments": attachments,
            "body": body_clean,
        }
    finally:
        pythoncom.CoUninitialize()


def open_outlook_email(entry_id: str) -> Dict[str, Any]:
    """Open the email window in Outlook Classic desktop app on the company PC."""
    import pythoncom
    import win32com.client

    eid = str(entry_id or "").strip()
    if not eid:
        raise ValueError("Thiếu EntryID email.")

    pythoncom.CoInitialize()
    try:
        outlook = win32com.client.Dispatch("Outlook.Application")
        ns = outlook.GetNamespace("MAPI")
        item = ns.GetItemFromID(eid)
        item.Display(False)
        return {
            "ok": True,
            "subject": _strip_emoji(str(getattr(item, "Subject", "") or "")),
            "message": "Đã bật cửa sổ email trong Outlook Classic trên máy công ty.",
        }
    finally:
        pythoncom.CoUninitialize()


# ===========================================================================
# 3. XNK POLICY & HS CODE LOOKUP (LOCAL PYTHON + NOTEBOOKLM CLI)
# ===========================================================================

NOTEBOOK_CATALOG: Dict[str, Dict[str, Any]] = {
    "hs_vn": {
        "id": "c3b76775-2095-4866-b634-139c71e0df40",
        "title": "Hướng Dẫn Tra Mã HS Code Theo Sáu Quy Tắc",
        "sources": 87,
    },
    "cn_export": {
        "id": "e6f63d82-c00f-4876-9e45-1673a45408b1",
        "title": "Hàng hóa kiểm soát chặt khi xuất khẩu ở trung quốc 2026",
        "sources": 26,
    },
    "specialized": {
        "id": "430a7e0e-6c27-4384-a86e-94869bfba37",  # normalized below if needed
        "title": "THỦ TỤC HỒ SƠ KIỂM SOÁT HÀNG HÓA THEO CHUYÊN NGÀNH",
        "sources": 52,
    },
    "risk_2026": {
        "id": "b3954c5b-d6c1-46b6-9192-2c2c30d72419",
        "title": "CẨM NANG HỎI ĐÁP HÀNG RỦI RO TỪ 1/7/2026",
        "sources": 21,
    },
}
# Exact UUID for specialized notebook from notebook/SKILL.md:
NOTEBOOK_CATALOG["specialized"]["id"] = "430a7e0e-6c27-4384-a86e-9486f9bfba37"

_NLM_CACHE_LOCK = threading.Lock()
_NLM_STATUS_CACHE: Dict[str, Any] = {"ts": 0.0, "data": None}


def check_notebooklm_status(force: bool = False) -> Dict[str, Any]:
    """Check whether `nlm.exe` credentials are still valid (cached 120s)."""
    now = time.time()
    with _NLM_CACHE_LOCK:
        if not force and _NLM_STATUS_CACHE["data"] and (now - _NLM_STATUS_CACHE["ts"] < 120):
            return _NLM_STATUS_CACHE["data"]

    if not NLM_EXE.exists():
        res = {
            "ok": False,
            "available": False,
            "message": f"Không tìm thấy CLI {NLM_EXE}",
            "checked_at": datetime.now(VN_TZ).strftime("%d/%m/%Y %H:%M:%S"),
        }
    else:
        try:
            env = dict(os.environ)
            env["PYTHONIOENCODING"] = "utf-8"
            proc = subprocess.run(
                [str(NLM_EXE), "login", "--check"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=15,
                env=env,
            )
            out = (proc.stdout or "") + "\n" + (proc.stderr or "")
            out_clean = _strip_emoji(re.sub(r"[\u2713\u2717\u2022\u2500\u2502\u250c\u2510\u2514\u2518]", "", out)).strip()
            ok = proc.returncode == 0 and "expired" not in out_clean.lower() and "failed" not in out_clean.lower()
            msg = "Sẵn sàng (thuyn.bic@gmail.com)" if ok else (out_clean or "Phiên NotebookLM đã hết hạn — chạy 'nlm login' trên máy công ty.")
            res = {
                "ok": ok,
                "available": True,
                "message": msg[:260],
                "checked_at": datetime.now(VN_TZ).strftime("%d/%m/%Y %H:%M:%S"),
            }
        except Exception as exc:
            res = {
                "ok": False,
                "available": True,
                "message": str(exc)[:220],
                "checked_at": datetime.now(VN_TZ).strftime("%d/%m/%Y %H:%M:%S"),
            }

    with _NLM_CACHE_LOCK:
        _NLM_STATUS_CACHE["ts"] = now
        _NLM_STATUS_CACHE["data"] = res
    return res


def save_nlm_cookie(cookie_text: str) -> Dict[str, Any]:
    """Import Google NotebookLM cookies via `nlm login --manual --file` without opening Chrome CDP."""
    raw = (cookie_text or "").strip()
    if not raw:
        return {"ok": False, "error": "Chuỗi Cookie NotebookLM đang trống."}
    if not NLM_EXE.exists():
        return {"ok": False, "error": f"Không tìm thấy CLI {NLM_EXE}"}

    tmp_path = ""
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".txt",
            encoding="utf-8",
            delete=False,
        ) as f:
            f.write(raw)
            tmp_path = f.name

        env = dict(os.environ)
        env["PYTHONIOENCODING"] = "utf-8"
        proc = subprocess.run(
            [str(NLM_EXE), "login", "--manual", "--file", tmp_path],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=35,
            env=env,
        )
        raw_out = (proc.stdout or "") + "\n" + (proc.stderr or "")
        cleaned = re.sub(r"\x1b\[[0-9;]*m", "", raw_out)
        cleaned = _strip_emoji(re.sub(r"[\u2713\u2717\u2022\u2500\u2502\u250c\u2510\u2514\u2518]", "", cleaned)).strip()

        with _NLM_CACHE_LOCK:
            _NLM_STATUS_CACHE["ts"] = 0.0
            _NLM_STATUS_CACHE["data"] = None

        if proc.returncode == 0:
            st = check_notebooklm_status(force=True)
            return {
                "ok": True,
                "message": "Đã lưu & xác thực cookie NotebookLM thành công!",
                "output": cleaned[:500],
                "status": st,
            }
        return {
            "ok": False,
            "error": cleaned[:500] or "Cookie NotebookLM không hợp lệ hoặc đã hết hạn.",
        }
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": "Quá thời gian xác thực cookie NotebookLM (timeout 35s)."}
    except Exception as exc:
        return {"ok": False, "error": f"Lỗi khi lưu cookie NotebookLM: {exc}"}
    finally:
        if tmp_path:
            try:
                Path(tmp_path).unlink(missing_ok=True)
            except Exception:
                pass


def launch_nlm_login() -> Dict[str, Any]:
    """Clear cache and launch `nlm login` interactive Google sign-in browser window on host PC."""
    if not NLM_EXE.exists():
        return {"ok": False, "error": f"Không tìm thấy {NLM_EXE}"}
    with _NLM_CACHE_LOCK:
        _NLM_STATUS_CACHE["ts"] = 0.0
        _NLM_STATUS_CACHE["data"] = None
    creationflags = getattr(subprocess, "CREATE_NEW_CONSOLE", 0)
    subprocess.Popen([str(NLM_EXE), "login"], creationflags=creationflags)
    return {
        "ok": True,
        "message": "Đã bật cửa sổ đăng nhập Google NotebookLM trên máy công ty. Nếu Chrome không tự bật, hãy dùng mục 'Cập nhật Cookie NotebookLM' ngay trên web.",
    }


_XNK_DB_LOCK = threading.Lock()
_XNK_DB_CACHE: Optional[Dict[str, Any]] = None


def _fmt_tax_cell(val: Any) -> str:
    if val is None or (isinstance(val, float) and pd.isna(val)):
        return "-"
    s = str(val).strip()
    if s.lower() in ("nan", "none", ""):
        return "-"
    try:
        f = float(s)
        if f < 1:
            return f"{int(round(f * 100))}%"
        if f.is_integer():
            return f"{int(f)}%"
        return f"{f}%"
    except Exception:
        return s


def _load_xnk_databases() -> Dict[str, Any]:
    global _XNK_DB_CACHE
    with _XNK_DB_LOCK:
        if _XNK_DB_CACHE is not None:
            return _XNK_DB_CACHE

        db: Dict[str, Any] = {
            "tariff_rows": [],
            "ann_rows": [],
            "risk_dict": {},
            "epr_items": [],
            "cn_tax_8": {},
            "cn_tax_10": {},
            "cn_dual_hs": {},
            "cn_lic_hs": {},
            "cn_dual_pages": [],
        }

        # 1. VN Tariff 2026 (danh_muc_xnk.txt)
        tariff_file = KNOWLEDGE_RULES_DIR / "danh_muc_xnk.txt"
        if tariff_file.exists():
            df = pd.read_csv(tariff_file, sep="\t", low_memory=False)
            cols = list(df.columns)
            col_code = next((c for c in cols if "Mã hàng" in str(c) or "Ma hang" in str(c)), cols[5])
            col_vi = next((c for c in cols if "Tiếng Việt" in str(c)), cols[6])
            col_en = next((c for c in cols if "Tiếng Anh" in str(c)), cols[7])
            col_unit = next((c for c in cols if "Đơn vị" in str(c)), cols[8])
            col_mfn = next((c for c in cols if "ưu đãi" in str(c).lower()), cols[12])
            col_vat = next((c for c in cols if "VAT" in str(c)), cols[15])
            col_acfta = next((c for c in cols if "ACFTA" in str(c)), cols[18])
            col_policy = next((c for c in cols if "Chính sách" in str(c)), cols[min(94, len(cols) - 1)])

            for _, r in df.iterrows():
                code = _clean_hs(r.get(col_code))
                if not code:
                    continue
                vi = str(r.get(col_vi) or "").strip()
                en = str(r.get(col_en) or "").strip()
                if vi.lower() == "nan":
                    vi = ""
                if en.lower() == "nan":
                    en = ""
                pol = str(r.get(col_policy) or "").strip()
                if pol.lower() == "nan":
                    pol = ""
                db["tariff_rows"].append(
                    {
                        "code": code,
                        "code_fmt": _format_hs(code),
                        "desc_vi": vi,
                        "desc_en": en,
                        "unit": "" if pd.isna(r.get(col_unit)) else str(r.get(col_unit)).strip(),
                        "mfn": _fmt_tax_cell(r.get(col_mfn)),
                        "vat": _fmt_tax_cell(r.get(col_vat)),
                        "acfta": _fmt_tax_cell(r.get(col_acfta)),
                        "policy": pol or "Bình thường",
                        "search_blob": f"{vi} {en} {pol}".lower(),
                    }
                )

        # 2. Classification announcements
        ann_file = KNOWLEDGE_RULES_DIR / "thong_bao_phan_loai.txt"
        if ann_file.exists():
            df_ann = pd.read_csv(ann_file, sep="\t", low_memory=False)
            for _, r in df_ann.iterrows():
                code = _clean_hs(r.get("Mã HS"))
                desc = str(r.get("Mô tả hàng hóa") or "").strip()
                if desc and desc.lower() != "nan":
                    db["ann_rows"].append({"code": code, "code_fmt": _format_hs(code), "desc": desc})

        # 3. Risk HS / QCVN / TCVN JSON (1,833 entries)
        risk_file = KNOWLEDGE_RULES_DIR / "danh_muc_tra_cuu_hs_code_rui_ro.json"
        if risk_file.exists():
            raw_risk = json.loads(risk_file.read_text(encoding="utf-8"))
            if isinstance(raw_risk, dict):
                db["risk_dict"] = raw_risk

        # 4. EPR catalog
        epr_file = KNOWLEDGE_RULES_DIR / "danh_muc_epr_catalog.json"
        if epr_file.exists():
            raw_epr = json.loads(epr_file.read_text(encoding="utf-8"))
            if isinstance(raw_epr, dict):
                for k, v in raw_epr.items():
                    if isinstance(v, list):
                        for item in v:
                            if isinstance(item, dict):
                                item_copy = dict(item)
                                item_copy["_group"] = k
                                db["epr_items"].append(item_copy)

        # 5. China export policy master (Excel + fallback TSV/TXT)
        try:
            cn_mod = _load_script_module("cn_policy_master", SCRIPTS_DIR / "check_china_export_policy_master.py")
            t8, t10, dual_hs, lic_hs = cn_mod.load_reference_databases()
            db["cn_tax_8"] = t8
            db["cn_tax_10"] = t10
            db["cn_dual_hs"] = dual_hs
            db["cn_lic_hs"] = lic_hs
        except Exception:
            pass

        if not db["cn_tax_8"]:
            ref_txt = KNOWLEDGE_RULES_DIR / "hoan_thue_trung_quoc.txt"
            if ref_txt.exists():
                df_cn = pd.read_csv(ref_txt, sep="\t", low_memory=False)
                for _, r in df_cn.iterrows():
                    c8 = _clean_hs(r.get("HS code 8 số"))
                    c10 = _clean_hs(r.get("Mã hàng hóa / HS code"))
                    val = (r.get("Thuế suất GTGT/VAT"), r.get("Thuế suất hoàn thuế xuất khẩu"), str(r.get("Tên hàng hóa tiếng Trung") or ""))
                    if c8:
                        db["cn_tax_8"][c8] = val
                    if c10:
                        db["cn_tax_10"][c10] = val

        dual_txt = KNOWLEDGE_RULES_DIR / "china_dual_use_catalog.txt"
        if dual_txt.exists():
            raw_dual = dual_txt.read_text(encoding="utf-8", errors="ignore")
            for p in raw_dual.split("--- Page "):
                if not p.strip():
                    continue
                first_line = p.split("\n", 1)[0]
                pnum = first_line.split(" ---")[0].strip()
                db["cn_dual_pages"].append((pnum, p))

        _XNK_DB_CACHE = db
        return db


def run_xnk_lookup(params: Dict[str, Any], on_progress: Optional[Callable[[str], None]] = None) -> Dict[str, Any]:
    """Run XNK Policy / HS Code lookup via fast local Python knowledge OR NotebookLM CLI."""
    def prog(msg: str):
        if on_progress:
            on_progress(msg)

    mode = str(params.get("mode") or "local").strip().lower()
    if mode == "notebooklm":
        nb_key = str(params.get("notebook_key") or "hs_vn").strip()
        nb = NOTEBOOK_CATALOG.get(nb_key) or NOTEBOOK_CATALOG["hs_vn"]
        question = str(params.get("question") or params.get("query") or "").strip()
        if not question:
            raise ValueError("Vui lòng nhập câu hỏi cần tra cứu trong NotebookLM.")
        if not NLM_EXE.exists():
            raise RuntimeError(f"Không tìm thấy {NLM_EXE}.")

        prog(f"Đang gửi câu hỏi tới Sổ tay '{nb['title']}'...")
        env = dict(os.environ)
        env["PYTHONIOENCODING"] = "utf-8"
        proc = subprocess.run(
            [str(NLM_EXE), "query", "notebook", nb["id"], question, "--json", "--timeout", "150"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=165,
            env=env,
        )
        stdout = (proc.stdout or "").strip()
        stderr = (proc.stderr or "").strip()
        if proc.returncode != 0 or "credentials have expired" in (stdout + stderr).lower() or "authentication failed" in (stdout + stderr).lower():
            err_msg = _strip_emoji(stderr or stdout or "Lỗi truy vấn NotebookLM")
            if "expired" in err_msg.lower() or "authentication" in err_msg.lower():
                raise RuntimeError(
                    "Phiên đăng nhập Google NotebookLM (thuyn.bic@gmail.com) đã hết hạn. "
                    "Chị chạy lệnh 'nlm login' trên máy công ty để gia hạn, hoặc chuyển sang chế độ 'Kho dữ liệu nội bộ (Python nhanh)' ngay bên dưới."
                )
            raise RuntimeError(f"NotebookLM trả lỗi (code {proc.returncode}): {err_msg[:400]}")

        answer_text = ""
        citations: List[Any] = []
        try:
            parsed = json.loads(stdout)
            if isinstance(parsed, dict):
                val = parsed.get("value") if isinstance(parsed.get("value"), dict) else parsed
                answer_text = _strip_emoji(str(val.get("answer") or parsed.get("answer") or stdout))
                citations = val.get("references") or val.get("citations") or []
            else:
                answer_text = _strip_emoji(stdout)
        except Exception:
            answer_text = _strip_emoji(stdout)

        summary = f"NotebookLM [{nb['title']}]: {question[:80]}"
        return {
            "mode": "notebooklm",
            "notebook_key": nb_key,
            "notebook_title": nb["title"],
            "notebook_id": nb["id"],
            "question": question,
            "answer": answer_text,
            "citations_count": len(citations) if isinstance(citations, list) else 0,
            "summary": summary,
        }

    # --- LOCAL PYTHON KNOWLEDGE MODE ---
    raw_query = str(params.get("query") or "").strip()
    raw_hs = str(params.get("hs_code") or "").strip()
    scope = str(params.get("scope") or "all").strip().lower()
    if not raw_query and not raw_hs:
        raise ValueError("Vui lòng nhập Tên hàng hóa (từ khóa) hoặc Mã HS để tra cứu.")

    # Auto-detect HS code if user pasted digits in query box
    hs_clean = _clean_hs(raw_hs)
    kw_clean = raw_query.strip()
    if not hs_clean and re.fullmatch(r"[\d.\s]{4,12}", kw_clean):
        hs_clean = _clean_hs(kw_clean)
        kw_clean = ""

    prog("Đang nạp & tra cứu kho tri thức XNK nội bộ (VN + Trung Quốc 2026)...")
    db = _load_xnk_databases()
    kw_lower = kw_clean.lower()

    vn_tariffs: List[Dict[str, Any]] = []
    announcements: List[Dict[str, Any]] = []
    risk_items: List[Dict[str, Any]] = []
    epr_hits: List[Dict[str, Any]] = []
    cn_refund: List[Dict[str, Any]] = []
    cn_dual_use: List[Dict[str, Any]] = []
    cn_license: List[Dict[str, Any]] = []

    if scope in ("all", "vn_hs"):
        for r in db["tariff_rows"]:
            if hs_clean and r["code"].startswith(hs_clean):
                vn_tariffs.append({k: r[k] for k in ("code_fmt", "desc_vi", "desc_en", "unit", "mfn", "vat", "acfta", "policy")})
            elif not hs_clean and kw_lower and kw_lower in r["search_blob"]:
                vn_tariffs.append({k: r[k] for k in ("code_fmt", "desc_vi", "desc_en", "unit", "mfn", "vat", "acfta", "policy")})
            if len(vn_tariffs) >= 35:
                break

        for a in db["ann_rows"]:
            if (hs_clean and a["code"].startswith(hs_clean)) or (not hs_clean and kw_lower and kw_lower in a["desc"].lower()):
                announcements.append(a)
                if len(announcements) >= 15:
                    break

        for rk_hs, entries in db["risk_dict"].items():
            rk_clean = _clean_hs(rk_hs)
            for e in entries if isinstance(entries, list) else [entries]:
                if not isinstance(e, dict):
                    continue
                name = str(e.get("Tên sản phẩm, hàng hóa") or "")
                qcvn = str(e.get("Quy chuẩn kỹ thuật/Tiêu chuẩn") or "")
                req = str(e.get("Yêu cầu quản lý chất lượng tương ứng") or "")
                blob = f"{name} {qcvn} {req}".lower()
                matched = (hs_clean and (rk_clean.startswith(hs_clean) or hs_clean.startswith(rk_clean[:6]))) or (
                    kw_lower and kw_lower in blob
                )
                if matched:
                    risk_items.append(
                        {
                            "hs_code": str(e.get("Mã số HS gốc") or _format_hs(rk_clean)),
                            "name": name,
                            "qcvn": qcvn,
                            "requirement": req[:320],
                        }
                    )
                    if len(risk_items) >= 30:
                        break
            if len(risk_items) >= 30:
                break

        if kw_lower:
            for epr in db["epr_items"]:
                blob = json.dumps(epr, ensure_ascii=False).lower()
                if kw_lower in blob or (hs_clean and hs_clean[:6] in blob):
                    epr_hits.append(
                        {
                            "group": epr.get("_group", ""),
                            "name": str(epr.get("product") or epr.get("name") or epr.get("Sản phẩm") or str(epr)[:120]),
                            "detail": _strip_emoji(str(epr.get("rate") or epr.get("regulation") or epr.get("Ghi chú") or "")),
                        }
                    )
                    if len(epr_hits) >= 15:
                        break

    if scope in ("all", "cn_export"):
        # CN export refund / loss
        seen_cn = set()
        target_codes = [hs_clean] if hs_clean else [r["code_fmt"].replace(".", "") for r in vn_tariffs[:12]]
        for code in target_codes:
            c8 = code[:8]
            for src_dict in (db["cn_tax_10"], db["cn_tax_8"]):
                for k, v in src_dict.items():
                    if k.startswith(code) or (c8 and k.startswith(c8)):
                        if k in seen_cn:
                            continue
                        seen_cn.add(k)
                        vat_v, ref_v, zh_name = v
                        cn_refund.append(
                            {
                                "hs_cn": k,
                                "name_zh": zh_name,
                                "vat": _fmt_tax_cell(vat_v),
                                "refund": _fmt_tax_cell(ref_v),
                            }
                        )
                        if len(cn_refund) >= 20:
                            break
                if len(cn_refund) >= 20:
                    break

        # Dual-use Excel lookup
        for code in target_codes:
            for k, v in db["cn_dual_hs"].items():
                if k.startswith(code[:6]) or (code and code.startswith(k[:6])):
                    c_code, note, ref_name = v
                    cn_dual_use.append(
                        {"source": "Danh mục Lưỡng dụng 2026", "hs_cn": k, "control_code": c_code, "detail": note or ref_name}
                    )
                    if len(cn_dual_use) >= 15:
                        break

        # Also keyword search in dual_use catalog txt
        search_term = kw_lower or hs_clean
        if search_term and len(cn_dual_use) < 15:
            for pnum, ptext in db["cn_dual_pages"]:
                if search_term in ptext.lower():
                    snippets = [ln.strip() for ln in ptext.splitlines() if search_term in ln.lower()][:2]
                    cn_dual_use.append(
                        {"source": f"Catalog Lưỡng dụng (Trang {pnum})", "hs_cn": hs_clean or "-", "control_code": "Dual-Use", "detail": " | ".join(snippets)[:260]}
                    )
                    if len(cn_dual_use) >= 15:
                        break

        # Export license Excel lookup
        for code in target_codes:
            for k, v in db["cn_lic_hs"].items():
                if k.startswith(code[:6]) or (code and code.startswith(k[:6])):
                    itype, iname = v
                    cn_license.append({"hs_cn": k, "type": itype, "name": iname})
                    if len(cn_license) >= 15:
                        break

    EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
    slug = re.sub(r"[^A-Za-z0-9]+", "_", hs_clean or kw_clean)[:24].strip("_") or "query"
    today_iso = datetime.now(VN_TZ).strftime("%Y-%m-%d")
    csv_name = f"Tra_Cuu_XNK_{slug}_{today_iso}.csv"
    csv_path = EXPORTS_DIR / csv_name
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Nhom", "Ma_HS", "Mo_Ta", "MFN_VAT_ACFTA_Hoac_HoanThue", "Chinh_Sach_Hoac_QCVN"])
        for t in vn_tariffs:
            w.writerow(["Bieu_Thue_VN", t["code_fmt"], t["desc_vi"], f"MFN {t['mfn']} | VAT {t['vat']} | FormE {t['acfta']}", t["policy"]])
        for r in risk_items:
            w.writerow(["Rui_Ro_QCVN", r["hs_code"], r["name"], r["qcvn"], r["requirement"]])
        for c in cn_refund:
            w.writerow(["Hoan_Thue_TQ", c["hs_cn"], c["name_zh"], f"VAT {c['vat']} | Hoan thue {c['refund']}", "Kiem tra them hsbianma.com"])
        for d in cn_dual_use:
            w.writerow(["Luong_Dung_TQ", d["hs_cn"], d["source"], d["control_code"], d["detail"]])
        for l in cn_license:
            w.writerow(["Giay_Phep_XK_TQ", l["hs_cn"], l["type"], l["name"], "Yeu cau giay phep XK"])

    q_label = hs_clean or kw_clean
    summary = (
        f"Tra cứu XNK '{q_label}': {len(vn_tariffs)} dòng biểu thuế VN | "
        f"{len(risk_items)} cảnh báo QCVN/rủi ro | {len(cn_refund)} dòng hoàn thuế TQ | "
        f"{len(cn_dual_use) + len(cn_license)} cảnh báo kiểm soát/giấy phép XK TQ"
    )
    return {
        "mode": "local",
        "query": kw_clean,
        "hs_code": hs_clean,
        "scope": scope,
        "counts": {
            "vn_tariffs": len(vn_tariffs),
            "risk_items": len(risk_items),
            "announcements": len(announcements),
            "cn_refund": len(cn_refund),
            "cn_control": len(cn_dual_use) + len(cn_license),
        },
        "vn_tariffs": vn_tariffs,
        "risk_items": risk_items,
        "announcements": announcements,
        "epr_hits": epr_hits,
        "cn_refund": cn_refund,
        "cn_dual_use": cn_dual_use,
        "cn_license": cn_license,
        "csv_file": csv_name,
        "summary": summary,
    }


# ===========================================================================
# 4. PRE-DOC CHECK CMS (CONFIRMED INFO ORDERS NOT YET IN DECLAR/CAR/SHIPMENT)
# ===========================================================================


def run_pre_doc_check(
    scope: str = "china_pending",
    include_has_car_no_file: bool = False,
    on_progress: Optional[Callable[[str], None]] = None,
) -> Dict[str, Any]:
    """Scan CMS warehouse packages for orders with IsInfoFinish=True that have no Car/File/Declaration yet."""

    def prog(msg: str):
        if on_progress:
            on_progress(msg)

    kho = cms_svc.get_kho_client()
    sess = kho.build_http_session()

    scope_clean = "before_export" if str(scope).strip().lower() == "before_export" else "china_pending"
    target_statuses = [0, 1, 2, 3, 4, 5, 6, 7] if scope_clean == "before_export" else [0, 1, 2, 3, 4, 5, 6]

    prog("Đang tải danh sách trạng thái kiện kho CMS...")
    raw_statuses = kho._post_json(sess, "/Package/GetListStatus", {})
    status_names: Dict[int, str] = {}
    if isinstance(raw_statuses, list):
        for s in raw_statuses:
            vid = s.get("Value", s.get("Id"))
            txt = s.get("Text", s.get("Name", ""))
            if vid is not None:
                status_names[int(vid)] = str(txt)

    strict_orders: Dict[int, Dict[str, Any]] = {}
    car_no_file_orders: Dict[int, Dict[str, Any]] = {}
    by_status_counts: Dict[str, int] = {}

    for st in target_statuses:
        st_label = status_names.get(st, f"Trạng thái {st}")
        prog(f"Đang quét {st_label}...")
        page = 1
        fetched = 0
        total_rec = 1
        while fetched < total_rec and page <= 20:
            payload = kho._base_filter_payload("", status=st, page_size=1000)
            payload["page"] = page
            res = kho._post_json(sess, "/Warehouse/GetAllPackage", payload, timeout=45)
            total_rec = _safe_int(res.get("totalRecord"), 0)
            o_map = {int(o["Id"]): o for o in (res.get("listOAll") or []) if o.get("Id")}
            pkgs = kho._extract_packages_from_all_package(res)
            if not pkgs:
                break
            fetched += len(pkgs)

            for p in pkgs:
                oid = _safe_int(p.get("OrderId"), 0)
                if oid <= 0:
                    continue
                om = o_map.get(oid) or {}
                if not om.get("IsInfoFinish"):
                    continue

                car_id = _safe_int(p.get("CarId"), 0)
                files_id = _safe_int(p.get("FilesId"), 0)
                files_code = str(p.get("FilesCode") or "").strip()
                declar_id = p.get("DeclarId")
                car_code = str(p.get("_car_code") or "").strip()

                if files_id > 0 or files_code or (declar_id is not None and str(declar_id) not in ("", "0")):
                    continue

                is_strict = car_id == 0
                if not is_strict and not include_has_car_no_file:
                    # Keep track of count only
                    car_no_file_orders.setdefault(oid, {"order_id": oid, "order_code": str(p.get("OrderCode") or "")})
                    continue

                bucket = strict_orders if is_strict else car_no_file_orders
                if oid not in bucket:
                    wh_dt = _parse_cms_dt(om.get("WarehouseChinaDate"))
                    bucket[oid] = {
                        "order_id": oid,
                        "order_code": str(p.get("OrderCode") or "").strip(),
                        "customer_id": _safe_int(p.get("CustomerId") or om.get("CustomerId"), 0),
                        "classification": "Chưa có xe & tờ khai" if is_strict else f"Đã xếp xe ({car_code or car_id}) chưa có tờ khai",
                        "is_strict": is_strict,
                        "car_name": car_code,
                        "status": st,
                        "status_name": st_label,
                        "total_item_cms": _safe_int(om.get("TotalItem"), 0),
                        "cskh": str(om.get("CustomerCareFullName") or "").strip(),
                        "cskh_leader": str(om.get("CustomerCareLeaderFullName") or "").strip(),
                        "is_tax_refund": bool(om.get("IsTaxRefund")),
                        "warehouse_cn_date": wh_dt.strftime("%d/%m/%Y") if wh_dt else "",
                        "packages": [],
                        "weight_kg": 0.0,
                        "volume_m3": 0.0,
                    }
                    by_status_counts[st_label] = by_status_counts.get(st_label, 0) + 1
                entry = bucket[oid]
                p_code = str(p.get("Code") or "").strip()
                if p_code and p_code not in entry["packages"]:
                    entry["packages"].append(p_code)
                entry["weight_kg"] += _safe_float(p.get("Weight"), 0.0)
                entry["volume_m3"] += _safe_float(p.get("Volume"), 0.0)

            page += 1
            if total_rec <= len(pkgs):
                break

    target_map: Dict[int, Dict[str, Any]] = dict(strict_orders)
    if include_has_car_no_file:
        for oid, info in car_no_file_orders.items():
            if oid not in target_map:
                target_map[oid] = info

    prog(f"Tìm thấy {len(target_map)} đơn đã chốt thông tin — đang lấy danh mục từng mục hàng...")

    def _fetch_order_products(info: Dict[str, Any]) -> Tuple[int, Optional[Dict[str, Any]]]:
        oid = info["order_id"]
        cid = info["customer_id"]
        gp = kho._post_json(sess, "/orderproduct/GetOrderProduct", {"id": oid, "customerId": cid}, timeout=30)
        return oid, gp

    order_rows: List[Dict[str, Any]] = []
    item_rows: List[Dict[str, Any]] = []

    gp_results: Dict[int, Dict[str, Any]] = {}
    with ThreadPoolExecutor(max_workers=6) as pool:
        futs = [pool.submit(_fetch_order_products, info) for info in target_map.values()]
        for fut in as_completed(futs):
            try:
                oid, gp = fut.result()
                if isinstance(gp, dict):
                    gp_results[oid] = gp
            except Exception:
                continue

    for oid, info in sorted(target_map.items(), key=lambda x: (x[1]["status"], x[1]["order_code"])):
        gp = gp_results.get(oid) or {}
        if gp and not gp.get("isInfoFinish", True):
            continue
        gp_car_id = _safe_int(gp.get("carId"), 0)
        gp_file_code = str(gp.get("fileCode") or "").strip()
        if gp_file_code:
            continue
        if info["is_strict"] and gp_car_id > 0:
            # Skip if order-level GetOrderProduct reports an assigned CarId in strict mode
            continue

        prods = gp.get("listProduct") or []
        missing_hs_ord = 0
        missing_inv_ord = 0
        unchecked_ord = 0

        for idx_p, prod in enumerate(prods, start=1):
            doc_name = _strip_emoji(str(prod.get("DocName") or "").strip())
            exp_name = _strip_emoji(str(prod.get("ExportName") or "").strip())
            inv_name = _strip_emoji(str(prod.get("InvoiceName") or "").strip())
            hs_code = str(prod.get("DocHscode") or "").strip()
            qty = _safe_float(prod.get("DocQuantity"), 0.0)
            unit = str(prod.get("DocUnitPackage") or "").strip()
            price = _safe_float(prod.get("DocPrice") or prod.get("Price"), 0.0)
            brand = _strip_emoji(str(prod.get("Brand") or "").strip())
            model = _strip_emoji(str(prod.get("Model") or "").strip())
            country = str(prod.get("CountryName") or "").strip()
            chk = _safe_int(prod.get("CheckStatus"), 0)

            warnings: List[str] = []
            if not hs_code:
                missing_hs_ord += 1
                warnings.append("Thiếu Mã HS")
            if not doc_name:
                warnings.append("Thiếu Tên Doc")
            if not inv_name:
                missing_inv_ord += 1
                warnings.append("Thiếu Tên Hóa đơn")
            if chk == 0:
                unchecked_ord += 1

            item_rows.append(
                {
                    "product_id": _safe_int(prod.get("Id"), 0),
                    "order_id": oid,
                    "order_code": info["order_code"],
                    "cms_link": f"https://cms.erktransport.com/order/orderdetail/{oid}",
                    "status_name": info["status_name"],
                    "classification": info["classification"],
                    "packages": ", ".join(info["packages"]),
                    "cskh": info["cskh"],
                    "cskh_leader": info["cskh_leader"],
                    "is_tax_refund": info["is_tax_refund"],
                    "item_no": idx_p,
                    "doc_name": doc_name,
                    "export_name": exp_name,
                    "invoice_name": inv_name,
                    "doc_hscode": hs_code,
                    "qty": qty,
                    "unit": unit,
                    "doc_price": price,
                    "brand": brand,
                    "model": model,
                    "country": country,
                    "country_code": str(prod.get("CountryCode") or "").strip(),
                    "check_status": chk,
                    "warnings": ", ".join(warnings) if warnings else "Đủ cơ bản",
                }
            )

        order_rows.append(
            {
                "order_id": oid,
                "order_code": info["order_code"],
                "cms_link": f"https://cms.erktransport.com/order/orderdetail/{oid}",
                "status_name": info["status_name"],
                "classification": info["classification"],
                "warehouse_cn_date": info["warehouse_cn_date"],
                "packages": ", ".join(info["packages"]),
                "package_count": len(info["packages"]),
                "weight_kg": round(info["weight_kg"], 2),
                "volume_m3": round(info["volume_m3"], 3),
                "total_item": len(prods) or info["total_item_cms"],
                "missing_hs_count": missing_hs_ord,
                "missing_inv_count": missing_inv_ord,
                "cskh": info["cskh"],
                "cskh_leader": info["cskh_leader"],
                "is_tax_refund": info["is_tax_refund"],
            }
        )

    EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
    today_iso = datetime.now(VN_TZ).strftime("%Y-%m-%d")
    csv_name = f"Pre_Doc_Check_{today_iso}.csv"
    csv_path = EXPORTS_DIR / csv_name
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "STT", "Ma_Don", "Link_CMS", "Trang_Thai_Kho", "Phan_Loai", "Kien_Hang",
            "CSKH", "Truong_Nhom_CSKH", "Hoan_Thue_TQ", "Muc_So",
            "Ten_Hang_Doc", "Ten_Xuat_Khau", "Ten_Hoa_Don", "Ma_HS_Doc",
            "So_Luong", "DVT", "Don_Gia_Doc", "Thuong_Hieu", "Model", "Xuat_Xu",
            "CheckStatus", "Canh_Bao_Doc",
        ])
        for idx, it in enumerate(item_rows, start=1):
            w.writerow([
                idx, it["order_code"], it["cms_link"], it["status_name"], it["classification"],
                it["packages"], it["cskh"], it["cskh_leader"], "Co" if it["is_tax_refund"] else "Khong",
                it["item_no"], it["doc_name"], it["export_name"], it["invoice_name"], it["doc_hscode"],
                it["qty"], it["unit"], it["doc_price"], it["brand"], it["model"], it["country"],
                it["check_status"], it["warnings"],
            ])

    missing_hs_total = sum(1 for x in item_rows if not x["doc_hscode"])
    total_pkgs = sum(o["package_count"] for o in order_rows)
    summary = (
        f"Pre-Doc Check CMS ({scope_clean}): {len(order_rows)} đơn đã chốt thông tin chưa vào tờ khai/lô/xe | "
        f"{len(item_rows)} mục hàng | {missing_hs_total} mục thiếu Mã HS | {total_pkgs} kiện kho TQ"
    )
    return {
        "scope": scope_clean,
        "include_has_car_no_file": include_has_car_no_file,
        "orders_count": len(order_rows),
        "items_count": len(item_rows),
        "missing_hs_count": missing_hs_total,
        "packages_count": total_pkgs,
        "car_no_file_orders_count": len(car_no_file_orders),
        "by_status": by_status_counts,
        "orders": order_rows,
        "items": item_rows[:300],
        "csv_file": csv_name,
        "summary": summary,
    }


def update_predoc_item(
    product_id: int,
    order_id: int = 0,
    order_code: str = "",
    updates: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Update Doc fields for a single CMS order item (/orderproduct/Update*) directly."""
    pid = _safe_int(product_id, 0)
    if pid <= 0:
        raise ValueError("Mã mục hàng (product_id) không hợp lệ.")
    if not isinstance(updates, dict) or not updates:
        raise ValueError("Không có trường dữ liệu nào cần cập nhật.")

    endpoint_map = {
        "doc_name": ("/orderproduct/UpdateDocName", "Tên hàng Doc"),
        "doc_hscode": ("/orderproduct/UpdateDOCHSCODE", "Mã HS Doc"),
        "doc_unit_package": ("/orderproduct/UpdateDoCUnitPackage", "Đơn vị tính"),
        "country_code": ("/orderproduct/UpdateCountryCode", "Mã nước"),
    }

    to_apply: List[Tuple[str, str, str, str]] = []
    for k, val in updates.items():
        if k not in endpoint_map:
            continue
        ep, label = endpoint_map[k]
        to_apply.append((k, ep, label, _strip_emoji(str(val or "").strip())))

    if not to_apply:
        raise ValueError("Không có trường hợp lệ được gửi lên CMS.")

    kho = cms_svc.get_kho_client()
    sess = kho.build_http_session()

    results: Dict[str, Any] = {}
    errors: List[str] = []
    for field_key, ep, label, clean_val in to_apply:
        resp = kho._post_json(sess, ep, {"pk": pid, "value": clean_val}, timeout=25)
        results[field_key] = resp
        if isinstance(resp, dict):
            code = resp.get("Code", resp.get("code"))
            if code is not None and _safe_int(code, 0) <= 0:
                msg = resp.get("Text") or resp.get("text") or f"CMS trả code={code}"
                errors.append(f"{label}: {msg}")

    if errors:
        raise RuntimeError("Cập nhật CMS không thành công: " + "; ".join(errors))

    changed_labels = [lbl for _, _, lbl, _ in to_apply]
    summary = f"Đã cập nhật CMS cho đơn {order_code or order_id} (ID mục hàng {pid}): {', '.join(changed_labels)}"
    return {
        "ok": True,
        "product_id": pid,
        "order_id": order_id,
        "order_code": order_code,
        "updated_fields": {k: v for k, _, _, v in to_apply},
        "cms_responses": results,
        "summary": summary,
    }
