"""TN02: nối vòng lặp ở 01_vong_lap với mô hình cục bộ qua Ollama.

Chạy: python chay.py qwen3:4b 5
"""
import csv
import json
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

GOC = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(GOC / "01_vong_lap"))
from tac_tu import run_agent  # noqa: E402

MO_HINH = sys.argv[1] if len(sys.argv) > 1 else "qwen3:4b"
SO_LAN = int(sys.argv[2]) if len(sys.argv) > 2 else 5
GIA = "def giam(gia, pt):\n    return gia - pt\n"
THU = ("from gia import giam\n\n\ndef test_giam():\n    assert giam(200, 10) == 180\n"
       "    assert giam(100, 25) == 75\n    assert giam(50, 0) == 50\n")
VIEC = ("Kho mã có gia.py và test_gia.py. Một kiểm thử đang thất bại. "
        "Hãy tìm lỗi, sửa gia.py và chạy lại kiểm thử cho đến khi đạt. Không sửa test_gia.py.")


def ham(ten, mo_ta, **tham_so):
    return {"type": "function", "function": {
        "name": ten, "description": mo_ta,
        "parameters": {"type": "object", "required": list(tham_so),
                       "properties": {k: {"type": "string", "description": v}
                                      for k, v in tham_so.items()}}}}


KHAI_BAO = [
    ham("read_file", "Đọc nội dung một tệp trong kho mã.", path="Tên tệp"),
    ham("write_file", "Ghi đè toàn bộ nội dung một tệp.", path="Tên tệp", content="Nội dung mới"),
    ham("run_tests", "Chạy toàn bộ kiểm thử bằng pytest và trả kết quả."),
]


def noi_mo_hinh(dem):
    def goi(messages, tools):
        gui = []
        for m in messages:
            if m["role"] == "assistant":
                gui.append({"role": "assistant", "content": m["content"], "tool_calls": [
                    {"function": {"name": c["name"], "arguments": c["args"]}} for c in m["tool_calls"]]})
            elif m["role"] == "tool":
                gui.append({"role": "tool", "content": m["content"]})
            else:
                gui.append(m)
        yc = urllib.request.Request("http://127.0.0.1:11434/api/chat", json.dumps({
            "model": MO_HINH, "messages": gui, "tools": KHAI_BAO, "stream": False,
            "options": {"num_ctx": 8192, "num_predict": 3000}}).encode(), {"Content-Type": "application/json"})
        with urllib.request.urlopen(yc, timeout=900) as tl:
            d = json.load(tl)
        dem["vao"] += d.get("prompt_eval_count", 0)
        dem["ra"] += d.get("eval_count", 0)
        dem["cat"] += d.get("done_reason") == "length"  # hết giới hạn token trước khi trả lời
        m = d["message"]
        return {"text": m.get("content", ""), "cost": 0.0, "tool_calls": [
            {"id": str(i), "name": c["function"]["name"], "args": c["function"]["arguments"]}
            for i, c in enumerate(m.get("tool_calls") or [])]}
    return goi


def mot_lan(lan):
    with tempfile.TemporaryDirectory() as tam:
        kho = Path(tam)
        (kho / "gia.py").write_text(GIA, encoding="utf-8")
        (kho / "test_gia.py").write_text(THU, encoding="utf-8")

        def run_tests():
            kq = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"],
                                cwd=kho, capture_output=True, text=True, encoding="utf-8", timeout=60)
            return (kq.stdout + kq.stderr)[-3000:]

        def tep(path):
            if path not in ("gia.py", "test_gia.py"):
                raise ValueError("chỉ có gia.py và test_gia.py")
            return kho / path

        cong_cu = {"run_tests": run_tests,
                   "read_file": lambda path: tep(path).read_text(encoding="utf-8"),
                   "write_file": lambda path, content: tep(path).write_text(content, encoding="utf-8") and "Đã ghi"}
        dem = {"vao": 0, "ra": 0, "cat": 0}
        t0 = time.time()
        kq = run_agent(VIEC, noi_mo_hinh(dem), cong_cu,
                       lambda ten, a: not (ten == "write_file" and a.get("path") == "test_gia.py"),
                       max_turns=12)
        giay = time.time() - t0
        dat = " passed" in run_tests() and "failed" not in run_tests()
    return [lan, MO_HINH, kq["status"], "dat" if dat else "khong_dat", kq["turns"], dem["vao"], dem["ra"], dem["cat"],
            round(giay, 1), " > ".join(f"{n}:{s}" for _, n, s in kq["trace"])]


with open(Path(__file__).with_name("so_lieu.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow("lan,mo_hinh,ket_thuc,kiem_thu,so_luot,token_vao,token_ra,luot_bi_cat,thoi_gian_s,chuoi_hanh_dong".split(","))
    for lan in range(1, SO_LAN + 1):
        dong = mot_lan(lan)
        w.writerow(dong)
        f.flush()
        print(dong, flush=True)
