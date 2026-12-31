# Mã nguồn đi kèm sách Kỹ thuật harness cho tác tử lập trình AI

| Thư mục | Nội dung | Chương | Cách chạy thử |
|---|---|---|---|
| `01_vong_lap` | Vòng lặp tác tử tối thiểu, kiểm thử bằng mô hình giả lập | 2 | `python -m pytest thu_tac_tu.py` |
| `02_kiem_thu_dot_bien` | Đưa lỗi cố ý vào mã để đánh giá bộ kiểm thử | 4 | `python dot_bien.py test_yeu.py`, rồi `test_du.py` |
| `03_mcp_don_hang` | MCP server tra cứu đơn hàng, dữ liệu giả | 5 | `pip install -r requirements.txt`, `python thu_server.py` |
| `04_du_an_mau` | Cấu hình mẫu cho Claude Code, Codex, Antigravity; hook dùng chung; skill; CI | 6, 7, 10 đến 13, 16 | `bash scripts/kiem_tra.sh` |
| `05_hai_vai_tro` | Kiểm thử giao diện với khách hàng và quản trị viên | 4, 16 | `npm install`, `npx playwright install chromium`, `npm test` |
| `06_chong_trung_gio` | Ràng buộc PostgreSQL chống trùng giờ, thử đồng thời | 16 | đặt biến `PG*` tới cơ sở dữ liệu thử nghiệm, `bash thu_dong_thoi.sh` |
| `07_script_khong_tuong_tac` | Gọi công cụ trong script và CI | 10 đến 12 | `bash thu_duyet.sh` |
| `08_kiem_tra_kho_la` | Liệt kê tệp có thể điều khiển tác tử trong một kho mã lạ | 15 | `bash liet_ke_cau_hinh.sh <thư mục>` |

Cần Python 3.11 trở lên, Bash, `jq`; trên Windows dùng WSL hoặc Git Bash. `thu_dong_thoi.sh` xóa bảng `luot_dat` trong cơ sở dữ liệu đang trỏ tới, chỉ dùng cơ sở dữ liệu thử nghiệm.

Mật khẩu trong `05_hai_vai_tro/may_chu.js` là dữ liệu giả của ứng dụng minh họa.

Danh sách thực nghiệm cần công cụ đã đăng nhập: `THUC_NGHIEM.md`.

## Giấy phép

Mã trong kho này theo giấy phép MIT, xem `LICENSE`.
