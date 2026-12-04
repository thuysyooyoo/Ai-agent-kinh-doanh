"""Export Outlook potential leads scan results into a single fixed 2-sheet Excel workbook."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

DEFAULT_OUTPUT = Path(r"d:\AI AGENT THUY\AI agent Kinh doanh\reports\BAO_CAO_MAIL_TIEM_NANG_OUTLOOK.xlsx")

HEADER_FILL = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
SECTION_FILL = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
NOTE_FILL = PatternFill(start_color="FFF2CC", end_color="FFF2CC", fill_type="solid")
ZEBRA_FILL = PatternFill(start_color="F9FAFC", end_color="F9FAFC", fill_type="solid")

PRIORITY_STYLES = {
    "Cao": (
        PatternFill(start_color="FCE4D6", end_color="FCE4D6", fill_type="solid"),
        Font(name="Calibri", size=11, bold=True, color="C00000"),
    ),
    "Trung bình": (
        PatternFill(start_color="FFF2CC", end_color="FFF2CC", fill_type="solid"),
        Font(name="Calibri", size=11, bold=True, color="806000"),
    ),
    "Thấp": (
        PatternFill(start_color="EDEDED", end_color="EDEDED", fill_type="solid"),
        Font(name="Calibri", size=11, bold=True, color="595959"),
    ),
}

THIN_SIDE = Side(border_style="thin", color="D9D9D9")
CELL_BORDER = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=THIN_SIDE)
HEADER_FONT = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
TITLE_FONT = Font(name="Calibri", size=14, bold=True, color="1F4E78")
SECTION_FONT = Font(name="Calibri", size=11, bold=True, color="1F4E78")
BODY_FONT = Font(name="Calibri", size=11, color="1F1F1F")
BOLD_FONT = Font(name="Calibri", size=11, bold=True, color="1F1F1F")

DEFAULT_CATEGORIES = [
    "Khách hỏi báo giá / nhờ tư vấn",
    "Lời mời tài trợ / sự kiện đặc biệt",
    "Đề xuất hợp tác kinh doanh",
    "NCC chào giá sản phẩm vật lý kinh doanh",
    "Đối tác vận chuyển quốc tế (không trùng tuyến TQ–VN)",
]


def _style_table_header(ws: Any, headers: list[str], row_idx: int = 1) -> None:
    ws.row_dimensions[row_idx].height = 28
    for col_idx, text in enumerate(headers, start=1):
        cell = ws.cell(row=row_idx, column=col_idx, value=text)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = CELL_BORDER


def _apply_column_widths(ws: Any, widths: dict[int, float]) -> None:
    for col_idx, width in widths.items():
        ws.column_dimensions[get_column_letter(col_idx)].width = width


def _estimate_row_height(values: list[Any], widths: dict[int, float], min_height: int = 24) -> float:
    max_lines = 1
    for idx, val in enumerate(values, start=1):
        text = str(val or "")
        col_w = max(widths.get(idx, 18) - 3, 10)
        lines = 0
        for paragraph in text.splitlines() or [""]:
            lines += max(1, (len(paragraph) + int(col_w) - 1) // int(col_w))
        max_lines = max(max_lines, lines)
    return max(min_height, max_lines * 16 + 8)


def _norm_key(item: dict[str, Any]) -> tuple[str, str, str]:
    return (
        str(item.get("sender_name") or "").strip().lower(),
        str(item.get("subject") or "").strip().lower(),
        str(item.get("received_time") or "").strip().lower(),
    )


def _read_existing_leads(output_xlsx: Path) -> list[dict[str, Any]]:
    """Read existing leads from Mail_Tiem_Nang sheet (supports 11-col legacy and 12-col format)."""
    if not output_xlsx.exists():
        return []
    try:
        wb = load_workbook(output_xlsx, read_only=True, data_only=True)
    except PermissionError:
        print(
            f"FILE_LOCKED: File '{output_xlsx}' đang mở trong Excel. "
            "Vui lòng tắt file Excel rồi chạy lại để cập nhật.",
            file=sys.stderr,
        )
        raise SystemExit(2)

    if "Mail_Tiem_Nang" not in wb.sheetnames:
        wb.close()
        return []

    ws = wb["Mail_Tiem_Nang"]
    rows = list(ws.iter_rows(values_only=True))
    wb.close()
    if len(rows) < 2:
        return []

    headers = [str(h or "").strip() for h in rows[0]]
    has_batch_col = "Đợt quét" in headers

    existing: list[dict[str, Any]] = []
    for row in rows[1:]:
        if not any(row):
            continue
        if has_batch_col:
            existing.append(
                {
                    "batch": str(row[1] or ""),
                    "priority": str(row[2] or ""),
                    "category": str(row[3] or ""),
                    "received_time": str(row[4] or ""),
                    "original_status": str(row[5] or ""),
                    "tab": str(row[6] or ""),
                    "sender_name": str(row[7] or ""),
                    "sender_email": str(row[8] or ""),
                    "subject": str(row[9] or ""),
                    "summary": str(row[10] or ""),
                    "action": str(row[11] or "") if len(row) > 11 else "",
                }
            )
        else:
            existing.append(
                {
                    "batch": "Đợt trước",
                    "priority": str(row[1] or ""),
                    "category": str(row[2] or ""),
                    "received_time": str(row[3] or ""),
                    "original_status": str(row[4] or ""),
                    "tab": str(row[5] or ""),
                    "sender_name": str(row[6] or ""),
                    "sender_email": str(row[7] or ""),
                    "subject": str(row[8] or ""),
                    "summary": str(row[9] or ""),
                    "action": str(row[10] or "") if len(row) > 10 else "",
                }
            )
    return existing


def _merge_leads(
    new_leads: list[dict[str, Any]],
    existing_leads: list[dict[str, Any]],
    default_batch: str,
) -> tuple[list[dict[str, Any]], int]:
    """Prepend new_leads before existing_leads, deduplicating by (sender, subject, received_time)."""
    merged: list[dict[str, Any]] = []
    seen: set[tuple[str, str, str]] = set()
    added_new_count = 0

    for item in new_leads:
        copy_item = dict(item)
        if not copy_item.get("batch"):
            copy_item["batch"] = default_batch
        k = _norm_key(copy_item)
        if k not in seen:
            seen.add(k)
            merged.append(copy_item)
            added_new_count += 1

    for item in existing_leads:
        copy_item = dict(item)
        if not copy_item.get("batch"):
            copy_item["batch"] = "Đợt trước"
        k = _norm_key(copy_item)
        if k not in seen:
            seen.add(k)
            merged.append(copy_item)

    return merged, added_new_count


def _build_summary_sheet(
    wb: Workbook,
    data: dict[str, Any],
    merged_leads: list[dict[str, Any]],
    is_merged: bool,
    added_new_count: int,
) -> None:
    ws = wb.active
    ws.title = "Tong_Quan"
    ws.views.sheetView[0].showGridLines = True

    meta = data.get("metadata", {})
    ws["A1"] = "BÁO CÁO LỌC MAIL TIỀM NĂNG OUTLOOK - EUREKA LOGISTICS"
    ws["A1"].font = TITLE_FONT
    ws.merge_cells("A1:D1")
    ws.row_dimensions[1].height = 30

    latest_count = len(data.get("potential_leads", []))
    info_rows: list[tuple[str, Any]] = [
        ("Tài khoản hộp thư", meta.get("account", "")),
        ("Thời điểm quét mới nhất", meta.get("scan_time", "")),
        ("Phạm vi đợt quét mới nhất", meta.get("scan_window", "")),
        ("Nguồn / Thư mục kiểm tra", meta.get("tabs_checked", "")),
        ("Tổng số email trong phạm vi quét mới nhất", meta.get("total_24h", 0)),
        ("Số hội thoại nhiều phiên đã bỏ qua", meta.get("multi_turn_excluded_count", 0)),
        ("Số mail đơn lẻ đã loại trừ", meta.get("single_excluded_count", 0)),
        ("Mail tiềm năng tìm thấy ở đợt quét mới nhất", latest_count),
    ]
    if is_merged:
        info_rows.append(("Mail tiềm năng mới thêm vào file (không trùng)", added_new_count))
        info_rows.append(("Tổng tích lũy trong file báo cáo", len(merged_leads)))

    row_cursor = 3
    ws.cell(row=row_cursor, column=1, value="Thông số phiên quét").font = SECTION_FONT
    ws.cell(row=row_cursor, column=2, value="Giá trị").font = SECTION_FONT
    for col in (1, 2):
        c = ws.cell(row=row_cursor, column=col)
        c.fill = SECTION_FILL
        c.border = CELL_BORDER
        c.alignment = Alignment(vertical="center")
    ws.row_dimensions[row_cursor].height = 24
    row_cursor += 1

    for label, val in info_rows:
        c1 = ws.cell(row=row_cursor, column=1, value=label)
        c2 = ws.cell(row=row_cursor, column=2, value=val)
        c1.font = BOLD_FONT
        c2.font = BODY_FONT
        c1.border = CELL_BORDER
        c2.border = CELL_BORDER
        c1.alignment = Alignment(vertical="center", wrap_text=True)
        c2.alignment = Alignment(
            horizontal="right" if isinstance(val, int) else "left",
            vertical="center",
            wrap_text=True,
        )
        ws.row_dimensions[row_cursor].height = 22
        row_cursor += 1

    row_cursor += 1
    cat_title = (
        "Phân bổ mail tiềm năng tích lũy theo 5 nhóm tiêu chí"
        if is_merged
        else "Phân bổ theo 5 nhóm tiêu chí tiềm năng"
    )
    ws.cell(row=row_cursor, column=1, value=cat_title).font = SECTION_FONT
    ws.cell(row=row_cursor, column=2, value="Số lượng").font = SECTION_FONT
    for col in (1, 2):
        c = ws.cell(row=row_cursor, column=col)
        c.fill = SECTION_FILL
        c.border = CELL_BORDER
        c.alignment = Alignment(vertical="center")
    ws.row_dimensions[row_cursor].height = 24
    row_cursor += 1

    cat_counts: dict[str, int] = {cat: 0 for cat in DEFAULT_CATEGORIES}
    for item in merged_leads:
        cat = str(item.get("category") or "")
        if cat:
            cat_counts[cat] = cat_counts.get(cat, 0) + 1

    for cat_name, count in cat_counts.items():
        c1 = ws.cell(row=row_cursor, column=1, value=cat_name)
        c2 = ws.cell(row=row_cursor, column=2, value=count)
        c1.font = BODY_FONT
        c2.font = BOLD_FONT
        c1.border = CELL_BORDER
        c2.border = CELL_BORDER
        c1.alignment = Alignment(vertical="center", wrap_text=True)
        c2.alignment = Alignment(horizontal="right", vertical="center")
        ws.row_dimensions[row_cursor].height = 22
        row_cursor += 1

    notes = meta.get("technical_notes", [])
    if notes:
        row_cursor += 1
        header_note = ws.cell(row=row_cursor, column=1, value="Ghi chú kỹ thuật & quy tắc lọc")
        header_note.font = SECTION_FONT
        header_note.fill = NOTE_FILL
        header_note.border = CELL_BORDER
        ws.cell(row=row_cursor, column=2).fill = NOTE_FILL
        ws.cell(row=row_cursor, column=2).border = CELL_BORDER
        ws.merge_cells(start_row=row_cursor, start_column=1, end_row=row_cursor, end_column=4)
        ws.row_dimensions[row_cursor].height = 24
        row_cursor += 1

        for idx, note in enumerate(notes, start=1):
            ws.merge_cells(start_row=row_cursor, start_column=1, end_row=row_cursor, end_column=4)
            cell = ws.cell(row=row_cursor, column=1, value=f"{idx}. {note}")
            cell.font = BODY_FONT
            cell.alignment = Alignment(vertical="center", wrap_text=True)
            for col in range(1, 5):
                ws.cell(row=row_cursor, column=col).border = CELL_BORDER
            ws.row_dimensions[row_cursor].height = 42
            row_cursor += 1

    _apply_column_widths(ws, {1: 48, 2: 52, 3: 18, 4: 18})


def _build_leads_sheet(wb: Workbook, leads: list[dict[str, Any]], default_batch: str) -> None:
    ws = wb.create_sheet(title="Mail_Tiem_Nang")
    headers = [
        "STT",
        "Đợt quét",
        "Mức độ ưu tiên",
        "Phân loại",
        "Thời gian nhận",
        "Trạng thái gốc",
        "Tab",
        "Người gửi",
        "Email người gửi",
        "Tiêu đề",
        "Tóm tắt nội dung & Giá trị tiềm năng",
        "Đề xuất hành động",
    ]
    widths = {
        1: 6,
        2: 18,
        3: 16,
        4: 34,
        5: 19,
        6: 15,
        7: 13,
        8: 26,
        9: 32,
        10: 40,
        11: 52,
        12: 48,
    }
    _style_table_header(ws, headers)
    ws.freeze_panes = "A2"

    for idx, item in enumerate(leads, start=1):
        row_idx = idx + 1
        row_vals = [
            idx,
            item.get("batch") or default_batch,
            item.get("priority", ""),
            item.get("category", ""),
            item.get("received_time", ""),
            item.get("original_status", ""),
            item.get("tab", ""),
            item.get("sender_name", ""),
            item.get("sender_email", ""),
            item.get("subject", ""),
            item.get("summary", ""),
            item.get("action", ""),
        ]
        for col_idx, val in enumerate(row_vals, start=1):
            cell = ws.cell(row=row_idx, column=col_idx, value=val)
            cell.border = CELL_BORDER
            cell.font = BODY_FONT
            if col_idx in (1, 2, 3, 6, 7):
                cell.alignment = Alignment(horizontal="center", vertical="top", wrap_text=True)
            else:
                cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
            if idx % 2 == 0 and col_idx != 3:
                cell.fill = ZEBRA_FILL
        prio_cell = ws.cell(row=row_idx, column=3)
        if item.get("priority") in PRIORITY_STYLES:
            fill, font = PRIORITY_STYLES[item["priority"]]
            prio_cell.fill = fill
            prio_cell.font = font
        ws.row_dimensions[row_idx].height = _estimate_row_height(row_vals, widths, min_height=36)

    last_row = max(2, len(leads) + 1)
    ws.auto_filter.ref = f"A1:L{last_row}"
    _apply_column_widths(ws, widths)


def export_report(input_json: Path, output_xlsx: Path, merge: bool = False) -> None:
    """Load scan results JSON and export formatted 2-sheet Excel report."""
    data = json.loads(input_json.read_text(encoding="utf-8"))
    meta = data.get("metadata", {})
    default_batch = str(meta.get("batch_label") or meta.get("scan_time") or "Đợt mới")
    new_leads = data.get("potential_leads", [])

    if merge and output_xlsx.exists():
        existing_leads = _read_existing_leads(output_xlsx)
        final_leads, added_new_count = _merge_leads(new_leads, existing_leads, default_batch)
    else:
        final_leads, added_new_count = _merge_leads(new_leads, [], default_batch)

    wb = Workbook()
    _build_summary_sheet(wb, data, final_leads, merge, added_new_count)
    _build_leads_sheet(wb, final_leads, default_batch)

    output_xlsx.parent.mkdir(parents=True, exist_ok=True)
    try:
        wb.save(output_xlsx)
    except PermissionError:
        print(
            f"FILE_LOCKED: File '{output_xlsx}' đang mở trong Excel. "
            "Vui lòng tắt file Excel rồi chạy lại để cập nhật.",
            file=sys.stderr,
        )
        raise SystemExit(2)


def main() -> None:
    parser = argparse.ArgumentParser(description="Export Outlook scan JSON to single fixed Excel report.")
    parser.add_argument("--input", required=True, help="Path to input JSON file")
    parser.add_argument(
        "--output",
        default=str(DEFAULT_OUTPUT),
        help="Path to output .xlsx file (defaults to single fixed report file)",
    )
    parser.add_argument(
        "--merge",
        action="store_true",
        help="Merge new scan leads with existing rows in the output workbook (deduplicated)",
    )
    args = parser.parse_args()
    output_path = Path(args.output)
    export_report(Path(args.input), output_path, merge=args.merge)
    print(f"Exported report successfully: {output_path}")


if __name__ == "__main__":
    main()
