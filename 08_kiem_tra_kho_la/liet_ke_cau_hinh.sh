#!/usr/bin/env bash
# liet_ke_cau_hinh.sh <thư mục> : liệt kê tệp có thể điều khiển tác tử.
# Chỉ đọc. Chạy trước khi mở một kho mã lạ bằng công cụ có tác tử.
set -euo pipefail
cd "${1:?Cần đường dẫn kho mã}"
echo "== Tệp cấu hình và chỉ dẫn"
find . -path ./.git -prune -o \( \
    -path '*/.claude/*' -o -path '*/.codex/*' -o -path '*/.agents/*' \
    -o -path '*/.gemini/*' -o -name .mcp.json -o -name mcp_config.json \
    -o -name AGENTS.md -o -name CLAUDE.md -o -name GEMINI.md \
  \) -type f -print | sort
echo "== Dòng khai báo lệnh, địa chỉ, biến môi trường"
grep -rnE '"(command|url|env)"|^ *(command|url) *=' \
  --include=settings*.json --include=hooks.json --include=.mcp.json \
  --include=mcp_config.json --include=config.toml . 2>/dev/null || true
echo "== Ký tự ẩn trong tệp chỉ dẫn"
grep -rlP '[\x{200B}-\x{200F}\x{202A}-\x{202E}\x{2060}-\x{2064}\x{E0000}-\x{E007F}]' \
  --include='*.md' . 2>/dev/null || echo "không có"
