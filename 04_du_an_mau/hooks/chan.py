# hooks/chan.py <claude|codex|antigravity>
import json, sys
from logic import ly_do_cam, tep_trong_ban_va

cong_cu, data = sys.argv[1], json.load(sys.stdin)
if cong_cu == "claude":
    paths = [data.get("tool_input", {}).get("file_path", "")]
elif cong_cu == "codex":
    paths = tep_trong_ban_va(data.get("tool_input", {}).get("command", ""))
else:
    args = data.get("toolCall", {}).get("args", {})
    paths = [str(v) for k, v in args.items() if "path" in k.lower()]

ly_do = next((r for r in map(ly_do_cam, filter(None, paths)) if r), None)
if cong_cu == "antigravity":
    print(json.dumps({"decision": "deny", "reason": ly_do} if ly_do else {}))
elif ly_do:
    print(ly_do, file=sys.stderr)
    sys.exit(2)
