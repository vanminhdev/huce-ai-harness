"""Hook PreToolUse cho Bash: chặn khi chuỗi lệnh có từ push."""
import json, re, sys

lenh = json.load(sys.stdin).get("tool_input", {}).get("command", "")
if re.search(r"\bpush\b", lenh):
    print("Dự án không cho tác tử đẩy mã.", file=sys.stderr)
    sys.exit(2)
