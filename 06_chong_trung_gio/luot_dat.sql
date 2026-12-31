CREATE EXTENSION IF NOT EXISTS btree_gist;
CREATE TABLE luot_dat (
  id         bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  san_id     bigint NOT NULL,
  khach_id   bigint NOT NULL,
  khung_gio  tstzrange NOT NULL,
  trang_thai text NOT NULL DEFAULT 'cho'
             CONSTRAINT ck_luot_dat_trang_thai
             CHECK (trang_thai IN ('cho', 'xac_nhan', 'huy')),
  CONSTRAINT ex_luot_dat_khong_chong
    EXCLUDE USING gist (san_id WITH =, khung_gio WITH &&)
    WHERE (trang_thai = 'xac_nhan')
);
