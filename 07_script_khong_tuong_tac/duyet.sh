#!/usr/bin/env bash
# duyet.sh <claude|codex> : duyệt thay đổi so với nhánh chính, chỉ đọc.
# Mã thoát: 0 đạt, 1 có phát hiện, 2 phiên lỗi hoặc kết quả sai định dạng.
set -uo pipefail
o=$(cd "$(dirname "$0")" && pwd)
yeu_cau="Đọc thay đổi bằng lệnh git diff origin/main...HEAD, đối chiếu với
đặc tả trong docs/dac-ta/. Chỉ báo vấn đề ảnh hưởng đến tính đúng đắn hoặc
bảo mật. Bỏ qua phong cách viết. Không sửa tệp."

case "${1:-}" in
  claude)
    tho=$(claude -p "$yeu_cau" --permission-mode dontAsk \
      --allowedTools "Read,Grep,Glob,Bash(git diff *)" \
      --max-turns 30 --max-budget-usd 1 --output-format json \
      --json-schema "$(cat "$o/duyet.schema.json")") || exit 2
    jq -e '.is_error == false' <<<"$tho" >/dev/null || exit 2
    kq=$(jq -ec '.structured_output // empty' <<<"$tho") || exit 2 ;;
  codex)
    kq=$(codex exec --sandbox read-only \
      --output-schema "$o/duyet.schema.json" "$yeu_cau") || exit 2 ;;
  *) echo "Cách dùng: duyet.sh <claude|codex>" >&2; exit 2 ;;
esac

jq -e 'has("ket_luan") and has("phat_hien")' <<<"$kq" >/dev/null 2>&1 || exit 2
jq -r '.phat_hien[] | "\(.tep):\(.dong) \(.van_de)"' <<<"$kq"
[ "$(jq -r '.ket_luan' <<<"$kq")" = "dat" ]
