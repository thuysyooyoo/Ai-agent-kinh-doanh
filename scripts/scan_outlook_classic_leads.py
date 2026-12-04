"""Fast local Outlook Classic (MAPI/COM) inbox scanner for Eureka Logistics potential leads.

Uses Folder.GetTable for Pass 1 filtering across tens of thousands of emails without
altering UnRead status, then inspects only single-email candidates via GetItemFromID.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import winreg
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

# MAPI proptags used in Folder.GetTable
PR_SENDER_EMAIL_ADDRESS = "http://schemas.microsoft.com/mapi/proptag/0x0C1F001F"
PR_SENDER_SMTP_ADDRESS = "http://schemas.microsoft.com/mapi/proptag/0x5D01001F"
PR_CONVERSATION_INDEX = "http://schemas.microsoft.com/mapi/proptag/0x00710102"

REPLY_PREFIX_RE = re.compile(
    r"^\s*(re|trả lời|tra loi|aw|sv|r|回复|答复)\s*[:：]",
    re.IGNORECASE,
)
WHITESPACE_RE = re.compile(r"\s+")

INTERNAL_DOMAINS = ("@erktransport.com", "erktransport.com")
INTERNAL_SENDERS = ("sharepoint", "microsoft teams", "onedrive")

SYSTEM_EMAIL_HINTS = (
    "noreply",
    "no-reply",
    "donotreply",
    "do-not-reply",
    "mailer-daemon",
    "postmaster",
    "notification",
    "notifications",
    "automated",
    "alert@",
    "system@",
    "nqi@nbc.gov.vn",
    "microsoftonline",
    "accountprotection",
    "bounce@",
)
SYSTEM_SUBJECT_HINTS = (
    "otp",
    "verification code",
    "mã xác nhận",
    "xác thực",
    "hóa đơn điện tử",
    "e-invoice",
    "thông báo ghi nhận hồ sơ",
    "biên lai",
    "sao kê",
    "password reset",
    "đặt lại mật khẩu",
    "security alert",
    "undeliverable",
    "mail delivery failed",
)

SAAS_SOFTWARE_HINTS = (
    "zps bot",
    "chatbot",
    "trả lời khách 24/7",
    "phần mềm",
    "software",
    "saas",
    "crm",
    "erp",
    "seo",
    "google ads",
    "facebook ads",
    "tiktok ads",
    "digital marketing",
    "email marketing",
    "hosting",
    "tên miền",
    "domain",
    "thiết kế website",
    "cloud server",
    "ai agent",
    "automation tool",
    "unsubscribe",
)

CN_VN_ROUTE_HINTS = (
    "china to vietnam",
    "tq-vn",
    "tq - vn",
    "trung quoc - viet nam",
    "trung quốc - việt nam",
    "winstar",
    "wsd-kali",
    "wsdlogistics",
    "quanterm",
    "worldtrans",
    "tungcao",
    "unstuffing container",
    "arrival notice",
    "debit note",
    "delivery order",
    "notice of arrival",
    "booking confirmation",
    "cnee:",
)
CN_PORTS = (
    "ningbo",
    "shanghai",
    "shenzhen",
    "nansha",
    "guangzhou",
    "yiwu",
    "qingdao",
    "xiamen",
    "shekou",
    "yantian",
    "tianjin",
    "dalian",
    "pingxiang",
    "dongxing",
    "szx",
    "pvg",
    "can",
)
VN_PORTS = (
    "vietnam",
    "viet nam",
    "việt nam",
    "haiphong",
    "hai phong",
    "hải phòng",
    "ho chi minh",
    "hcm",
    "hph",
    "sgn",
    "han",
    "hanoi",
    "hà nội",
    "cat lai",
    "cát lái",
    "da nang",
    "dad",
)

QUOTE_CONSULT_HINTS = (
    "báo giá",
    "xin giá",
    "tư vấn",
    "thủ tục hải quan",
    "ủy thác",
    "nhập khẩu",
    "xuất khẩu",
    "mã hs",
    "hs code",
    "hợp quy",
    "công bố",
    "kiểm tra chuyên ngành",
    "epr",
    "vận chuyển hàng",
    "gửi hàng",
    "cước vận chuyển",
    "quotation",
    "quote",
    "rfq",
    "inquiry",
    "enquiry",
    "shipping rate",
    "freight rate",
    "customs clearance",
)

EVENT_SPONSOR_HINTS = (
    "tài trợ",
    "sponsor",
    "sponsorship",
    "thương hiệu",
    "giải thưởng",
    "award",
    "hội thảo",
    "triển lãm",
    "exhibition",
    "expo",
    "summit",
    "conference",
    "diễn giả",
    "speaker",
    "lễ công bố",
    "truyền hình",
    "htv",
    "vtv",
    "gala",
    "sự kiện",
)

PARTNERSHIP_HINTS = (
    "hợp tác",
    "partnership",
    "collaboration",
    "cooperate",
    "cooperation",
    "đại lý",
    "agent",
    "agency",
    "network",
    "membership",
    "alliance",
    "joint venture",
    "phân phối",
    "distributor",
    "b2b",
)

INTL_LOGISTICS_HINTS = (
    "freight",
    "forwarder",
    "forwarding",
    "logistics",
    "nvocc",
    "shipping",
    "cargo",
    "sea freight",
    "air freight",
    "lcl",
    "fcl",
    "mc#",
    "usdot",
    "scac",
    "fmc",
    "wca",
)

NON_CN_MARKETS = (
    "usa",
    "u.s.",
    "united states",
    "america",
    "canada",
    "europe",
    "eu",
    "germany",
    "uk",
    "france",
    "italy",
    "spain",
    "netherlands",
    "rotterdam",
    "japan",
    "korea",
    "busan",
    "india",
    "australia",
    "dubai",
    "uae",
    "middle east",
    "asean",
    "singapore",
    "thailand",
    "malaysia",
    "indonesia",
    "philippines",
    "global",
    "worldwide",
)

PHYSICAL_SUPPLIER_HINTS = (
    "manufacturer",
    "factory",
    "supplier",
    "wholesale",
    "moq",
    "fob",
    "exw",
    "cif",
    "catalogue",
    "catalog",
    "product list",
    "price list",
    "nhà máy",
    "nhà sản xuất",
    "nhà cung cấp",
    "chào giá sản phẩm",
    "bảng giá sỉ",
    "hàng mẫu",
    "sample",
    "spec",
    "specification",
    "packaging",
    "oem",
    "odm",
)


def has_outlook_profile() -> bool:
    """Return True if Outlook Classic has at least one Windows registry profile."""
    for version in ("16.0", "15.0"):
        reg_path = rf"Software\Microsoft\Office\{version}\Outlook\Profiles"
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, reg_path) as key:
                subkey_count, _, _ = winreg.QueryInfoKey(key)
                if subkey_count > 0:
                    return True
        except FileNotFoundError:
            continue
    return False


def _clean_text(text: str, limit: int = 400) -> str:
    cleaned = WHITESPACE_RE.sub(" ", (text or "")).strip()
    if len(cleaned) <= limit:
        return cleaned
    return cleaned[: limit - 3].rstrip() + "..."


def _to_local_naive(dt_val: Any) -> datetime | None:
    if dt_val is None:
        return None
    if isinstance(dt_val, datetime):
        # pywin32 returns Outlook ReceivedTime in local wall-clock time tagged with a dummy GMT tzinfo.
        return datetime(
            dt_val.year,
            dt_val.month,
            dt_val.day,
            dt_val.hour,
            dt_val.minute,
            dt_val.second,
        )
    return None


def _format_dt(dt_val: datetime | None) -> str:
    if dt_val is None:
        return ""
    return dt_val.strftime("%d/%m/%Y %H:%M")


def _conv_index_len_bytes(val: Any) -> int:
    if val is None:
        return 0
    if isinstance(val, (bytes, bytearray, memoryview)):
        return len(val)
    if isinstance(val, str):
        s = val.strip()
        return len(s) // 2 if len(s) % 2 == 0 else len(s)
    return 0


def _resolve_inbox(namespace: Any, target_account: str) -> tuple[Any, Any, str]:
    """Find matching Outlook store/Inbox for target_account or fall back to default."""
    target_lower = target_account.strip().lower()
    try:
        for store in namespace.Stores:
            display = str(getattr(store, "DisplayName", "") or "")
            if target_lower and target_lower in display.lower():
                root = store.GetRootFolder()
                for sub in root.Folders:
                    if sub.Name.lower() in ("inbox", "hộp thư đến"):
                        return store, sub, display
                return store, store.GetDefaultFolder(6), display
    except Exception:
        pass

    inbox = namespace.GetDefaultFolder(6)
    account_name = target_account
    try:
        for acc in namespace.Accounts:
            smtp = str(getattr(acc, "SmtpAddress", "") or "")
            if target_lower and target_lower == smtp.lower():
                account_name = smtp
                break
            account_name = smtp or str(getattr(acc, "DisplayName", account_name))
    except Exception:
        pass
    return None, inbox, account_name


def _resolve_sent_folder(namespace: Any, store: Any) -> Any | None:
    try:
        if store is not None:
            return store.GetDefaultFolder(5)
        return namespace.GetDefaultFolder(5)
    except Exception:
        return None


def _fetch_table_rows(folder: Any, include_full_cols: bool = True) -> list[dict[str, Any]]:
    """Read folder metadata rapidly using MAPI Folder.GetTable (never flips UnRead)."""
    table = folder.GetTable()
    try:
        table.Columns.RemoveAll()
    except Exception:
        pass

    wanted_cols = ["EntryID", "ConversationID", "MessageClass"]
    if include_full_cols:
        wanted_cols.extend(
            [
                "Subject",
                "SenderName",
                "ReceivedTime",
                "UnRead",
                PR_SENDER_EMAIL_ADDRESS,
                PR_SENDER_SMTP_ADDRESS,
                PR_CONVERSATION_INDEX,
            ]
        )

    added_cols: list[str] = []
    for col in wanted_cols:
        try:
            table.Columns.Add(col)
            added_cols.append(col)
        except Exception:
            pass

    rows: list[dict[str, Any]] = []
    while not table.EndOfTable:
        batch = table.GetArray(500)
        for raw in batch:
            item: dict[str, Any] = {}
            for idx, col_name in enumerate(added_cols):
                if idx < len(raw):
                    item[col_name] = raw[idx]
            rows.append(item)
    return rows


def _contains_any(haystack: str, keywords: tuple[str, ...]) -> bool:
    return any(kw in haystack for kw in keywords)


def _is_cn_vn_route(text_lower: str) -> bool:
    if _contains_any(text_lower, CN_VN_ROUTE_HINTS):
        return True
    has_cn = any(re.search(rf"\b{re.escape(p)}\b", text_lower) for p in CN_PORTS)
    has_vn = any(re.search(rf"\b{re.escape(p)}\b", text_lower) for p in VN_PORTS)
    return has_cn and has_vn


def _pass1_exclude_reason(
    row: dict[str, Any],
    conv_counts: Counter[str],
) -> str | None:
    msg_class = str(row.get("MessageClass") or "")
    if msg_class and not msg_class.startswith("IPM.Note"):
        return f"Không phải thư thường ({msg_class})"

    subject = str(row.get("Subject") or "")
    sender_name = str(row.get("SenderName") or "")
    sender_email = str(
        row.get(PR_SENDER_SMTP_ADDRESS) or row.get(PR_SENDER_EMAIL_ADDRESS) or ""
    )
    conv_id = str(row.get("ConversationID") or "")
    conv_idx_len = _conv_index_len_bytes(row.get(PR_CONVERSATION_INDEX))

    if conv_id and conv_counts.get(conv_id, 0) >= 2:
        return "Hội thoại nhiều phiên"
    if REPLY_PREFIX_RE.match(subject):
        return "Hội thoại nhiều phiên (tiêu đề Re:/Trả lời:)"
    if conv_idx_len > 22:
        return "Hội thoại nhiều phiên (ConversationIndex > 22B)"

    combined_header = f"{sender_name} {sender_email} {subject}".lower()
    if _contains_any(sender_email.lower(), INTERNAL_DOMAINS) or _contains_any(
        sender_name.lower(), INTERNAL_SENDERS
    ):
        return "Nội bộ Eureka"
    if _contains_any(sender_email.lower(), SYSTEM_EMAIL_HINTS) or _contains_any(
        subject.lower(), SYSTEM_SUBJECT_HINTS
    ):
        return "Thông báo hệ thống / tự động"
    if _contains_any(combined_header, SAAS_SOFTWARE_HINTS):
        return "Quảng cáo phần mềm / SaaS"
    if _is_cn_vn_route(combined_header):
        return "Trùng tuyến TQ–VN hoặc thông báo lô hàng"

    return None


def _resolve_smtp_from_item(mail_item: Any, fallback_email: str) -> str:
    try:
        email_type = str(getattr(mail_item, "SenderEmailType", "") or "")
        raw_addr = str(getattr(mail_item, "SenderEmailAddress", "") or "")
        if email_type.upper() == "EX":
            sender = getattr(mail_item, "Sender", None)
            if sender is not None:
                ex_user = sender.GetExchangeUser()
                if ex_user is not None and ex_user.PrimarySmtpAddress:
                    return str(ex_user.PrimarySmtpAddress)
        if "@" in raw_addr:
            return raw_addr
    except Exception:
        pass
    return fallback_email


def _classify_candidate(
    subject: str,
    sender_name: str,
    sender_email: str,
    body_text: str,
) -> tuple[str, str, str] | None:
    """Return (category, priority, action) or None if excluded after reading full body."""
    subject_l = subject.lower()
    email_l = sender_email.lower()
    body_l = body_text[:4000].lower()
    full_l = f"{sender_name.lower()} {email_l} {subject_l} {body_l}"

    if _contains_any(email_l, INTERNAL_DOMAINS):
        return None
    if _contains_any(email_l, SYSTEM_EMAIL_HINTS) or _contains_any(subject_l, SYSTEM_SUBJECT_HINTS):
        return None
    if _contains_any(full_l, SAAS_SOFTWARE_HINTS):
        return None
    if _is_cn_vn_route(full_l):
        return None

    # 1. Khách hỏi báo giá / nhờ tư vấn
    if _contains_any(subject_l + " " + body_l, QUOTE_CONSULT_HINTS) and not _contains_any(
        full_l, INTL_LOGISTICS_HINTS
    ):
        return (
            "Khách hỏi báo giá / nhờ tư vấn",
            "Cao",
            "Kiểm tra nhu cầu hàng hóa/tuyến/hải quan và phản hồi tư vấn hoặc lập báo giá ngay.",
        )

    # 2. Lời mời tài trợ / sự kiện đặc biệt
    if _contains_any(subject_l + " " + body_l, EVENT_SPONSOR_HINTS):
        return (
            "Lời mời tài trợ / sự kiện đặc biệt",
            "Trung bình",
            "Xác minh đơn vị tổ chức, địa chỉ email gửi thật và chi phí/quyền lợi tham gia trước khi phản hồi.",
        )

    # 3. Đối tác vận chuyển quốc tế (không trùng tuyến TQ–VN)
    if _contains_any(full_l, INTL_LOGISTICS_HINTS) and _contains_any(full_l, NON_CN_MARKETS):
        return (
            "Đối tác vận chuyển quốc tế (không trùng tuyến TQ–VN)",
            "Cao",
            "Kiểm tra hồ sơ pháp lý đối tác và tuyến dịch vụ ngoài TQ–VN để lưu danh bạ mở rộng mạng lưới.",
        )

    # 4. NCC chào giá sản phẩm vật lý kinh doanh
    if _contains_any(full_l, PHYSICAL_SUPPLIER_HINTS):
        return (
            "NCC chào giá sản phẩm vật lý kinh doanh",
            "Trung bình",
            "Rà soát danh mục sản phẩm vật lý, MOQ và báo giá FOB/EXW xem có phù hợp nguồn hàng kinh doanh.",
        )

    # 5. Đề xuất hợp tác kinh doanh (hoặc hỏi báo giá chung còn lại)
    if _contains_any(subject_l + " " + body_l, PARTNERSHIP_HINTS):
        return (
            "Đề xuất hợp tác kinh doanh",
            "Trung bình",
            "Xem chi tiết mô hình hợp tác, uy tín đối tác và điều kiện đi kèm trước khi trao đổi thêm.",
        )

    if _contains_any(subject_l + " " + body_l, QUOTE_CONSULT_HINTS):
        return (
            "Khách hỏi báo giá / nhờ tư vấn",
            "Cao",
            "Kiểm tra chi tiết email để xác nhận yêu cầu báo giá/tư vấn và phản hồi sớm.",
        )

    return None


def scan_inbox(
    account: str,
    mode: str,
    days: int,
    batch_label: str,
) -> dict[str, Any]:
    if not has_outlook_profile():
        print(
            "OUTLOOK_NOT_CONFIGURED: Chưa có tài khoản/profile nào được đăng nhập trong Outlook Classic trên máy.",
            file=sys.stderr,
        )
        raise SystemExit(3)

    import win32com.client  # noqa: PLC0415

    outlook = win32com.client.Dispatch("Outlook.Application")
    namespace = outlook.GetNamespace("MAPI")
    store, inbox, resolved_account = _resolve_inbox(namespace, account)

    if mode == "check":
        total_items = int(inbox.Items.Count)
        newest_str = ""
        oldest_str = ""
        if total_items > 0:
            items = inbox.Items
            items.Sort("[ReceivedTime]", True)
            newest_str = _format_dt(_to_local_naive(getattr(items.GetFirst(), "ReceivedTime", None)))
            oldest_str = _format_dt(_to_local_naive(getattr(items.GetLast(), "ReceivedTime", None)))
        return {
            "status": "OUTLOOK_READY",
            "account": resolved_account,
            "inbox_name": str(inbox.Name),
            "total_items": total_items,
            "newest_received": newest_str,
            "oldest_received": oldest_str,
        }

    now_local = datetime.now()
    cutoff = now_local - timedelta(days=days) if mode == "weekly" else None

    inbox_rows = _fetch_table_rows(inbox, include_full_cols=True)
    conv_counts: Counter[str] = Counter()
    for row in inbox_rows:
        cid = str(row.get("ConversationID") or "")
        if cid:
            conv_counts[cid] += 1

    sent_folder = _resolve_sent_folder(namespace, store)
    if sent_folder is not None:
        try:
            for srow in _fetch_table_rows(sent_folder, include_full_cols=False):
                cid = str(srow.get("ConversationID") or "")
                if cid:
                    conv_counts[cid] += 1
        except Exception:
            pass

    total_in_window = 0
    multi_turn_excluded = 0
    single_excluded = 0
    candidate_rows: list[tuple[datetime, dict[str, Any]]] = []

    for row in inbox_rows:
        rec_dt = _to_local_naive(row.get("ReceivedTime"))
        if cutoff is not None and (rec_dt is None or rec_dt < cutoff):
            continue
        total_in_window += 1
        excl = _pass1_exclude_reason(row, conv_counts)
        if excl is not None:
            if excl.startswith("Hội thoại nhiều phiên"):
                multi_turn_excluded += 1
            else:
                single_excluded += 1
            continue
        candidate_rows.append((rec_dt or datetime.min, row))

    # Sort newest first before inspecting COM items
    candidate_rows.sort(key=lambda pair: pair[0], reverse=True)

    potential_leads: list[dict[str, Any]] = []
    category_counts = {
        "Khách hỏi báo giá / nhờ tư vấn": 0,
        "Lời mời tài trợ / sự kiện đặc biệt": 0,
        "Đề xuất hợp tác kinh doanh": 0,
        "NCC chào giá sản phẩm vật lý kinh doanh": 0,
        "Đối tác vận chuyển quốc tế (không trùng tuyến TQ–VN)": 0,
    }

    for rec_dt, row in candidate_rows:
        entry_id = str(row.get("EntryID") or "")
        if not entry_id:
            continue
        try:
            mail_item = namespace.GetItemFromID(entry_id)
        except Exception:
            continue

        subject = str(getattr(mail_item, "Subject", "") or row.get("Subject") or "")
        sender_name = str(getattr(mail_item, "SenderName", "") or row.get("SenderName") or "")
        fallback_email = str(
            row.get(PR_SENDER_SMTP_ADDRESS) or row.get(PR_SENDER_EMAIL_ADDRESS) or ""
        )
        sender_email = _resolve_smtp_from_item(mail_item, fallback_email)
        body_text = str(getattr(mail_item, "Body", "") or "")
        unread = bool(row.get("UnRead", getattr(mail_item, "UnRead", False)))

        classified = _classify_candidate(subject, sender_name, sender_email, body_text)
        if classified is None:
            single_excluded += 1
            continue

        category, priority, action = classified
        category_counts[category] += 1
        potential_leads.append(
            {
                "batch": batch_label,
                "priority": priority,
                "category": category,
                "received_time": _format_dt(rec_dt),
                "original_status": "Chưa đọc" if unread else "Đã đọc",
                "tab": str(inbox.Name),
                "sender_name": sender_name,
                "sender_email": sender_email,
                "subject": subject,
                "summary": _clean_text(body_text, limit=380),
                "action": action,
                "body_preview": _clean_text(body_text, limit=1200),
            }
        )

    window_label = (
        "Toàn bộ hộp thư đến (Inbox)"
        if mode == "all"
        else f"{_format_dt(cutoff)} - {_format_dt(now_local)} ({days} ngày gần nhất)"
    )

    return {
        "metadata": {
            "account": resolved_account,
            "scan_time": _format_dt(now_local) + " (GMT+7)",
            "scan_window": window_label,
            "batch_label": batch_label,
            "tabs_checked": f"Outlook Classic - {inbox.Name} (COM MAPI)",
            "total_24h": total_in_window,
            "multi_turn_excluded_count": multi_turn_excluded,
            "single_excluded_count": single_excluded,
            "potential_leads_count": len(potential_leads),
            "category_counts": category_counts,
            "technical_notes": [
                "Quét trực tiếp qua Outlook Classic MAPI COM (Folder.GetTable + GetItemFromID), không làm thay đổi trạng thái Đã đọc / Chưa đọc của email.",
                "Đã loại trừ các cuộc hội thoại nhiều phiên (theo ConversationID toàn Inbox + Sent Items, tiền tố Re:/Trả lời: và ConversationIndex), nội bộ Eureka, thông báo tự động, quảng cáo phần mềm/SaaS và tuyến trùng Trung Quốc – Việt Nam.",
            ],
        },
        "potential_leads": potential_leads,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Scan Outlook Classic inbox for potential business leads.")
    parser.add_argument("--account", default="thuyn@erktransport.com", help="Target Outlook account email")
    parser.add_argument(
        "--mode",
        choices=("check", "all", "weekly"),
        default="weekly",
        help="check: verify profile; all: scan entire inbox; weekly: scan last N days",
    )
    parser.add_argument("--days", type=int, default=7, help="Lookback window in days for weekly mode")
    parser.add_argument("--output-json", help="Output JSON path (for all/weekly mode)")
    parser.add_argument("--batch-label", default="", help="Custom batch label for Excel report")
    args = parser.parse_args()

    today_str = datetime.now().strftime("%d/%m/%Y")
    batch_label = args.batch_label or (
        f"Quét toàn bộ {today_str}" if args.mode == "all" else f"Tuần {today_str}"
    )

    result = scan_inbox(
        account=args.account,
        mode=args.mode,
        days=args.days,
        batch_label=batch_label,
    )

    if args.mode == "check":
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return

    if not args.output_json:
        raise SystemExit("--output-json is required when --mode is 'all' or 'weekly'.")

    out_path = Path(args.output_json)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        f"Scan completed ({args.mode}): {result['metadata']['total_24h']} emails scanned -> "
        f"{result['metadata']['potential_leads_count']} potential leads saved to {out_path}"
    )


if __name__ == "__main__":
    main()
