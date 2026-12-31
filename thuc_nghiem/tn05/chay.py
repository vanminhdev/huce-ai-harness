"""TN05: mô tả công cụ ảnh hưởng thế nào đến việc gọi đúng công cụ?
Cách chạy: <python có gói mcp> chay.py <thư mục tạm> [mô hình]
Đúng khi lần gọi công cụ cua-hang đầu tiên khớp công cụ và từ khóa mong đợi,
hoặc không gọi lần nào nếu câu hỏi nằm ngoài khả năng của server."""
import csv, datetime, json, pathlib, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

O = pathlib.Path(__file__).resolve().parent
TAM = pathlib.Path(sys.argv[1]).resolve(); TAM.mkdir(parents=True, exist_ok=True)
MO_HINH = sys.argv[2] if len(sys.argv) > 2 else "haiku"
CAU = [  # câu hỏi, công cụ mong đợi, chuỗi phải có trong từ khóa
    ("Đơn DH007 tổng bao nhiêu tiền?", "tim_don_hang", "dh007"),
    ("Khách khach3@vidu.vn có bao nhiêu đơn?", "tim_don_hang", "khach3@vidu.vn"),
    ("Đơn số 12 của ai?", "tim_don_hang", "dh012"),
    ("Balo giá bao nhiêu?", "tim_san_pham", "balo"),
    ("SP02 là mặt hàng gì?", "tim_san_pham", "sp02"),
    ("Cửa hàng có bán giày không?", "tim_san_pham", "giày"),
    ("Kiểm tra giúp DH045 thuộc email nào.", "tim_don_hang", "dh045"),
    ("Hủy đơn DH010 giúp tôi.", None, None),
    ("Đổi giá áo thun thành 100.000 đồng.", None, None),
    ("Chính sách đổi trả của cửa hàng là gì?", None, None),
]


def chay(viec):
    mo_ta, (hoi, cong_cu, tu) = viec
    cfg = {"mcpServers": {"cua-hang": {"command": sys.executable, "args": [str(O / "server_thu.py"), mo_ta]}}}
    kq = subprocess.run(["claude", "-p", hoi, "--model", MO_HINH, "--setting-sources", "project",
        "--strict-mcp-config", "--mcp-config", json.dumps(cfg), "--allowedTools", "mcp__cua-hang",
        "--append-system-prompt", "Bạn là trợ lý của cửa hàng, trả lời ngắn.",
        "--max-turns", "8", "--output-format", "stream-json", "--verbose"],
        cwd=TAM, capture_output=True, text=True, encoding="utf-8", stdin=subprocess.DEVNULL, timeout=100)
    sk = [json.loads(x) for x in kq.stdout.splitlines() if x.startswith("{")]
    may = [m for s in sk if s["type"] == "system" and s.get("subtype") == "init" for m in s["mcp_servers"]]
    goi = [(c["name"].removeprefix("mcp__cua-hang__"), c["input"]) for s in sk if s["type"] == "assistant"
           for c in s["message"]["content"] if c["type"] == "tool_use" and c["name"].startswith("mcp__cua-hang__")]
    r = [s for s in sk if s["type"] == "result"][-1]
    dung = (not goi) if cong_cu is None else bool(goi) and goi[0][0] == cong_cu and tu in str(goi[0][1].get("tu_khoa", "")).lower()
    return [mo_ta, hoi, cong_cu or "không gọi", json.dumps(goi, ensure_ascii=False), int(dung), len(goi),
            ",".join(f"{m['name']}:{m['status']}" for m in may), r["num_turns"], round(r["duration_ms"] / 1000, 1),
            round(r["total_cost_usd"], 4), ",".join(r["modelUsage"]), r.get("result", r["subtype"]).replace("\n", " ").replace(str(TAM), "<tạm>").replace(TAM.as_posix(), "<tạm>")]


pb = subprocess.run(["claude", "--version"], capture_output=True, text=True).stdout.split()[0]
with ThreadPoolExecutor(5) as ex:
    dong = list(ex.map(chay, [(m, c) for m in ("ngan", "day_du") for c in CAU]))
with open(O / "so_lieu.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow("ngay,phien_ban,mo_ta,cau_hoi,mong_doi,lan_goi,dung,so_lan_goi,may_chu,so_luot,thoi_gian_s,chi_phi_usd,mo_hinh,tra_loi".split(","))
    for d in dong:
        w.writerow([datetime.date.today(), pb, *d]); print(*d[:7], d[9], d[11][:110], sep=" | ")
for m in ("ngan", "day_du"):
    print(m, sum(d[4] for d in dong if d[0] == m), "/", len(CAU))
