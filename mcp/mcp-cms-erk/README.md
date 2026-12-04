# MCP CMS ERK Transport (`mcp-cms-erk`)

MCP Server kết nối trực tiếp hệ thống `https://cms.erktransport.com` qua giao thức `stdio`.

## Các tool cung cấp
1. `cms_check_session`: Kiểm tra phiên đăng nhập hiện tại.
2. `cms_set_cookie`: Nạp nhanh chuỗi Cookie hoặc `.AspNet.ApplicationCookie` vào `session.json`.
3. `cms_get_orders`: Tra cứu đơn hàng (`/order/search`) theo từ khóa, trạng thái, khoảng ngày `dd/MM/yyyy`.
4. `cms_get_packages`: Tra cứu kiện hàng / mã vận đơn (`/Warehouse/GetAllPackage`).
5. `cms_get_inbound_today`: Thống kê tổng số kiện, tổng kg, tổng m3 nhập kho trong ngày (mặc định hôm nay theo giờ VN).
6. `cms_get_weekly_ranking_data`: Lấy số liệu tổng hợp phục vụ bảng xếp hạng tuần (doanh thu, lợi nhuận, thể tích, lượng hàng khách đi, doanh thu báo giá).
7. `cms_export_weekly_award_files`: Tải các file Excel nguồn từ CMS về `Downloads/cms_erk_exports` phục vụ lập Bảng Xếp Hạng Customer Awards.
8. `cms_export_customer_profit`: Xuất file Excel lợi nhuận đơn hoàn thành theo khách hàng (`/customer/ExportDbOrderProfit` → `DSloinhuan`).
9. `cms_export_revenue_vip`: Xuất file Excel doanh thu tính VIP theo khách hàng (`/customer/ExportRevenueVip` → `DSdoanhthuTINHVIP`).
10. `cms_get_customer_profit_and_vip_ytd`: Tự động chia nhỏ block 10 ngày lấy Lợi nhuận chuẩn Debit (`/TrackRevenue/ExportOrderFinish`) + Doanh thu tính VIP (`/customer/ExportDbOrderProfit`) từ đầu năm đến hết tháng `to_month`, xuất CSV tổng hợp từng khách hàng.
11. `cms_get_tickets`: Tra cứu danh sách khiếu nại (Ticket) theo từ khóa, trạng thái (0..10), khoảng ngày trên `/ticket/search`.
12. `cms_get_ticket_summary`: Tổng hợp toàn bộ khiếu nại theo tất cả trạng thái 0..10, tách rõ Đã xử lý (9), Đang chờ Kế toán xử lý (8), Đang xử lý các bộ phận khác (0..7), Đã hủy (10) kèm số tiền yêu cầu (VNĐ), tiền shop hoàn (CNY) và tiền kế toán chi (VNĐ).
13. `cms_get_declar_history`: Tra cứu Lịch sử khai hàng (`/files/GetFileHistorySearch`) theo Mã KH (`exact_customer_code`), Mã HS, Tên hàng hoặc Công ty NK.
14. `cms_get_customer_product_profile`: Tổng hợp hồ sơ KH + Lịch sử khai hàng theo Mã KH (Tên hàng, top chương HS, Công ty đứng tên NK, độ đa dạng ngành hàng).

## Đăng nhập lần đầu (vì trang có reCAPTCHA)
Chạy lệnh sau và tự đăng nhập + xác nhận reCAPTCHA trên cửa sổ trình duyệt:
```powershell
python login_cms.py
```
Sau khi vào trang chủ CMS, script tự động lưu cookie vào `session.json` và đóng trình duyệt.
