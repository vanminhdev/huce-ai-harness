#!/usr/bin/env bash
# chay_agy.sh "<yêu cầu>" : mã thoát 0 khi phiên thành công và không có cảnh báo,
# 1 khi có nội dung ở luồng lỗi (gồm hành động không hỏi được), 2 khi phiên lỗi.
set -uo pipefail
loi=$(mktemp); trap 'rm -f "$loi"' EXIT
kq=$(agy -p "$1" --output-format json --print-timeout 15m 2>"$loi") || exit 2
[ "$(jq -r '.status' <<<"$kq")" = "SUCCESS" ] || exit 2
jq -r '.response' <<<"$kq"
if [ -s "$loi" ]; then cat "$loi" >&2; exit 1; fi
