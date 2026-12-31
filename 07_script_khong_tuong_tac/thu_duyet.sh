#!/usr/bin/env bash
# Kiểm thử phần xử lý kết quả của duyet.sh bằng lệnh claude và codex giả lập.
set -u
o=$(cd "$(dirname "$0")" && pwd); tam=$(mktemp -d); trap 'rm -rf "$tam"' EXIT
loi=0
thu() {  # tên, công cụ, đầu ra giả lập, mã thoát mong đợi
  printf '#!/bin/sh\ncat "%s/ra"\n' "$tam" > "$tam/$2"; chmod +x "$tam/$2"
  printf '%s' "$3" > "$tam/ra"
  PATH="$tam:$PATH" bash "$o/duyet.sh" "$2" >/dev/null; local ma=$?
  if [ $ma -eq "$4" ]; then echo "đạt   $1"; else echo "SAI   $1: $ma, cần $4"; loi=1; fi
}
dat='{"ket_luan":"dat","phat_hien":[]}'
hong='{"ket_luan":"khong_dat","phat_hien":[{"tep":"a","dong":1,"van_de":"x","cach_tai_hien":"y"}]}'
thu "claude đạt"             claude "{\"is_error\":false,\"structured_output\":$dat}" 0
thu "claude có phát hiện"    claude "{\"is_error\":false,\"structured_output\":$hong}" 1
thu "claude lỗi API"         claude '{"is_error":true,"subtype":"success","result":"401"}' 2
thu "claude thiếu kết quả"   claude '{"is_error":false,"result":"xong"}' 2
thu "codex đạt"              codex  "$dat" 0
thu "codex có phát hiện"     codex  "$hong" 1
thu "codex sai định dạng"    codex  'Không có vấn đề.' 2
exit $loi
