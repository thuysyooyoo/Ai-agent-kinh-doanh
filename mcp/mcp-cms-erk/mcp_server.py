"""
MCP Server: mcp-cms-erk
Kết nối trực tiếp https://cms.erktransport.com để xem:
- Đơn hàng (/order/search)
- Kiện hàng (/Warehouse/GetAllPackage)
- Số lượng hàng nhập kho hôm nay (/Warehouse/GetAllPackage + /Package/GetListStatus)
- Số liệu cập nhật bảng xếp hạng tuần (/report/SearchTurnoverReport, /report/SearchSalesReport, /TrackRevenue/RevenueTrakingOrderQuote)
- Tải các file Excel nguồn phục vụ Bảng xếp hạng tuần
"""

from __future__ import annotations

import calendar
import contextlib
import csv
import re
import sys
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

# Ép chuẩn UTF-8 và giữ sạch stdout cho giao thức MCP stdio
for stream in (sys.stdout, sys.stderr):
    if stream and hasattr(stream, "reconfigure"):
        try:
            stream.reconfigure(encoding="utf-8")
        except Exception:
            pass

from mcp.server.mcpserver import MCPServer

from cms_client import (
    CMSClient,
    CMSSessionExpiredError,
    ORDER_STATUS_MAP,
    PACKAGE_STATUS_MAP,
    TICKET_STATUS_MAP,
    VN_TZ,
    days_ago_vn_str,
    parse_dot_net_date,
    safe_float,
    safe_int,
    today_vn_str,
)

mcp = MCPServer(
    name="mcp-cms-erk",
    description=(
        "MCP Server kết nối cms.erktransport.com: tra cứu đơn hàng, kiện hàng, "
        "số lượng hàng nhập kho hôm nay và số liệu cập nhật bảng xếp hạng tuần."
    ),
    version="2.0.0",
)


def _run_tool(handler: Callable[[CMSClient], Dict[str, Any]]) -> Dict[str, Any]:
    """Run a tool handler with stdout redirected to stderr and uniform error handling."""
    with contextlib.redirect_stdout(sys.stderr):
        client = CMSClient()
        try:
            return handler(client)
        except CMSSessionExpiredError as exc:
            return {
                "success": False,
                "auth_required": True,
                "error": str(exc),
                "how_to_login": (
                    "Chạy `python login_cms.py` trong thư mục dự án mcp-cms-erk để tự đăng nhập "
                    "và xác nhận reCAPTCHA, hoặc truyền cookie vào tool `cms_set_cookie`."
                ),
            }
        except Exception as exc:
            return {"success": False, "error": str(exc)}


def _flatten_packages(raw: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Flatten nested listGrCar -> ListFileSys -> ListWallet -> ListPackage hierarchy."""
    items: List[Dict[str, Any]] = []
    for car in raw.get("listGrCar") or []:
        car_code = car.get("Code") or car.get("Name")
        for lot in car.get("ListFileSys") or []:
            lot_code = lot.get("Code")
            for wallet in lot.get("ListWallet") or []:
                bag_code = wallet.get("WalletCode")
                for pkg in wallet.get("ListPackage") or []:
                    status_code = pkg.get("Status")
                    items.append(
                        {
                            "package_id": pkg.get("Id"),
                            "package_code": pkg.get("Code"),
                            "transport_codes": pkg.get("TransportCodes") or "",
                            "order_id": pkg.get("OrderId"),
                            "order_code": pkg.get("OrderCode") or "",
                            "car_code": car_code,
                            "lot_code": lot_code or pkg.get("FilesCode"),
                            "bag_code": bag_code or pkg.get("WalletCode"),
                            "num_package": safe_int(pkg.get("NumPackage"), 1),
                            "quantity": safe_int(pkg.get("Quantity")),
                            "weight_kg": safe_float(pkg.get("Weight")),
                            "total_weight_kg": safe_float(pkg.get("TotalWeight")),
                            "length_cm": safe_float(pkg.get("Length")),
                            "width_cm": safe_float(pkg.get("Width")),
                            "height_cm": safe_float(pkg.get("Height")),
                            "volume_m3": safe_float(pkg.get("Volume")),
                            "total_volume_m3": safe_float(pkg.get("TotalVolumn")),
                            "status": status_code,
                            "status_name": PACKAGE_STATUS_MAP.get(
                                safe_int(status_code, -1),
                                pkg.get("StatusView") or "",
                            ),
                            "sales_name": pkg.get("SalesName") or "",
                            "warehouse_vn": pkg.get("CustomerWarehouseName")
                            or pkg.get("WarehouseName")
                            or "",
                            "warehouse_cn": pkg.get("WarehouseChinaDeliveryName") or "",
                            "created_date": parse_dot_net_date(pkg.get("Created")),
                            "inbound_cn_date": parse_dot_net_date(pkg.get("Date1")),
                            "inbound_hn_date": parse_dot_net_date(pkg.get("Date11")),
                            "inbound_hcm_date": parse_dot_net_date(pkg.get("Date13")),
                            "note": pkg.get("Note") or "",
                        }
                    )
    return items


def _current_week_range_vn() -> tuple[str, str]:
    """Return (Monday_dd/MM/yyyy, Today_dd/MM/yyyy) in Vietnam time."""
    now = datetime.now(VN_TZ)
    monday = now - timedelta(days=now.weekday())
    return monday.strftime("%d/%m/%Y"), now.strftime("%d/%m/%Y")


@mcp.tool(
    name="cms_check_session",
    description="Kiểm tra trạng thái phiên đăng nhập hiện tại trên cms.erktransport.com.",
)
def cms_check_session() -> Dict[str, Any]:
    def _handle(client: CMSClient) -> Dict[str, Any]:
        status = client.check_session()
        return {"success": bool(status.get("authenticated")), **status}

    return _run_tool(_handle)


@mcp.tool(
    name="cms_set_cookie",
    description=(
        "Lưu cookie đăng nhập CMS ERK Transport (chuỗi Cookie header đầy đủ hoặc giá trị "
        ".AspNet.ApplicationCookie) vào session.json và kiểm tra ngay phiên làm việc."
    ),
)
def cms_set_cookie(cookie_header: str) -> Dict[str, Any]:
    def _handle(client: CMSClient) -> Dict[str, Any]:
        cookie_names = client.set_cookie_header(cookie_header, persist=True)
        status = client.check_session()
        return {
            "success": bool(status.get("authenticated")),
            "saved_cookie_names": cookie_names,
            **status,
        }

    return _run_tool(_handle)


@mcp.tool(
    name="cms_get_orders",
    description=(
        "Tra cứu danh sách đơn hàng trên cms.erktransport.com. "
        "status: -1=Tất cả, 0=Chờ duyệt, 1=Đã duyệt, 2=Đã đặt cọc, 3=Đã mua hàng, "
        "4=Về kho TQ, 5=Đang vận chuyển, 6=Về kho VN, 7=Đang giao, 8=Hoàn thành, 9=Đã hủy. "
        "Định dạng ngày: dd/MM/yyyy (nếu để trống tất cả bộ lọc, tự động lấy 7 ngày gần nhất)."
    ),
)
def cms_get_orders(
    keyword: str = "",
    status: int = -1,
    from_date: Optional[str] = None,
    to_date: Optional[str] = None,
    page: int = 1,
    page_size: int = 20,
    check_exact_code: bool = False,
) -> Dict[str, Any]:
    def _handle(client: CMSClient) -> Dict[str, Any]:
        safe_size = max(1, min(page_size, 100))
        eff_from = (from_date or "").strip()
        eff_to = (to_date or "").strip()
        if not keyword.strip() and status == -1 and not eff_from and not eff_to:
            eff_from = days_ago_vn_str(7)
            eff_to = today_vn_str()

        raw = client.search_orders(
            keyword=keyword,
            status=status,
            from_date=eff_from,
            to_date=eff_to,
            page=max(1, page),
            page_size=safe_size,
            check_exact_code=check_exact_code,
        )
        obj_search = raw.get("objSearch") or {}
        raw_orders = obj_search.get("OrderList") or []

        orders: List[Dict[str, Any]] = []
        for item in raw_orders:
            st_code = item.get("Status")
            orders.append(
                {
                    "order_id": item.get("Id"),
                    "order_code": item.get("Code"),
                    "customer_id": item.get("CustomerId"),
                    "customer_code": item.get("CustomerCode") or "",
                    "customer_name": item.get("CustomerName") or "",
                    "vip_level": item.get("LevelName") or "",
                    "status": st_code,
                    "status_name": ORDER_STATUS_MAP.get(safe_int(st_code, -1), ""),
                    "price_cny": safe_float(item.get("PriceOrderCurrency")),
                    "price_vnd": safe_float(item.get("PriceOrderExchange")),
                    "contract_value": safe_float(item.get("PriceOrderContract")),
                    "exchange_rate": safe_float(item.get("ExchangeRate")),
                    "product_count": safe_int(item.get("ProductNo")),
                    "link_count": safe_int(item.get("LinkNo")),
                    "staff_sale": item.get("BusinessFullName") or "",
                    "staff_order": item.get("OrderFullName") or "",
                    "staff_quote": item.get("QuotationFullName") or "",
                    "created_date": parse_dot_net_date(item.get("CreateDate")),
                    "deposit_date": parse_dot_net_date(item.get("DepositDate")),
                    "order_date": parse_dot_net_date(item.get("OrderDate")),
                    "complete_date": parse_dot_net_date(item.get("CompleteDate")),
                    "is_complain": bool(item.get("IsComplain")),
                    "note": item.get("Note") or item.get("UserNote") or "",
                }
            )

        return {
            "success": True,
            "applied_from_date": eff_from,
            "applied_to_date": eff_to,
            "page": page,
            "page_size": safe_size,
            "total_record": safe_int(raw.get("totalRecord")),
            "returned_count": len(orders),
            "order_groups": obj_search.get("OrderGroup") or [],
            "orders": orders,
        }

    return _run_tool(_handle)


@mcp.tool(
    name="cms_get_packages",
    description=(
        "Tra cứu kiện hàng / mã vận đơn trên cms.erktransport.com. "
        "status: -1=Tất cả, 1=Trong kho TQ, 8=Vận chuyển, 10=Thất lạc, "
        "11=Trong kho HN, 13=Trong kho HCM, 17=Hoàn thành. "
        "Định dạng ngày: dd/MM/yyyy (nếu để trống tất cả bộ lọc, tự động lấy hôm nay)."
    ),
)
def cms_get_packages(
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
    def _handle(client: CMSClient) -> Dict[str, Any]:
        safe_size = max(1, min(page_size, 200))
        eff_from = (from_date or "").strip()
        eff_to = (to_date or "").strip()
        if not keyword.strip() and status == -1 and not eff_from and not eff_to:
            eff_from = eff_to = today_vn_str()

        raw = client.search_packages(
            keyword=keyword,
            status=status,
            from_date=eff_from,
            to_date=eff_to,
            ware_house_china_id=ware_house_china_id,
            ware_house_id=ware_house_id,
            nocode=nocode,
            page=max(1, page),
            page_size=safe_size,
        )
        packages = _flatten_packages(raw)
        return {
            "success": True,
            "applied_from_date": eff_from,
            "applied_to_date": eff_to,
            "page": page,
            "page_size": safe_size,
            "total_record": safe_int(raw.get("totalRecord")),
            "page_total_package": safe_int(raw.get("totalPackage")),
            "page_total_weight_kg": safe_float(raw.get("totalWeight")),
            "page_total_volume_m3": safe_float(raw.get("totalVolumn")),
            "returned_count": len(packages),
            "packages": packages,
        }

    return _run_tool(_handle)


@mcp.tool(
    name="cms_get_inbound_today",
    description=(
        "Xem thống kê số lượng hàng nhập kho hôm nay (tổng dòng mã kiện, tổng số kiện, "
        "tổng kg, tổng m3, phân rã theo trạng thái và tồn kho hiện tại theo trạng thái). "
        "Mặc định lấy ngày hôm nay (giờ VN)."
    ),
)
def cms_get_inbound_today(
    date: Optional[str] = None,
    ware_house_china_id: Optional[int] = None,
    include_details: bool = False,
    max_items: int = 50,
) -> Dict[str, Any]:
    def _handle(client: CMSClient) -> Dict[str, Any]:
        target_date = (date or "").strip() or today_vn_str()
        page_size = 200
        max_pages = 5
        all_packages: List[Dict[str, Any]] = []
        total_record = 0
        total_packages = 0
        total_weight = 0.0
        total_volume = 0.0

        for page_idx in range(1, max_pages + 1):
            raw = client.search_packages(
                keyword="",
                status=-1,
                from_date=target_date,
                to_date=target_date,
                ware_house_china_id=ware_house_china_id,
                page=page_idx,
                page_size=page_size,
            )
            if page_idx == 1:
                total_record = safe_int(raw.get("totalRecord"))

            page_pkgs = _flatten_packages(raw)
            all_packages.extend(page_pkgs)
            total_packages += safe_int(raw.get("totalPackage"))
            total_weight += safe_float(raw.get("totalWeight"))
            total_volume += safe_float(raw.get("totalVolumn"))

            if len(all_packages) >= total_record or not page_pkgs:
                break

        status_breakdown: Dict[str, Dict[str, Any]] = {}
        for pkg in all_packages:
            label = pkg.get("status_name") or f"Status {pkg.get('status')}"
            bucket = status_breakdown.setdefault(
                label, {"records": 0, "packages": 0, "weight_kg": 0.0, "volume_m3": 0.0}
            )
            bucket["records"] += 1
            bucket["packages"] += safe_int(pkg.get("num_package"), 1)
            bucket["weight_kg"] = round(bucket["weight_kg"] + safe_float(pkg.get("total_weight_kg")), 3)
            bucket["volume_m3"] = round(bucket["volume_m3"] + safe_float(pkg.get("total_volume_m3")), 5)

        global_status_counts: List[Dict[str, Any]] = []
        try:
            global_status_counts = [
                {"status": item.get("Value"), "name": item.get("Text"), "count": item.get("Count")}
                for item in client.get_package_status_counts()
            ]
        except Exception:
            pass

        result: Dict[str, Any] = {
            "success": True,
            "date": target_date,
            "total_record": total_record,
            "total_package": total_packages,
            "total_weight_kg": round(total_weight, 3),
            "total_volume_m3": round(total_volume, 6),
            "truncated": len(all_packages) < total_record,
            "by_status_today": status_breakdown,
            "global_warehouse_status_counts": global_status_counts,
        }
        if include_details:
            result["packages"] = all_packages[: max(1, min(max_items, 200))]
        return result

    return _run_tool(_handle)


@mcp.tool(
    name="cms_get_weekly_ranking_data",
    description=(
        "Lấy số liệu tổng hợp phục vụ cập nhật bảng xếp hạng tuần: doanh thu, lợi nhuận, "
        "thể tích theo ngày/phân khúc (/report/SearchTurnoverReport), lượng hàng khách đi "
        "(/report/SearchSalesReport) và theo dõi doanh thu báo giá (/TrackRevenue/RevenueTrakingOrderQuote). "
        "Mặc định từ Thứ 2 tuần hiện tại đến hôm nay (dd/MM/yyyy)."
    ),
)
def cms_get_weekly_ranking_data(
    from_date: Optional[str] = None,
    to_date: Optional[str] = None,
    period_type: int = 1,
) -> Dict[str, Any]:
    def _handle(client: CMSClient) -> Dict[str, Any]:
        default_from, default_to = _current_week_range_vn()
        start = (from_date or "").strip() or default_from
        end = (to_date or "").strip() or default_to

        turnover_data: Dict[str, Any] = {}
        sales_data: Dict[str, Any] = {}
        revenue_quote_data: Dict[str, Any] = {}
        errors: Dict[str, str] = {}

        try:
            raw_turnover = client.get_turnover_report(start, end, period_type=period_type)
            list_date = [
                {
                    "date": item.get("DateString") or parse_dot_net_date(item.get("Date1")),
                    "turnover": safe_float(item.get("TotalTurnover")),
                    "profit": safe_float(item.get("TotalProfit")),
                    "volume_m3": safe_float(item.get("TotalVolume")),
                    "percent": safe_float(item.get("Percent")),
                }
                for item in (raw_turnover.get("listDate") or [])
            ]
            list_type = [
                {
                    "tier": item.get("Type"),
                    "volume_m3": safe_float(item.get("TotalVolume")),
                    "turnover": safe_float(item.get("TotalTurnover")),
                    "profit": safe_float(item.get("TotalProfit")),
                }
                for item in (raw_turnover.get("listType") or [])
            ]
            turnover_data = {
                "total_turnover": round(sum(d["turnover"] for d in list_date), 2),
                "total_profit": round(sum(d["profit"] for d in list_date), 2),
                "total_volume_m3": round(sum(d["volume_m3"] for d in list_date), 3),
                "daily": list_date,
                "volume_tiers": list_type,
            }
        except CMSSessionExpiredError:
            raise
        except Exception as exc:
            errors["turnover_report"] = str(exc)

        try:
            raw_sales = client.get_sales_report(start, end, period_type=period_type)
            sales_groups = raw_sales.get("listGr") or []
            sales_data = {
                "groups_count": len(sales_groups),
                "groups_sample": sales_groups[:30],
            }
        except CMSSessionExpiredError:
            raise
        except Exception as exc:
            errors["sales_report"] = str(exc)

        try:
            raw_quote = client.get_revenue_tracking_quote(start, end, tab=0)
            revenue_quote_data = {
                "profit_money": safe_float(raw_quote.get("profitMoney")),
                "groups_count": len(raw_quote.get("lstGr") or []),
                "groups_sample": (raw_quote.get("lstGr") or [])[:30],
            }
        except CMSSessionExpiredError:
            raise
        except Exception as exc:
            errors["revenue_quote"] = str(exc)

        return {
            "success": True,
            "from_date": start,
            "to_date": end,
            "period_type": period_type,
            "turnover_summary": turnover_data,
            "sales_report": sales_data,
            "revenue_tracking_quote": revenue_quote_data,
            "partial_errors": errors or None,
        }

    return _run_tool(_handle)


@mcp.tool(
    name="cms_export_weekly_award_files",
    description=(
        "Tải bộ file Excel nguồn từ CMS ERK Transport về ổ đĩa (theo dõi lượng hàng khách đi, "
        "doanh thu đơn hoàn thành, hợp đồng khách hàng) để phục vụ cập nhật Bảng Xếp Hạng Tuần."
    ),
)
def cms_export_weekly_award_files(
    from_date: Optional[str] = None,
    to_date: Optional[str] = None,
    output_dir: Optional[str] = None,
) -> Dict[str, Any]:
    def _handle(client: CMSClient) -> Dict[str, Any]:
        default_from, default_to = _current_week_range_vn()
        start = (from_date or "").strip() or default_from
        end = (to_date or "").strip() or default_to
        stamp = datetime.now(VN_TZ).strftime("%Y%m%d_%H%M%S")
        target_dir = (
            Path(output_dir)
            if output_dir
            else Path.home() / "Downloads" / "cms_erk_exports"
        )

        downloads: Dict[str, Any] = {}
        jobs = [
            (
                "sales_report_excel",
                lambda: client.export_sales_report_excel(
                    start, end, target_dir, f"DSTHEODOILUONGHANGKHACH_{stamp}.xlsx", period_type=1
                ),
            ),
            (
                "revenue_order_finish_excel",
                lambda: client.export_revenue_finish_excel(
                    start, end, target_dir, f"DSdebitdonhanghoanthanh_{stamp}.xlsx", tab=0
                ),
            ),
            (
                "contracts_excel",
                lambda: client.export_contracts_excel(
                    start, end, target_dir, f"DSTHEODOIHOPDONGKHACHHANG_{stamp}.xlsx"
                ),
            ),
        ]

        for key, runner in jobs:
            try:
                downloads[key] = {"success": True, **runner()}
            except CMSSessionExpiredError:
                raise
            except Exception as exc:
                downloads[key] = {"success": False, "error": str(exc)}

        return {
            "success": any(v.get("success") for v in downloads.values()),
            "from_date": start,
            "to_date": end,
            "output_dir": str(target_dir),
            "files": downloads,
        }

    return _run_tool(_handle)


@mcp.tool(
    name="cms_export_customer_profit",
    description=(
        "Xuất file Excel lợi nhuận đơn hoàn thành theo khách hàng (/customer/ExportDbOrderProfit -> DSloinhuan) "
        "từ Dashboard Kinh doanh của cms.erktransport.com. Nên truyền month (1..12) để tránh timeout."
    ),
)
def cms_export_customer_profit(
    year: int,
    month: Optional[int] = None,
    quarter: Optional[int] = None,
    office_id: str = "",
    user_id: str = "",
    output_dir: Optional[str] = None,
) -> Dict[str, Any]:
    def _handle(client: CMSClient) -> Dict[str, Any]:
        target_dir = (
            Path(output_dir)
            if output_dir
            else Path.home() / "Downloads" / "cms_erk_exports"
        )
        stamp = datetime.now(VN_TZ).strftime("%Y%m%d_%H%M%S")
        res = client.export_customer_profit_excel(
            year=year,
            output_dir=target_dir,
            fallback_filename=f"DSloinhuan_{year}_M{month or 'ALL'}_{stamp}.xlsx",
            month=month,
            quarter=quarter,
            office_id=office_id,
            user_id=user_id,
        )
        return {"success": True, **res}

    return _run_tool(_handle)


@mcp.tool(
    name="cms_export_revenue_vip",
    description=(
        "Xuất file Excel doanh thu tính VIP theo khách hàng (/customer/ExportRevenueVip -> DSdoanhthuTINHVIP) "
        "từ cms.erktransport.com. Nên truyền month (1..12) để tránh timeout."
    ),
)
def cms_export_revenue_vip(
    year: int,
    month: Optional[int] = None,
    quarter: Optional[int] = None,
    output_dir: Optional[str] = None,
) -> Dict[str, Any]:
    def _handle(client: CMSClient) -> Dict[str, Any]:
        target_dir = (
            Path(output_dir)
            if output_dir
            else Path.home() / "Downloads" / "cms_erk_exports"
        )
        stamp = datetime.now(VN_TZ).strftime("%Y%m%d_%H%M%S")
        res = client.export_revenue_vip_excel(
            year=year,
            output_dir=target_dir,
            fallback_filename=f"DSdoanhthuTINHVIP_{year}_M{month or 'ALL'}_{stamp}.xlsx",
            month=month,
            quarter=quarter,
        )
        return {"success": True, **res}

    return _run_tool(_handle)


@mcp.tool(
    name="cms_get_customer_profit_and_vip_ytd",
    description=(
        "Tổng hợp Doanh thu tính VIP và Lợi nhuận chuẩn (theo /TrackRevenue/ExportOrderFinish gồm đủ phí ủy thác & phí rủi ro 1%) "
        "cho từng khách hàng từ tháng 1 đến hết to_month của năm year. Tự động chia nhỏ block 10 ngày để không timeout và xuất file CSV."
    ),
)
def cms_get_customer_profit_and_vip_ytd(
    year: int = 2026,
    to_month: int = 10,
    output_dir: Optional[str] = None,
) -> Dict[str, Any]:
    def _handle(client: CMSClient) -> Dict[str, Any]:
        import openpyxl

        safe_month = max(1, min(int(to_month), 12))
        target_dir = (
            Path(output_dir)
            if output_dir
            else Path.home() / "Downloads" / "cms_erk_exports" / f"ytd_{year}_M{safe_month:02d}"
        )
        target_dir.mkdir(parents=True, exist_ok=True)

        seen_debit_orders = set()
        debit_ln_by_cust: Dict[str, float] = defaultdict(float)
        debit_orders_by_cust: Dict[str, int] = defaultdict(int)
        cust_sale_debit: Dict[str, str] = {}

        for m in range(1, safe_month + 1):
            last_day = calendar.monthrange(year, m)[1]
            chunks = [
                (f"01/{m:02d}/{year}", f"10/{m:02d}/{year}", f"Debit_{year}_M{m:02d}_P1.xlsx"),
                (f"11/{m:02d}/{year}", f"20/{m:02d}/{year}", f"Debit_{year}_M{m:02d}_P2.xlsx"),
                (f"21/{m:02d}/{year}", f"{last_day:02d}/{m:02d}/{year}", f"Debit_{year}_M{m:02d}_P3.xlsx"),
            ]
            for s, e, fname in chunks:
                res = client.export_revenue_finish_excel(s, e, target_dir, fname, tab=0)
                wb = openpyxl.load_workbook(res["file_path"], data_only=True, read_only=True)
                ws = wb["Đơn hàng hoàn thành"]
                hdr = None
                col_map: Dict[str, int] = {}
                for idx, row in enumerate(ws.iter_rows(values_only=True)):
                    if idx == 3:
                        hdr = [str(x).strip() if x is not None else "" for x in row]
                        col_map = {h: j for j, h in enumerate(hdr)}
                    elif idx >= 4 and hdr is not None:
                        ord_idx = col_map.get("Mã Đơn", 6)
                        if ord_idx >= len(row) or not row[ord_idx]:
                            continue
                        ord_code = str(row[ord_idx]).strip()
                        if ord_code in seen_debit_orders:
                            continue
                        seen_debit_orders.add(ord_code)
                        cust_idx = col_map.get("Khách hàng")
                        cust = (
                            str(row[cust_idx]).strip()
                            if cust_idx is not None and cust_idx < len(row) and row[cust_idx]
                            else ord_code.split("-")[0].strip()
                        )
                        ln_idx = col_map.get("Lợi nhuận", len(row) - 1)
                        ln = safe_float(row[ln_idx] if ln_idx < len(row) else 0)
                        sale_idx = col_map.get("Báo giá", 2)
                        sale = str(row[sale_idx] or "").strip() if sale_idx < len(row) else ""
                        if sale:
                            cust_sale_debit[cust] = sale
                        debit_ln_by_cust[cust] += ln
                        debit_orders_by_cust[cust] += 1
                wb.close()

        vip_dt_by_cust: Dict[str, float] = defaultdict(float)
        db_ln_by_cust: Dict[str, float] = defaultdict(float)
        for m in range(1, safe_month + 1):
            res_p = client.export_customer_profit_excel(
                year=year,
                output_dir=target_dir,
                fallback_filename=f"DbProfit_{year}_M{m:02d}.xlsx",
                month=m,
            )
            wb_p = openpyxl.load_workbook(res_p["file_path"], data_only=True, read_only=True)
            ws_p = wb_p["LỢI NHUẬN ĐƠN"]
            for idx, row in enumerate(ws_p.iter_rows(values_only=True)):
                if idx < 4 or not row[1]:
                    continue
                cust = str(row[1]).split("-")[0].strip()
                vip_dt_by_cust[cust] += safe_float(row[11])
                db_ln_by_cust[cust] += safe_float(row[12])
            wb_p.close()

        all_custs = sorted(
            set(debit_ln_by_cust) | set(vip_dt_by_cust),
            key=lambda k: -debit_ln_by_cust.get(k, 0.0),
        )
        csv_path = target_dir / f"Tong_Hop_DT_LN_KH_{year}_M{safe_month:02d}.csv"
        with csv_path.open("w", encoding="utf-8-sig", newline="") as f_out:
            writer = csv.writer(f_out)
            writer.writerow([
                "Ma_KH",
                "Sale_Bao_Gia",
                "So_Don_Hoan_Thanh",
                f"DT_Tinh_VIP_Den_T{safe_month:02d}",
                f"Loi_Nhuan_Chuan_Debit_Den_T{safe_month:02d}",
                f"Loi_Nhuan_Dashboard_Den_T{safe_month:02d}",
            ])
            for c_code in all_custs:
                writer.writerow([
                    c_code,
                    cust_sale_debit.get(c_code, ""),
                    debit_orders_by_cust.get(c_code, 0),
                    round(vip_dt_by_cust.get(c_code, 0.0), 2),
                    round(debit_ln_by_cust.get(c_code, 0.0), 2),
                    round(db_ln_by_cust.get(c_code, 0.0), 2),
                ])

        return {
            "success": True,
            "year": year,
            "to_month": safe_month,
            "customer_count": len(all_custs),
            "unique_debit_orders": len(seen_debit_orders),
            "total_dt_vip": round(sum(vip_dt_by_cust.values()), 2),
            "total_profit_debit": round(sum(debit_ln_by_cust.values()), 2),
            "total_profit_dashboard": round(sum(db_ln_by_cust.values()), 2),
            "csv_path": str(csv_path),
        }

    return _run_tool(_handle)


def _serialize_ticket(item: Dict[str, Any]) -> Dict[str, Any]:
    st_code = safe_int(item.get("Status"), -1)
    return {
        "ticket_id": item.get("Id"),
        "ticket_code": item.get("Code") or "",
        "status_code": st_code,
        "status_name": TICKET_STATUS_MAP.get(st_code, f"Status {st_code}"),
        "type_name": item.get("TypeName") or "",
        "risk_type_name": item.get("ReskTypeName") or "",
        "order_id": item.get("OrderId"),
        "order_code": item.get("OrderCode") or "",
        "customer_id": item.get("CustomerId"),
        "customer_name": item.get("CustomerName") or "",
        "sales_name": item.get("SalesFullName") or "",
        "order_staff_name": item.get("OrderFullName") or "",
        "exchange_rate": safe_float(item.get("ExchangeRate")),
        "cus_request_money_vnd": round(safe_float(item.get("CusRequestMoney")), 2),
        "shop_money_cny": round(safe_float(item.get("ShopMoney")), 2),
        "accountant_money_vnd": round(safe_float(item.get("AccountantMoney")), 2),
        "created_date": parse_dot_net_date(item.get("Date0")),
        "completed_date": parse_dot_net_date(item.get("Date9")),
        "content": (item.get("Content") or "").strip(),
        "result": (item.get("Result") or "").strip(),
    }


def _fetch_all_tickets(
    client: CMSClient,
    keyword: str = "",
    status: int = -1,
    from_date: str = "",
    to_date: str = "",
    type_order: int = -1,
    customer_id: Optional[int] = None,
    user_id_sale: Optional[int] = None,
    check_exact_code: bool = False,
    check_error: bool = False,
    sort: bool = False,
    page_size: int = 100,
) -> Dict[str, Any]:
    """Fetch every page matching /ticket/search filters."""
    all_items: List[Dict[str, Any]] = []
    page = 1
    total_record = 0
    while True:
        raw = client.search_tickets(
            page=page,
            page_size=page_size,
            keyword=keyword,
            type_order=type_order,
            status=status,
            from_date=from_date,
            to_date=to_date,
            customer_id=customer_id,
            user_id_sale=user_id_sale,
            check_exact_code=check_exact_code,
            check_error=check_error,
            sort=sort,
        )
        total_record = safe_int(raw.get("totalRecord"), 0)
        batch = raw.get("lstSearch") or []
        if not batch:
            break
        all_items.extend(batch)
        if len(all_items) >= total_record or len(batch) < page_size:
            break
        page += 1
        if page > 100:
            break
    return {"total_record": total_record, "items": all_items}


@mcp.tool(
    name="cms_get_tickets",
    description=(
        "Tra cứu danh sách khiếu nại (Ticket) trên https://cms.erktransport.com/ticket. "
        "status: -1=Tất cả, 0=(Chờ) Xử lý, 1=(Đặt hàng) xử lý, 2=(Chờ) Shop phản hồi, "
        "3=(Shop) Đã hoàn tiền, 4=(Y/C) ĐH Kiểm tra lại, 5=(CSKH) xử lý, 6=(Kho) xử lý, "
        "7=(KSCL) xử lý, 8=(Gửi) Kế toán xử lý, 9=Hoàn thành, 10=Hủy. "
        "Định dạng ngày: dd/MM/yyyy."
    ),
)
def cms_get_tickets(
    keyword: str = "",
    status: int = -1,
    from_date: Optional[str] = None,
    to_date: Optional[str] = None,
    page: int = 1,
    page_size: int = 20,
    customer_id: Optional[int] = None,
    user_id_sale: Optional[int] = None,
    check_exact_code: bool = False,
    check_error: bool = False,
    sort: bool = False,
) -> Dict[str, Any]:
    def _handle(client: CMSClient) -> Dict[str, Any]:
        safe_size = max(1, min(page_size, 200))
        eff_from = (from_date or "").strip()
        eff_to = (to_date or "").strip()
        raw = client.search_tickets(
            page=max(1, page),
            page_size=safe_size,
            keyword=keyword,
            status=status,
            from_date=eff_from,
            to_date=eff_to,
            customer_id=customer_id,
            user_id_sale=user_id_sale,
            check_exact_code=check_exact_code,
            check_error=check_error,
            sort=sort,
        )
        items = raw.get("lstSearch") or []
        return {
            "success": True,
            "page": max(1, page),
            "page_size": safe_size,
            "total_record": safe_int(raw.get("totalRecord"), 0),
            "returned": len(items),
            "tickets": [_serialize_ticket(item) for item in items],
        }

    return _run_tool(_handle)


@mcp.tool(
    name="cms_get_ticket_summary",
    description=(
        "Tổng hợp toàn bộ khiếu nại (Ticket) từ from_date đến to_date (mặc định từ 01/01 năm hiện tại đến hôm nay) "
        "trên mọi trạng thái 0..10: số lượng, tổng tiền khách yêu cầu (VNĐ), tiền shop hoàn (CNY), "
        "tiền kế toán chi (VNĐ), tách rõ Đã xử lý (Status 9), Đang chờ Kế toán xử lý (Status 8), "
        "Đang xử lý ở các bộ phận khác (Status 0..7) và Đã hủy (Status 10)."
    ),
)
def cms_get_ticket_summary(
    from_date: Optional[str] = None,
    to_date: Optional[str] = None,
    status: int = -1,
) -> Dict[str, Any]:
    def _handle(client: CMSClient) -> Dict[str, Any]:
        now = datetime.now(VN_TZ)
        eff_from = (from_date or f"01/01/{now.year}").strip()
        eff_to = (to_date or today_vn_str()).strip()
        fetched = _fetch_all_tickets(
            client,
            status=status,
            from_date=eff_from,
            to_date=eff_to,
        )
        tickets = [_serialize_ticket(item) for item in fetched["items"]]

        def _empty_bucket() -> Dict[str, Any]:
            return {
                "count": 0,
                "cus_request_money_vnd": 0.0,
                "shop_money_cny": 0.0,
                "accountant_money_vnd": 0.0,
            }

        by_status: Dict[int, Dict[str, Any]] = {}
        groups = {
            "da_xu_ly_hoan_thanh": _empty_bucket(),
            "cho_ke_toan_xu_ly": _empty_bucket(),
            "dang_xu_ly_bo_phan_khac": _empty_bucket(),
            "da_huy": _empty_bucket(),
        }
        totals = _empty_bucket()

        def _add_to(bucket: Dict[str, Any], tk: Dict[str, Any]) -> None:
            bucket["count"] += 1
            bucket["cus_request_money_vnd"] += tk["cus_request_money_vnd"]
            bucket["shop_money_cny"] += tk["shop_money_cny"]
            bucket["accountant_money_vnd"] += tk["accountant_money_vnd"]

        for tk in tickets:
            st = tk["status_code"]
            if st not in by_status:
                by_status[st] = {
                    "status_code": st,
                    "status_name": tk["status_name"],
                    **_empty_bucket(),
                }
            _add_to(by_status[st], tk)
            _add_to(totals, tk)
            if st == 9:
                _add_to(groups["da_xu_ly_hoan_thanh"], tk)
            elif st == 8:
                _add_to(groups["cho_ke_toan_xu_ly"], tk)
            elif st == 10:
                _add_to(groups["da_huy"], tk)
            else:
                _add_to(groups["dang_xu_ly_bo_phan_khac"], tk)

        def _round_bucket(b: Dict[str, Any]) -> Dict[str, Any]:
            b["cus_request_money_vnd"] = round(b["cus_request_money_vnd"], 2)
            b["shop_money_cny"] = round(b["shop_money_cny"], 2)
            b["accountant_money_vnd"] = round(b["accountant_money_vnd"], 2)
            return b

        status_rows = [_round_bucket(by_status[k]) for k in sorted(by_status.keys())]
        for g in groups.values():
            _round_bucket(g)
        _round_bucket(totals)

        return {
            "success": True,
            "from_date": eff_from,
            "to_date": eff_to,
            "total_record": fetched["total_record"],
            "fetched_count": len(tickets),
            "totals": totals,
            "summary_groups": groups,
            "by_status": status_rows,
            "waiting_accounting_tickets": [tk for tk in tickets if tk["status_code"] == 8],
            "tickets": tickets,
        }

    return _run_tool(_handle)


@mcp.tool(
    name="cms_get_declar_history",
    description=(
        "Tra cứu Lịch sử khai hàng trên CMS (/files/GetFileHistorySearch) theo Mã KH (nên truyền dạng 'H958-' "
        "để khớp chính xác mã đơn), Mã HS, tên hàng hoặc tên công ty nhập khẩu. Trả về Tên hàng khai báo, "
        "InvoiceName, Model, Mã HS, Số lượng, ĐVT và Công ty đứng tên nhập khẩu."
    ),
)
def cms_get_declar_history(
    keyword: str = "",
    hscode: str = "",
    page: int = 1,
    page_size: int = 100,
    exact_customer_code: Optional[str] = None,
    partner: bool = False,
) -> Dict[str, Any]:
    def _handle(client: CMSClient) -> Dict[str, Any]:
        q_kw = keyword.strip()
        prefix = ""
        if exact_customer_code:
            code_u = exact_customer_code.strip().upper()
            prefix = f"{code_u}-"
            if not q_kw:
                q_kw = prefix
        raw = client.search_declaration_history(
            keyword=q_kw,
            hscode=hscode.strip(),
            page=page,
            page_size=min(max(page_size, 1), 200),
            partner=partner,
        )
        rows = raw.get("listSearch") or []
        if prefix:
            rows = [r for r in rows if str(r.get("OrderCode") or "").upper().startswith(prefix)]
        items = [
            {
                "order_code": r.get("OrderCode") or "",
                "file_number": r.get("Number") or "",
                "hscode": r.get("Dochscode") or "",
                "doc_name": r.get("DocName") or "",
                "invoice_name": r.get("InvoiceName") or "",
                "model": r.get("Model") or "",
                "quantity": safe_float(r.get("DocQuantity")),
                "unit": r.get("DocUnitPackage") or "",
                "imp_agent": r.get("ImpAgentNameV") or "",
                "exp_agent": r.get("ExpAgentNameV") or "",
            }
            for r in rows
        ]
        return {
            "success": True,
            "total_record": raw.get("totalRecord") or 0,
            "returned_count": len(items),
            "items": items,
        }

    return _run_tool(_handle)


@mcp.tool(
    name="cms_get_customer_product_profile",
    description=(
        "Tổng hợp nhanh hồ sơ khách hàng + Lịch sử khai hàng từ CMS cho 1 Mã KH (VD: 'H958', 'I419'): "
        "thông tin hồ sơ/địa chỉ trên /customer/search, top tên hàng & mã HS đã khai báo, công ty NK đứng tên "
        "và số lượng chương HS (2 chữ số) khác nhau để phân biệt khách chuyên 1 ngành vs đi đa ngành."
    ),
)
def cms_get_customer_product_profile(
    customer_code: str,
    sample_size: int = 100,
) -> Dict[str, Any]:
    def _handle(client: CMSClient) -> Dict[str, Any]:
        cd = customer_code.strip().upper()
        c_res = client.search_customers(keyword=cd, page=1, page_size=10, check_exact_code=True)
        cust_obj = None
        for grp in c_res.get("listResult") or []:
            for item in grp.get("ListCustomer") or []:
                if str(item.get("Code") or "").strip().upper() == cd:
                    cust_obj = item
                    break
            if cust_obj:
                break

        fh = client.search_declaration_history(
            keyword=f"{cd}-",
            page=1,
            page_size=min(max(sample_size, 1), 200),
        )
        rows = [
            r for r in (fh.get("listSearch") or [])
            if str(r.get("OrderCode") or "").upper().startswith(f"{cd}-")
        ]
        hs2_counts: Dict[str, int] = {}
        imp_agents: Dict[str, int] = {}
        sample_items = []
        for r in rows:
            hs = re.sub(r"\D", "", str(r.get("Dochscode") or ""))
            if len(hs) >= 2:
                hs2_counts[hs[:2]] = hs2_counts.get(hs[:2], 0) + 1
            imp = str(r.get("ImpAgentNameV") or "").strip()
            if imp:
                imp_agents[imp] = imp_agents.get(imp, 0) + 1
            if len(sample_items) < 15:
                sample_items.append(
                    {
                        "order_code": r.get("OrderCode") or "",
                        "hscode": hs,
                        "doc_name": (r.get("DocName") or r.get("InvoiceName") or "")[:120],
                        "imp_agent": imp,
                    }
                )
        return {
            "success": True,
            "customer_code": cd,
            "full_name": (cust_obj or {}).get("FullName") or "",
            "address": (cust_obj or {}).get("Address") or "",
            "level_cms": (cust_obj or {}).get("LevelName") or "",
            "note": (cust_obj or {}).get("Note") or "",
            "declar_total": fh.get("totalRecord") or 0,
            "sampled_items": len(rows),
            "distinct_hs2_chapters": len(hs2_counts),
            "top_hs2_chapters": sorted(hs2_counts.items(), key=lambda x: -x[1])[:8],
            "top_import_entities": sorted(imp_agents.items(), key=lambda x: -x[1])[:5],
            "sample_items": sample_items,
        }

    return _run_tool(_handle)


if __name__ == "__main__":
    mcp.run("stdio")
