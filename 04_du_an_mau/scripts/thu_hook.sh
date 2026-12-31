#!/usr/bin/env bash
# scripts/thu_hook.sh : kiểm thử hook bằng dữ liệu mẫu
set -u
H="hooks/chan.py claude"
G=$PWD
# Git Bash trên Windows: Python không hiểu đường dẫn dạng /d/..., cần D:/...
if command -v cygpath >/dev/null; then G=$(cygpath -m "$PWD"); fi
D="$G/src/main/resources/db/migration"
loi=0
thu() {  # tên, mã thoát mong đợi, đường dẫn
  printf '{"tool_input":{"file_path":"%s"}}' "$3" | python3 $H 2>/dev/null
  local ma=$?
  if [ "$ma" -eq "$2" ]; then echo "đạt   $1"
  else echo "SAI   $1: mã $ma, cần $2"; loi=1; fi
}
thu "sửa migration cũ"  2 "$D/V1__tao_bang_san.sql"
thu "tạo migration mới" 0 "$D/V2__them_cot.sql"
thu "sửa tệp khác"      0 "$G/README.md"
exit $loi
