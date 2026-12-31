# Đặt sân
- Kiểm tra: `bash scripts/kiem_tra.sh`. Chỉ báo xong khi lệnh thoát với mã 0.
- Tiền lưu bằng số nguyên, đơn vị đồng. Thời gian lưu `timestamptz`, hiển thị giờ Việt Nam.
- Không sửa migration đã có; đổi lược đồ thì dùng skill `them-migration`.
- Dữ liệu của khách khác: trả 404, không trả 403.
- Kiểm thử mâu thuẫn với đặc tả trong `docs/dac-ta/`: dừng và hỏi.
