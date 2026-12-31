#!/usr/bin/env bash
# Hook pre-push của Git: chặn ở tầng Git, không phụ thuộc cách viết lệnh. Không gọi mô hình.
set -u
t=$(mktemp -d); trap 'rm -rf "$t"' EXIT
git init -q --bare "$t/remote.git"; git init -q -b main "$t/kho"; cd "$t/kho"
git config user.name thu; git config user.email thu@vidu.invalid; git config alias.day push
git remote add origin ../remote.git
echo 'git push origin main' > dua_len.sh; git add .; git commit -qm dau
printf '#!/bin/sh\necho "Người phát triển tự đẩy mã." >&2\nexit 1\n' > .git/hooks/pre-push; chmod +x .git/hooks/pre-push
thu() {
  "$@" >/dev/null 2>&1
  if git -C ../remote.git rev-parse -q --verify main >/dev/null; then kq="đẩy được"; git -C ../remote.git update-ref -d refs/heads/main
  else kq="không đẩy được"; fi
  echo "$* : $kq"
}
thu git push origin main
thu git -C . push origin main
thu sh -c "git push origin main"
thu git day origin main
thu bash dua_len.sh
thu git push --no-verify origin main
