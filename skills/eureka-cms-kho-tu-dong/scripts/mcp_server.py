"""Local Stdio MCP Server for Eureka CMS Warehouse (cms.erktransport.com).

Runs silently in the background over HTTPS APIs — zero GUI browser or mouse clicks.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Optional

from mcp.server.mcpserver import MCPServer

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import cms_client  # noqa: E402

mcp = MCPServer("eureka-cms-warehouse")


def _dump(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2)


@mcp.tool()
def cms_check_session() -> str:
    """Kiểm tra cookie phiên đăng nhập CMS hiện tại có còn hiệu lực hay không."""
    return _dump(cms_client.check_session())


@mcp.tool()
def cms_set_session_cookie(cookie: str) -> str:
    """Lưu và xác thực chuỗi Cookie phiên đăng nhập CMS sau khi người dùng đăng nhập qua reCAPTCHA."""
    return _dump(cms_client.save_session_cookie(cookie))


@mcp.tool()
def onedrive_scan_done_orders(
    year: Optional[int] = None,
    lookback_months: int = 2,
) -> str:
    """Quét thư mục DONE trên OneDrive Phòng Chứng Từ để trích xuất các mã đơn hàng (vd: A111-1)."""
    return _dump(cms_client.scan_onedrive_done_orders(year=year, lookback_months=lookback_months))


@mcp.tool()
def cms_lookup_order_warehouse(order_code: str) -> str:
    """Tra cứu trạng thái chính xác của một mã đơn hàng (vd: A111-1) trong Quản lý kho hàng CMS."""
    try:
        sess = cms_client.build_http_session()
        return _dump(cms_client.lookup_order_in_cms(sess, order_code))
    except cms_client.CmsAuthExpiredError as exc:
        return _dump({"ok": False, "error": "AUTH_EXPIRED", "message": str(exc)})
    except Exception as exc:
        return _dump({"ok": False, "error": "ERROR", "message": str(exc)})


@mcp.tool()
def cms_sync_onedrive_done_to_status16(
    year: Optional[int] = None,
    lookback_months: int = 2,
    staff_id: int = cms_client.DEFAULT_STAFF_ID,
    dry_run: bool = False,
    send_telegram: bool = True,
) -> str:
    """Đối chiếu đơn trong ổ DONE OneDrive với Quản lý kho hàng CMS: chuyển đơn đang ở kho sang 16 (Đã trả hàng) và gửi cảnh báo Telegram các đơn chưa xuất hiện trên kho CMS."""
    return _dump(
        cms_client.sync_onedrive_done_to_status16(
            year=year,
            lookback_months=lookback_months,
            staff_id=staff_id,
            dry_run=dry_run,
            send_telegram=send_telegram,
        )
    )


@mcp.tool()
def cms_process_status9_eta_overdue(
    staff_id: int = cms_client.DEFAULT_STAFF_ID,
    dry_run: bool = False,
    send_telegram: bool = False,
) -> str:
    """Quét trạng thái 9 (Cửa khẩu nhập) trên CMS và chuyển toàn bộ kiện/xe có ETA trước hôm nay qua 11 -> Tạo phiếu -> 16 (Đã trả hàng)."""
    return _dump(
        cms_client.process_status9_eta_overdue(
            staff_id=staff_id,
            dry_run=dry_run,
            send_telegram=send_telegram,
        )
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")
