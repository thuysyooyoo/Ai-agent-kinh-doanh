"""
HTTP client for https://cms.erktransport.com using persisted ASP.NET session cookies.
"""

from __future__ import annotations

import json
import os
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests

BASE_URL = "https://cms.erktransport.com"
DEFAULT_SESSION_FILE = Path(__file__).resolve().parent / "session.json"
VN_TZ = timezone(timedelta(hours=7))

ORDER_STATUS_MAP: Dict[int, str] = {
    -1: "Tất cả",
    0: "Chờ duyệt / Báo giá",
    1: "Đã duyệt / Chờ cọc",
    2: "Đã đặt cọc",
    3: "Đã mua hàng",
    4: "Đã về kho TQ",
    5: "Đang vận chuyển",
    6: "Đã về kho VN",
    7: "Đang giao hàng",
    8: "Hoàn thành",
    9: "Đã hủy",
}

PACKAGE_STATUS_MAP: Dict[int, str] = {
    -1: "Tất cả",
    0: "Đổi/Trả hàng",
    1: "Trong kho TQ",
    2: "Slot bộ",
    3: "Slot biển",
    4: "Lưu kho TQ",
    5: "Slot khác",
    6: "Chốt đóng hàng",
    7: "Cửa khẩu xuất",
    8: "Vận chuyển",
    9: "Cửa khẩu nhập",
    10: "Thất lạc",
    11: "Trong kho HN",
    12: "Chuyển kho HCM",
    13: "Trong kho HCM",
    14: "Chờ giao hàng",
    15: "Đang giao hàng",
    16: "Đã trả hàng",
    17: "Hoàn thành",
    18: "Rủi ro",
    19: "Bị xóa",
}

TICKET_STATUS_MAP: Dict[int, str] = {
    -1: "Tất cả",
    0: "0. (Chờ) Xử lý",
    1: "1. (Đặt hàng) xử lý",
    2: "2. (Chờ) Shop phản hồi",
    3: "3. (Shop) Đã hoàn tiền",
    4: "4. (Y/C) ĐH Kiểm tra lại",
    5: "5. (CSKH) xử lý",
    6: "6. (Kho) xử lý",
    7: "7. (KSCL) xử lý",
    8: "8. (Gửi) Kế toán xử lý",
    9: "9. Hoàn thành",
    10: "10. Hủy",
}


class CMSSessionExpiredError(RuntimeError):
    """Raised when the CMS session cookie is missing or expired."""


def today_vn_str() -> str:
    """Return today's date in dd/MM/yyyy format (Vietnam UTC+7)."""
    return datetime.now(VN_TZ).strftime("%d/%m/%Y")


def days_ago_vn_str(days: int) -> str:
    """Return date N days ago in dd/MM/yyyy format (Vietnam UTC+7)."""
    return (datetime.now(VN_TZ) - timedelta(days=days)).strftime("%d/%m/%Y")


def safe_float(value: Any, default: float = 0.0) -> float:
    """Convert numeric or formatted string values safely to float."""
    if value is None or value == "":
        return default
    try:
        if isinstance(value, str):
            value = value.replace(",", "").strip()
        return float(value)
    except (TypeError, ValueError):
        return default


def safe_int(value: Any, default: int = 0) -> int:
    """Convert numeric values safely to int."""
    if value is None or value == "":
        return default
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return default


def parse_dot_net_date(value: Any) -> str:
    """Convert ASP.NET /Date(ms)/ strings or ISO dates to dd/MM/yyyy."""
    if not value:
        return ""
    if not isinstance(value, str):
        return str(value)
    match = re.search(r"/Date\((-?\d+)", value)
    if match:
        ms = int(match.group(1))
        if ms < 0:
            return ""
        return datetime.fromtimestamp(ms / 1000, tz=VN_TZ).strftime("%d/%m/%Y")
    return value


def _compact_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Drop None values and format booleans for ASP.NET MVC form model binding."""
    cleaned: Dict[str, Any] = {}
    for key, val in payload.items():
        if val is None:
            continue
        if isinstance(val, bool):
            cleaned[key] = "true" if val else "false"
        else:
            cleaned[key] = val
    return cleaned


class CMSClient:
    """Authenticated HTTP client for CMS ERK Transport."""

    def __init__(
        self,
        base_url: str = BASE_URL,
        session_file: Optional[Path] = None,
        timeout: int = 60,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.session_file = Path(session_file) if session_file else DEFAULT_SESSION_FILE
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
                ),
                "X-Requested-With": "XMLHttpRequest",
                "Origin": self.base_url,
                "Referer": f"{self.base_url}/",
            }
        )
        self._load_cookies()

    def _apply_cookies(self, cookies: List[Dict[str, Any]]) -> None:
        """Replace cookies in the active requests.Session from cookie dicts."""
        self.session.cookies.clear()
        for item in cookies:
            name = item.get("name")
            value = item.get("value")
            if name and value is not None:
                self.session.cookies.set(
                    name,
                    str(value),
                    domain=item.get("domain", "cms.erktransport.com"),
                    path=item.get("path", "/"),
                )

    def _load_cookies(self) -> None:
        """Load cookies from CMS_ERK_COOKIE env var or local session.json."""
        env_cookie = os.environ.get("CMS_ERK_COOKIE", "").strip()
        if env_cookie:
            self.set_cookie_header(env_cookie, persist=False)
            return

        if not self.session_file.exists():
            return

        try:
            data = json.loads(self.session_file.read_text(encoding="utf-8"))
        except Exception:
            return

        cookies = data.get("cookies", []) if isinstance(data, dict) else []
        self._apply_cookies(cookies)

    def set_cookie_header(self, raw_cookie: str, persist: bool = True) -> List[str]:
        """Parse either a full Cookie header string or a bare .AspNet.ApplicationCookie value."""
        text = raw_cookie.strip()
        if text.lower().startswith("cookie:"):
            text = text[7:].strip()

        parsed: List[Dict[str, str]] = []
        if "=" not in text:
            parsed.append(
                {
                    "name": ".AspNet.ApplicationCookie",
                    "value": text,
                    "domain": "cms.erktransport.com",
                    "path": "/",
                }
            )
        else:
            for part in text.split(";"):
                chunk = part.strip()
                if "=" not in chunk:
                    continue
                name, value = chunk.split("=", 1)
                name = name.strip()
                if name:
                    parsed.append(
                        {
                            "name": name,
                            "value": value.strip(),
                            "domain": "cms.erktransport.com",
                            "path": "/",
                        }
                    )

        if persist:
            self.save_cookies(parsed)
        else:
            self._apply_cookies(parsed)
        return [item["name"] for item in parsed]

    def save_cookies(self, cookies: List[Dict[str, Any]]) -> None:
        """Persist cookies to disk and sync them into the active requests.Session."""
        self.session_file.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "base_url": self.base_url,
            "updated_at": datetime.now(VN_TZ).isoformat(),
            "cookies": cookies,
        }
        self.session_file.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        self._apply_cookies(cookies)

    def check_session(self) -> Dict[str, Any]:
        """Verify whether the stored cookie session is still authenticated."""
        if not self.session.cookies:
            return {
                "authenticated": False,
                "reason": "Chưa có cookie đăng nhập trong session.json hoặc CMS_ERK_COOKIE.",
            }

        try:
            resp = self.session.get(
                f"{self.base_url}/",
                allow_redirects=False,
                timeout=self.timeout,
            )
        except requests.RequestException as exc:
            return {"authenticated": False, "reason": f"Lỗi kết nối tới CMS: {exc}"}

        location = resp.headers.get("Location", "")
        if resp.status_code in (301, 302) and "logon" in location.lower():
            return {
                "authenticated": False,
                "reason": "Phiên đăng nhập đã hết hạn (bị chuyển về /account/logon).",
            }
        if resp.status_code == 200 and "account/logon" not in resp.url.lower():
            return {
                "authenticated": True,
                "status_code": resp.status_code,
                "session_file": str(self.session_file),
            }
        return {
            "authenticated": False,
            "status_code": resp.status_code,
            "reason": f"Phản hồi không hợp lệ khi kiểm tra phiên (HTTP {resp.status_code}).",
        }

    def _ensure_authenticated_response(self, resp: requests.Response) -> None:
        """Detect login redirects or HTML login pages returned instead of API payloads."""
        location = resp.headers.get("Location", "")
        if resp.status_code in (301, 302) and "logon" in location.lower():
            raise CMSSessionExpiredError(
                "Phiên đăng nhập CMS đã hết hạn. Hãy chạy login_cms.py hoặc dùng cms_set_cookie."
            )
        if "account/logon" in (resp.url or "").lower():
            raise CMSSessionExpiredError(
                "Phiên đăng nhập CMS đã hết hạn. Hãy chạy login_cms.py hoặc dùng cms_set_cookie."
            )
        if resp.status_code >= 400:
            raise RuntimeError(f"CMS trả về lỗi HTTP {resp.status_code} tại {resp.url}")

    def _post_json(self, path: str, payload: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Send an authenticated POST form request and decode the JSON response."""
        url = f"{self.base_url}{path}"
        resp = self.session.post(
            url,
            data=_compact_payload(payload or {}),
            allow_redirects=False,
            timeout=self.timeout,
        )
        self._ensure_authenticated_response(resp)

        content_type = resp.headers.get("Content-Type", "").lower()
        if "html" in content_type and "logon" in resp.text.lower():
            raise CMSSessionExpiredError(
                "CMS trả về trang đăng nhập thay vì dữ liệu JSON. Hãy đăng nhập lại."
            )

        try:
            data = resp.json()
        except ValueError as exc:
            snippet = resp.text[:200].replace("\n", " ")
            raise RuntimeError(f"Không parse được JSON từ {path}: {snippet}") from exc

        if isinstance(data, dict):
            return data
        return {"items": data}

    def _post_download(
        self,
        path: str,
        payload: Dict[str, Any],
        output_dir: Path,
        fallback_filename: str,
    ) -> Dict[str, Any]:
        """Download an Excel/binary export from a CMS POST endpoint."""
        url = f"{self.base_url}{path}"
        resp = self.session.post(
            url,
            data=_compact_payload(payload),
            allow_redirects=False,
            timeout=max(self.timeout, 180),
        )
        self._ensure_authenticated_response(resp)

        content_type = resp.headers.get("Content-Type", "").lower()
        if "text/html" in content_type:
            raise RuntimeError(
                f"Endpoint {path} trả về HTML thay vì file Excel (có thể hết phiên hoặc lỗi server)."
            )

        filename = fallback_filename
        disp = resp.headers.get("Content-Disposition", "")
        match = re.search(r'filename="?([^";]+)"?', disp, re.I)
        if match:
            filename = Path(match.group(1).strip()).name

        output_dir.mkdir(parents=True, exist_ok=True)
        output_path = output_dir / filename
        output_path.write_bytes(resp.content)
        return {
            "file_path": str(output_path),
            "file_name": filename,
            "size_bytes": len(resp.content),
            "content_type": content_type,
        }

    def search_orders(
        self,
        keyword: str = "",
        status: int = -1,
        from_date: Optional[str] = None,
        to_date: Optional[str] = None,
        page: int = 1,
        page_size: int = 20,
        check_exact_code: bool = False,
    ) -> Dict[str, Any]:
        # ASP.NET MVC action requires non-nullable booleans checkExactCode & checkPrice.
        payload = {
            "page": page,
            "pageSize": page_size,
            "keyword": keyword,
            "status": status,
            "fromDate": from_date or "",
            "toDate": to_date or "",
            "checkExactCode": check_exact_code,
            "checkPrice": False,
        }
        return self._post_json("/order/search", payload)

    def search_packages(
        self,
        keyword: str = "",
        status: int = -1,
        from_date: Optional[str] = None,
        to_date: Optional[str] = None,
        ware_house_china_id: Optional[int] = None,
        ware_house_id: Optional[int] = None,
        nocode: bool = False,
        page: int = 1,
        page_size: int = 50,
    ) -> Dict[str, Any]:
        # ASP.NET MVC action requires non-nullable booleans nocode & check.
        payload = {
            "page": page,
            "pageSize": page_size,
            "keyword": keyword,
            "status": status,
            "fromDate": from_date or "",
            "toDate": to_date or "",
            "wareHouseChinaId": ware_house_china_id,
            "wareHouseId": ware_house_id,
            "nocode": nocode,
            "check": False,
        }
        return self._post_json("/Warehouse/GetAllPackage", payload)

    def get_package_status_counts(self) -> List[Dict[str, Any]]:
        data = self._post_json("/Package/GetListStatus", {})
        return data.get("items") or []

    def get_turnover_report(
        self,
        from_date: str,
        to_date: str,
        period_type: int = 1,
    ) -> Dict[str, Any]:
        return self._post_json(
            "/report/SearchTurnoverReport",
            {"fromDate": from_date, "toDate": to_date, "type": period_type},
        )

    def get_sales_report(
        self,
        from_date: str,
        to_date: str,
        period_type: int = 1,
        user_id: Optional[int] = None,
        office_id: Optional[int] = None,
    ) -> Dict[str, Any]:
        return self._post_json(
            "/report/SearchSalesReport",
            {
                "fromDate": from_date,
                "toDate": to_date,
                "type": period_type,
                "userId": user_id,
                "officeId": office_id,
            },
        )

    def get_revenue_tracking_quote(
        self,
        from_date: str,
        to_date: str,
        user_id: Optional[int] = None,
        tab: int = 0,
    ) -> Dict[str, Any]:
        return self._post_json(
            "/TrackRevenue/RevenueTrakingOrderQuote",
            {"userId": user_id or "", "fromDate": from_date, "toDate": to_date, "tab": tab},
        )

    def export_sales_report_excel(
        self,
        from_date: str,
        to_date: str,
        output_dir: Path,
        fallback_filename: str,
        period_type: int = 1,
    ) -> Dict[str, Any]:
        return self._post_download(
            "/report/ExportSalesReport",
            {"fromDate": from_date, "toDate": to_date, "type": period_type},
            output_dir,
            fallback_filename,
        )

    def export_revenue_finish_excel(
        self,
        from_date: str,
        to_date: str,
        output_dir: Path,
        fallback_filename: str,
        tab: int = 0,
    ) -> Dict[str, Any]:
        return self._post_download(
            "/TrackRevenue/ExportOrderFinish",
            {"userId": "", "fromDate": from_date, "toDate": to_date, "tab": tab},
            output_dir,
            fallback_filename,
        )

    def export_contracts_excel(
        self,
        from_date: str,
        to_date: str,
        output_dir: Path,
        fallback_filename: str,
    ) -> Dict[str, Any]:
        return self._post_download(
            "/contract/Export",
            {"keyword": "", "fromDate": from_date, "toDate": to_date},
            output_dir,
            fallback_filename,
        )

    def export_customer_profit_excel(
        self,
        year: int,
        output_dir: Path,
        fallback_filename: str,
        month: Optional[int] = None,
        quarter: Optional[int] = None,
        office_id: str = "",
        user_id: str = "",
    ) -> Dict[str, Any]:
        return self._post_download(
            "/customer/ExportDbOrderProfit",
            {
                "officeId": office_id,
                "userId": user_id,
                "year": str(year),
                "month": str(month) if month else "",
                "quarter": str(quarter) if quarter else "",
            },
            output_dir,
            fallback_filename,
        )

    def export_revenue_vip_excel(
        self,
        year: int,
        output_dir: Path,
        fallback_filename: str,
        month: Optional[int] = None,
        quarter: Optional[int] = None,
    ) -> Dict[str, Any]:
        return self._post_download(
            "/customer/ExportRevenueVip",
            {
                "year": str(year),
                "month": str(month) if month else "",
                "quarter": str(quarter) if quarter else "",
            },
            output_dir,
            fallback_filename,
        )

    def search_tickets(
        self,
        page: int = 1,
        page_size: int = 20,
        keyword: str = "",
        type_order: int = -1,
        status: int = -1,
        from_date: str = "",
        to_date: str = "",
        user_id: Optional[int] = None,
        customer_id: Optional[int] = None,
        user_id_sale: Optional[int] = None,
        check_exact_code: bool = False,
        check_error: bool = False,
        sort: bool = False,
    ) -> Dict[str, Any]:
        """Search complaint/support tickets on /ticket/search."""
        return self._post_json(
            "/ticket/search",
            {
                "page": page,
                "pageSize": page_size,
                "keyword": keyword,
                "typeOrder": type_order,
                "status": status,
                "fromDate": from_date,
                "toDate": to_date,
                "userId": "" if user_id is None else str(user_id),
                "customerId": "" if customer_id is None else str(customer_id),
                "userIdSale": "" if user_id_sale is None else str(user_id_sale),
                "checkExactCode": check_exact_code,
                "checkError": check_error,
                "sort": sort,
            },
        )

    def search_customers(
        self,
        keyword: str = "",
        page: int = 1,
        page_size: int = 50,
        status_id: int = -1,
        check_exact_code: bool = False,
    ) -> Dict[str, Any]:
        """Search customers on /customer/search."""
        return self._post_json(
            "/customer/search",
            {
                "page": page,
                "pageSize": page_size,
                "keyword": keyword,
                "statusId": status_id,
                "isCheck": False,
                "checkExactCode": check_exact_code,
                "isActive": False,
            },
        )

    def search_declaration_history(
        self,
        keyword: str = "",
        hscode: str = "",
        page: int = 1,
        page_size: int = 100,
        impagent: str = "",
        expagent: str = "",
        date: str = "",
        partner: bool = False,
    ) -> Dict[str, Any]:
        """Search declared goods history on /files/GetFileHistorySearch (or Partner)."""
        path = "/files/GetFileHistoryPartnerSearch" if partner else "/files/GetFileHistorySearch"
        return self._post_json(
            path,
            {
                "page": page,
                "pagesize": page_size,
                "keyword": keyword,
                "hscode": hscode,
                "filesId": "",
                "declarId": "",
                "impagent": impagent,
                "expagent": expagent,
                "date": date,
                "findtopacking": False,
            },
        )
