---
name: eureka-cms-kho-tu-dong
description: >-
  Tự động hóa vận hành kho trên CMS (cms.erktransport.com) chạy ngầm qua Local MCP Server
  `eureka-cms-warehouse` và HTTP API (không thao tác chuột hay mở trình duyệt nặng máy):
  (1) Đối chiếu các lô hàng đã vào thư mục DONE trên OneDrive với Quản lý kho hàng CMS, tự động
  chuyển đơn đã có trên kho CMS sang trạng thái 16 (Đã trả hàng) và gửi danh sách cảnh báo các
  đơn chưa xuất hiện trong kho CMS qua Bot Telegram;
  (2) Xử lý các kiện/xe hàng ở trạng thái 9 (Cửa khẩu nhập) có ngày ETA trước hôm nay về kho HN,
  tạo phiếu giao hàng (NV: Trợ lý Kho) và chuyển sang trạng thái 16 (Đã trả hàng).
---

# Kỹ năng: Tự động hóa Quản lý Kho CMS (`eureka-cms-kho-tu-dong`)

Kỹ năng này vận hành hoàn toàn **ngầm dưới máy** thông qua Local Stdio MCP Server `eureka-cms-warehouse` (file `scripts/mcp_server.py`) hoặc CLI Python (`scripts/cms_client.py`) gọi trực tiếp các endpoint HTTPS của `cms.erktransport.com`. **Không mở trình duyệt, không click chuột.**

---

## 1. Kiến trúc & Thông số cố định

- **Local MCP Server**: `eureka-cms-warehouse` (đã đăng ký trong `~/.gemini/config/mcp_config.json`)
- **Script lõi**: [cms_client.py](./scripts/cms_client.py)
- **Script MCP**: [mcp_server.py](./scripts/mcp_server.py)
- **Thư mục OneDrive nguồn**:
  `C:\Users\thuyn\OneDrive - EUREKA TRADE AND IMPORT EXPORT COMPANY LIMITED\Phòng Chứng Từ - Eureka - 1. LÔ HÀNG\<YYYY>\<MM>. CHỨNG TỪ THÁNG <M>\DONE`
- **Nhân viên giao hàng mặc định**: `Trợ lý Kho` (`staff_id = 5274`)
- **File lưu Cookie phiên CMS**: `~/.gemini/config/secrets/erk_cms_session.json`
- **Kênh gửi cảnh báo Telegram**: tái sử dụng `send_telegram_message` tại `D:\AI AGENT THUY\ZALO REPORT\core\zalo_sender.py`

> [!CAUTION]
> **Quy tắc bảo mật & chống vượt CAPTCHA**: Trang `/account/logon` của CMS có reCAPTCHA. Không lưu mật khẩu trong code và **tuyệt đối không** dùng script để tự giải/vượt CAPTCHA. Khi phiên cookie hết hạn (`AUTH_EXPIRED`), dừng xử lý và báo người dùng tự đăng nhập lại trên trình duyệt rồi cập nhật Cookie qua tool `cms_set_session_cookie` hoặc lệnh `set-cookie`.

---

## 2. Quy trình 1: Đối chiếu ổ DONE OneDrive → CMS Trạng thái 16 + Cảnh báo Telegram

Đây là quy trình chạy định kỳ hàng tuần (Thứ 2 lúc 09:00 `Asia/Ho_Chi_Minh`):

1. **Quét thư mục `DONE` trên OneDrive** (`onedrive_scan_done_orders`):
   - Quét các tháng gần nhất (`lookback_months=2` mặc định) trong `<năm>\<MM>. CHỨNG TỪ THÁNG <M>\DONE`.
   - Đọc cả thư mục cấp 1 (vd: `F255-13 JINRUN...`, `I579-58`) và thư mục con cấp 2 bên trong xe ghép (vd: `ERK26-316 ...\G986-345`, `J41-17`).
   - Trích xuất toàn bộ mã đơn dạng `<1 chữ cái><1-4 số>-<1-5 số>` (vd: `A111-1`), chuẩn hóa chữ hoa, tự loại bỏ tiền tố xe ghép `ERK26-...`.
2. **Tra cứu từng mã đơn trên toàn bộ Quản lý kho hàng CMS** (`cms_lookup_order_warehouse`):
   - Tìm qua `/Warehouse/GetAllPackage` (`status=-1`, `pageSize=500`), `/Warehouse/GetAllPackageWarehouseVN` (`status=11,12,13`), `/Warehouse/GetListDeliveryWarehouse` (`status=14,15,16`), `/Warehouse/GetListDeliveryFinishWarehouse` (`status=17`).
   - So khớp **chính xác 100%** `OrderCode` (không bao giờ gộp nhầm kiểu `J1-1` với `J1-104`).
3. **Phân loại & Hành động**:
   - **Đã ở trạng thái `16. Đã trả hàng` hoặc `17. Hoàn thành`**: Bỏ qua.
   - **Đơn nằm trên xe hàng có nhiều hơn 1 tờ khai / lô hàng** (`ListFileSys > 1` khi kiểm tra toàn bộ xe theo `carId` ở `status=-1`, ví dụ xe ghép `ERK26-334 K57138 Xe thường Kỳ` có 3 lô hàng): **Loại trừ bắt buộc**, không chuyển trạng thái tự động.
   - **Đang ở trạng thái `1..15` trên CMS (và thuộc xe hàng 1 tờ khai duy nhất)**: Tự động chuyển ngầm về `11. Trong kho HN` (`/package/ShipWayPackage`), gọi `/Delivery/DeliveryDetail` và **lọc cô lập đúng kiện của mã đơn đó** để tạo phiếu giao qua `/Delivery/CreateNewDelivery` với `userId=5274` (`Trợ lý Kho`), rồi chuyển phiếu sang `16. Đã trả hàng` qua `/package/ShipWayPackageDelivery` (có fallback `14 -> 15 -> 16` nếu cần).
   - **Chưa xuất hiện ở bất kỳ trạng thái nào trong Quản lý kho hàng CMS (`NOT_FOUND_IN_WAREHOUSE`)**:
     - Tự động tra cứu sang **QL đơn hàng (Đặt hàng)** (`POST /order/search`, `status=-1`, `checkExactCode=True`) + kiểm tra công nợ thực (`/order/GetDebitOrder` & `/order/GetOrderFreeTable`).
     - Nếu đơn ở trạng thái `1..9` (`Status < 10`): chuyển sang **`10. Khách nhận hàng`** qua `POST /order/changeRecieve` (`{"id": order_id}`). (Đơn đã ở `10`, `12`, `13` thì bỏ qua.)
     - Nếu công nợ **DEBIT vẫn bằng `0` (`totalMoney <= 0` và `TotalMoney <= 0`)**: gắn cờ cảnh báo **`zero_debit_orders`** và gửi ngay qua **Bot Telegram** kèm link `/order/orderdetail/<id>`.
     - Nếu không tìm thấy cả trong Kho lẫn QL đơn hàng: báo riêng trong mục `not_found_anywhere_orders` qua Telegram.

### Cách gọi bằng MCP Tool (ưu tiên)
- Kiểm tra nhanh / chạy thử (không sửa dữ liệu CMS):
  `cms_sync_onedrive_done_to_status16(lookback_months=2, dry_run=True, send_telegram=False)`
- Chạy thật hoàn chỉnh + bắn cảnh báo Telegram:
  `cms_sync_onedrive_done_to_status16(lookback_months=2, staff_id=5274, dry_run=False, send_telegram=True)`

### Cách gọi dự phòng bằng CLI Python
```powershell
C:\Users\thuyn\AppData\Local\Programs\Python\Python311\python.exe "C:\Users\thuyn\.gemini\config\skills\eureka-cms-kho-tu-dong\scripts\cms_client.py" sync-done --lookback-months 2 --staff-id 5274
```

---

## 3. Quy trình 2: Xử lý trạng thái 9 (Cửa khẩu nhập) quá hạn ETA → Trạng thái 16

Khi cần dọn các kiện/xe hàng ở `status=9` có ngày **ETA trước ngày hôm nay** (tự động bỏ qua các xe chưa có ETA `--/--/----`, ETA >= hôm nay, hoặc xe có nhiều hơn 1 tờ khai/lô hàng):

- **MCP Tool**:
  `cms_process_status9_eta_overdue(staff_id=5274, dry_run=False, send_telegram=False)`
- **CLI Python**:
  ```powershell
  C:\Users\thuyn\AppData\Local\Programs\Python\Python311\python.exe "C:\Users\thuyn\.gemini\config\skills\eureka-cms-kho-tu-dong\scripts\cms_client.py" sync-status9-eta --staff-id 5274
  ```

---

## 4. Cập nhật Cookie khi phiên CMS hết hạn

Nếu nhận báo lỗi `AUTH_EXPIRED`:
1. Nhắc người dùng đăng nhập bình thường vào `https://cms.erktransport.com` trên trình duyệt (vượt reCAPTCHA thủ công).
2. Lấy giá trị header `Cookie` từ Request tới `cms.erktransport.com` (DevTools -> Network -> Request Headers -> `Cookie`) và lưu bằng một trong 2 cách:
   - **MCP Tool**: `cms_set_session_cookie(cookie="<chuỗi cookie>")`
   - **CLI**:
     ```powershell
     C:\Users\thuyn\AppData\Local\Programs\Python\Python311\python.exe "C:\Users\thuyn\.gemini\config\skills\eureka-cms-kho-tu-dong\scripts\cms_client.py" set-cookie --cookie-file "<đường_dẫn_file_chứa_cookie>"
     ```
3. Xác minh lại bằng `cms_check_session()` (hoặc `check-session`).
