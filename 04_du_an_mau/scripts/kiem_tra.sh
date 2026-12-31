#!/usr/bin/env bash
# Một lệnh kiểm tra dùng chung cho người, tác tử, hook và CI.
set -euo pipefail
cd "$(dirname "$0")/.."
bash scripts/thu_hook.sh
bash .agents/skills/them-migration/scripts/kiem_tra_migration.sh
if [ -f khoa.sha256 ]; then sha256sum --check --quiet khoa.sha256; fi
if [ -x ./mvnw ]; then ./mvnw -q verify; fi
echo "Kiểm tra đạt"
