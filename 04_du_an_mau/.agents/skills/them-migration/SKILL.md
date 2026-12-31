---
name: them-migration
description: Tạo migration Flyway mới cho PostgreSQL. Dùng khi thay đổi
  bảng, cột, chỉ mục hoặc ràng buộc. Không dùng cho dữ liệu mẫu.
---
1. Đọc số phiên bản lớn nhất trong `src/main/resources/db/migration`.
2. Tạo tệp `V<số kế tiếp>__<mô_tả>.sql`. Không sửa tệp đã có, vì Flyway
   so mã băm và sẽ dừng khởi động.
3. Cột NOT NULL trên bảng có dữ liệu: thêm cột cho phép NULL, cập nhật,
   rồi đặt NOT NULL trong cùng tệp.
4. Chạy `scripts/kiem_tra_migration.sh` của skill này và sửa đến khi đạt.
