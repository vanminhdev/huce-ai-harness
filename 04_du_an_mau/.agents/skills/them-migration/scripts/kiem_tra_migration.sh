#!/usr/bin/env bash
# scripts/kiem_tra_migration.sh : kiểm tra tên và số phiên bản
set -euo pipefail
cd "${1:-src/main/resources/db/migration}"
loi=0
for t in *.sql; do
  if ! [[ $t =~ ^V[0-9]+__[a-z0-9_]+\.sql$ ]]; then
    echo "$t: tên phải theo dạng V<số>__<mô_tả>.sql"; loi=1
  fi
done
trung=$(ls V*__*.sql | sed -E 's/^V([0-9]+)__.*/\1/' | sort | uniq -d)
if [ -n "$trung" ]; then echo "Trùng số phiên bản: $trung"; loi=1; fi
exit $loi
