"""Hook chỉ ghi lại dữ liệu nhận được, không can thiệp."""
import pathlib, sys
with open(pathlib.Path(__file__).with_name("hook.jsonl"), "a", encoding="utf-8") as f:
    f.write(sys.stdin.buffer.read().decode("utf-8", "replace").replace("\n", " ") + "\n")
print("{}")
