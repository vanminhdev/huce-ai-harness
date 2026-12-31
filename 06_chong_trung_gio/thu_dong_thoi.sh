#!/usr/bin/env bash
# Hai giao dịch cùng xác nhận một khung giờ: đúng một giao dịch thành công.
# Cần biến PG* trỏ tới một cơ sở dữ liệu THỬ NGHIỆM trống.
set -euo pipefail
cd "$(dirname "$0")"
psql -q -v ON_ERROR_STOP=1 -c 'DROP TABLE IF EXISTS luot_dat' -f luot_dat.sql 2>/dev/null
dat() {
  psql -q -v ON_ERROR_STOP=1 >/dev/null 2>&1 <<SQL
BEGIN;
INSERT INTO luot_dat (san_id, khach_id, khung_gio, trang_thai)
VALUES (1, $1, '[2027-01-05 18:00+07,2027-01-05 19:00+07)', 'xac_nhan');
SELECT pg_sleep(0.5);
COMMIT;
SQL
}
dat 1 & p1=$!
dat 2 & p2=$!
thanh_cong=0
wait $p1 && thanh_cong=$((thanh_cong + 1)) || true
wait $p2 && thanh_cong=$((thanh_cong + 1)) || true
so_dong=$(psql -At -c 'SELECT count(*) FROM luot_dat')
echo "giao dịch thành công: $thanh_cong, số bản ghi: $so_dong"
[ "$thanh_cong" -eq 1 ] && [ "$so_dong" -eq 1 ]
