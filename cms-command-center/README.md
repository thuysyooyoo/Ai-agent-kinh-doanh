# Eureka Command Center (Local GĐ 1 & GĐ 2)

Trung tâm điều hành nhanh **CMS ERK Transport** và giám sát toàn bộ **Automation Antigravity (16 Sidecars + Windows Scheduled Tasks)**.

## 1. Khởi động nhanh (1-click)
Chạy file:
```text
D:\AI AGENT THUY\AI agent Kinh doanh\cms-command-center\start_command_center.bat
```
Trình duyệt sẽ tự mở tại: `http://127.0.0.1:8787` (chỉ bind `127.0.0.1` trên máy cục bộ).

## 2. Chức năng chính
- **Thanh Sức khỏe & Đồng bộ Cookie CMS:** Kiểm tra đồng thời phiên của cả `eureka-cms-warehouse` và `mcp-cms-erk`. Nút **Cập nhật Cookie CMS** nạp đồng bộ vào cả 2 file phiên (`erk_cms_session.json` và `mcp-cms-erk/session.json`).
- **6 Nút Chỉ Đọc:** Quét đơn `7. Shop phát hàng` quá hạn có Debit (+ xuất CSV), Chốt BXH Customer Awards (qua Antigravity), Hàng nhập kho hôm nay, Tổng hợp Khiếu nại Ticket `0..10`, Tra cứu 360° theo Mã KH, Tổng hợp LN Debit & VIP YTD (qua Antigravity).
- **3 Nút Có Ghi lên CMS (An toàn 2 bước + Khóa ghi):**
  - Đồng bộ ổ `DONE` OneDrive → Trạng thái `16` & `10`
  - Dọn Trạng thái `9. Cửa khẩu nhập` quá ETA → `16`
  - Nâng hạng gói `VIP+1` hàng loạt
  - Bắt buộc chạy `Dry-Run (Xem trước)` để nhận `confirm_token` hợp lệ trước khi mở khóa nút `Xác nhận Ghi thật qua Antigravity`.
- **Trung tâm Theo dõi Automation:** Hiển thị đủ 16 Antigravity Sidecars (đọc read-only từ `conversation_summaries.db`), tóm tắt kết quả cuối, modal xem full báo cáo Markdown, nút `Chạy ngay` qua `agentapi`, và bảng giám sát các Windows Scheduled Tasks (`\Eureka_*`, `\WeChat_*`).
- **Nhật ký Lệnh & Kho File Downloads & Telegram:** Lưu Audit Log tại `data/jobs_log.json`, tải trực tiếp file CSV/XLSX và gửi báo cáo sang Telegram Bot.

## 3. Lộ trình nâng cấp GĐ 3 (Mở từ điện thoại — Hybrid Netlify + Supabase)
- Dựng 3 bảng trên Supabase (`cmd_jobs`, `automation_status`, `system_health`) bật RLS chặt cho duy nhất tài khoản Admin theo chuẩn `secure-hybrid-web-architect`.
- Chạy `server.py` làm Bridge Worker nội bộ poll hàng đợi `cmd_jobs` từ Supabase về `agentapi` và đẩy ngược trạng thái lên Supabase Realtime để bấm nút và xem kết quả ngay trên điện thoại.
