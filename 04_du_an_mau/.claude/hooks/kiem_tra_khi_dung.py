# .claude/hooks/kiem_tra_khi_dung.py : không cho kết thúc khi kiểm tra còn lỗi
import json, os, shutil, subprocess, sys

data = json.load(sys.stdin)
goc = os.environ.get("CLAUDE_PROJECT_DIR", data.get("cwd", "."))
# Trên Windows, gọi tên "bash" trần sẽ mở bash của WSL thay vì Git Bash.
kq = subprocess.run([shutil.which("bash") or "bash", "scripts/kiem_tra.sh"], cwd=goc,
                    capture_output=True, text=True, encoding="utf-8")
if kq.returncode == 0:
    sys.exit(0)
if data.get("stop_hook_active"):
    print("Kiểm tra vẫn lỗi sau khi đã yêu cầu sửa.", file=sys.stderr)
    sys.exit(1)  # không chặn nữa, trả quyền cho người dùng
cuoi = (kq.stdout + kq.stderr).splitlines()[-30:]
print("Kiểm tra chưa đạt, hãy sửa rồi chạy lại:\n" + "\n".join(cuoi),
      file=sys.stderr)
sys.exit(2)
