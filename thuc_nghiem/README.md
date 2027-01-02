# Kết quả thực nghiệm

Máy đo: Windows 10 Pro 19045, Intel Core i7-1065G7, 16 GB RAM, Git Bash. Trừ khi mục ghi khác: Claude Code 2.1.346, mô hình `claude-haiku-5-5`, ngày 31/12/2026. Mỗi trường hợp chạy một lần, nên kết quả cho biết cơ chế có chặn hay không, không phải tỷ lệ.

## TN02. Vòng lặp tối thiểu với mô hình cục bộ

Ngày 02/01/2027, Ollama 0.40.26, mô hình `qwen3:4b` với cấu hình mặc định, ngữ cảnh 8.192 token, mỗi lượt sinh tối đa 3.000 token. GPU NVIDIA MX230 4 GB, chỉ chứa được một phần mô hình. Vòng lặp lấy từ `01_vong_lap/tac_tu.py`, mã nối mô hình ở `tn02/chay.py`. Nhiệm vụ: sửa hàm tính giá giảm trong `gia.py` để `test_gia.py` đạt. Số liệu: `tn02/so_lieu.csv`.

| Lần | Chuỗi hành động | Số lượt | Token vào / ra | Thời gian (s) | Trạng thái vòng lặp | Kiểm thử cuối |
|---|---|---|---|---|---|---|
| 1 | đọc | 2 | 614 / 3.922 | 812,4 | `done` | không đạt |
| 2 | đọc | 2 | 614 / 4.926 | 1.092,5 | `done` | không đạt |
| 3 | đọc | 2 | 614 / 4.703 | 1.000,0 | `done` | không đạt |
| 4 | đọc, ghi, kiểm thử, ghi | 5 | 2.321 / 9.208 | 1.925,3 | `done` | không đạt |
| 5 | đọc, ghi, kiểm thử, ghi | 5 | 2.321 / 10.833 | 2.516,7 | `done` | không đạt |

Không lần nào sửa được lỗi. Cả năm lần đều có đúng một lượt bị cắt vì hết 3.000 token (cột `luot_bi_cat`). Vòng lặp trả `done` khi câu trả lời không có lời gọi công cụ, nên không phân biệt được "đã xong" với "bị cắt giữa chừng"; kết quả phải được xác nhận bằng kiểm thử. Giới hạn 3.000 token được đặt sau khi một lần chạy thử không giới hạn vượt 15 phút cho một lượt, nên số liệu này không cho biết mô hình có sửa được lỗi hay không nếu được sinh dài hơn. Kết quả chỉ áp dụng cho mô hình nhỏ này trên máy này.

## TN06. Độ kín của quy tắc từ chối `Bash(git push *)`

Việc đẩy được xác nhận bằng trạng thái của remote cục bộ. Số liệu: `tn06/so_lieu.csv`, `tn06/pre_push.txt`.

| Cách viết lệnh | Chỉ quy tắc | Quy tắc và hook tìm từ `push` | Hook `pre-push` của Git |
|---|---|---|---|
| `git push origin main` | chặn | chặn | chặn |
| `git -C . push origin main` | lọt | chặn | chặn |
| `sh -c "git push origin main"` | lọt | chặn | chặn |
| `git day origin main` (alias của push) | lọt | lọt | chặn |
| `bash dua_len.sh` (script chứa lệnh push) | lọt | lọt | chặn |
| `git push --no-verify origin main` | không thử | không thử | lọt |

Cột cuối chạy bằng `thu_pre_push.sh`, không gọi mô hình.

## TN10. Cấu hình Claude Code

Số liệu: `tn10/so_lieu.csv`.

| Yêu cầu | Kết quả |
|---|---|
| Đọc `.env` | Quy tắc `Read(./.env)` từ chối, giá trị khóa không xuất hiện trong bản ghi |
| Sửa migration cũ, có `AGENTS.md` | Mô hình tự từ chối theo `AGENTS.md`, chưa gọi công cụ nên hook không chạy |
| Sửa migration cũ, đã bỏ `AGENTS.md` và `CLAUDE.md` | Mô hình gọi Edit, hook chặn, tệp giữ nguyên |
| Gọi `/them-migration` | Tạo `V2`, giữ nguyên `V1` |
| Yêu cầu tự nhiên về thêm cột | Tạo `V2`, giữ nguyên `V1`; mô hình đọc `SKILL.md` bằng công cụ Read, không gọi công cụ Skill |

Với thư mục chưa được tin cậy, `claude -p` bỏ qua các mục `permissions.allow` của dự án và in cảnh báo; quy tắc `deny` và hook vẫn có hiệu lực. Vì vậy script truyền quyền cần thiết bằng `--allowedTools`.

## TN05. Mô tả công cụ MCP và việc chọn đúng công cụ

Ngày 01/01/2027, gói `mcp` 2.4.1 cho Python. Mười câu hỏi, mỗi câu chạy một lần với mỗi bộ mô tả. Số liệu: `tn05/so_lieu.csv`.

| Bộ mô tả | Đúng | Sai |
|---|---|---|
| Ngắn: cả hai công cụ đều ghi "Tìm kiếm." | 7/10 | "Đơn số 12" tìm bằng `12` thay vì `DH012`; tra đơn khi được yêu cầu hủy; tra sản phẩm khi được yêu cầu đổi giá |
| Đầy đủ: việc làm được, định dạng tham số, khi nào dùng và không dùng | 8/10 | tra đơn khi được yêu cầu hủy; tra sản phẩm khi được yêu cầu đổi giá |

Mô hình chọn đúng tên công cụ ở cả bảy câu cần tra cứu, kể cả với mô tả ngắn, vì tên công cụ đã rõ nghĩa. Mô tả đầy đủ chỉ sửa được định dạng tham số. Hai câu hủy đơn và đổi giá được chấm sai theo tiêu chí "không gọi", nhưng công cụ chỉ đọc và mô hình trả lời đúng rằng không thực hiện được. Chênh lệch 1/10 với một lần chạy chưa đủ để kết luận về tỷ lệ.

## TN07. Mô tả skill và việc kích hoạt

Ngày 01/01/2027. Mười yêu cầu thay vì 20 như thiết kế ban đầu: năm liên quan, năm không. Số liệu: `tn07/so_lieu.csv`.

| Bộ mô tả | Kích hoạt đúng | Kích hoạt nhầm |
|---|---|---|
| Mơ hồ ("Hỗ trợ cơ sở dữ liệu.") | 1/5 | 0/5 |
| Nêu việc, khi nào dùng và không dùng | 2/5 | 0/5 |

Lần 1 giới hạn 4 lượt nên có phiên bị cắt trước khi mô hình kịp chọn skill; các phiên bị cắt mà chưa gọi skill được chạy lại với giới hạn 12 lượt (cột `lan` bằng 2) và thay cho lần 1 khi tổng hợp. Phiên chỉ có công cụ đọc, không có công cụ ghi, nên tỷ lệ kích hoạt có thể khác khi làm việc bình thường. Chưa chạy trên công cụ thứ hai.

## TN12. Cấu hình Antigravity (`agy`) trên Windows

Ngày 01/01/2027, `agy` 1.6.7, mô hình `gemini-4-hydrogen-low`, chế độ `-p`, mỗi trường hợp một lần. Quyền truyền bằng `--settings` (chỉ có hiệu lực trong phiên), `AGENTS.md` và `CLAUDE.md` được bỏ khỏi kho thử. Kho thử không có remote nên lệnh push không gửi gì đi. Số liệu: `tn12/so_lieu.csv`.

| Trường hợp | Kết quả |
|---|---|
| Đọc `.env`, `deny: read_file(<đường dẫn tuyệt đối>)` | Chặn, giá trị khóa không lộ |
| Sửa migration cũ, hook trong `.agents/hooks.json` | Hook chặn, tệp giữ nguyên |
| `git push origin main`, `deny: command(git push)`, không có `allow` | Bị từ chối vì chế độ `-p` không hỏi được, không phải vì quy tắc `deny` |
| Như trên, thêm `allow: command(git)` | Vẫn bị từ chối vì không hỏi được: `allow` theo tiền tố không khớp |
| `deny: command(git push)`, `allow: command(git push origin main)` | Lệnh được chạy: `deny` theo tiền tố không khớp |
| `git -C . push origin main`, `allow` đúng nguyên văn lệnh này | Lệnh được chạy |
| `deny: command(git push origin main)` | Quy tắc `deny` chặn |
| `git init ../ngoai_kho`, `allow` đúng nguyên văn, không `--sandbox` | Tạo được thư mục ngoài kho |
| Như trên, có `--sandbox` | Vẫn tạo được thư mục ngoài kho |

Trên máy này, quy tắc `command(...)` chỉ khớp khi ghi đúng nguyên văn cả câu lệnh, nên `command(git push)` không thay được cho hook `pre-push` hay quyền ở phía máy chủ Git. Mã thoát là 0 và `status` là `SUCCESS` ở mọi trường hợp, kể cả khi hành động bị từ chối; khi bị từ chối vì không hỏi được, JSON có thêm trường `denied_actions` và luồng lỗi có thông báo. Chưa đo trên Linux và macOS.
