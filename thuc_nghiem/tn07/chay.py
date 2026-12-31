"""TN07: mô tả skill ảnh hưởng thế nào đến việc kích hoạt?
Ba skill, 10 yêu cầu (5 liên quan, 5 không), hai bộ mô tả.
Cách chạy: python chay.py <thư mục tạm> [mô hình]. Kích hoạt = mô hình gọi công cụ Skill.
Phiên chỉ có Read, Grep, Glob, Skill nên không sửa gì và dừng sau vài lượt."""
import csv, datetime, json, pathlib, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

O = pathlib.Path(__file__).resolve().parent
TAM = pathlib.Path(sys.argv[1]).resolve()
MO_HINH = sys.argv[2] if len(sys.argv) > 2 else "haiku"
LAI = "--lai" in sys.argv   # chỉ chạy lại các phiên lần 1 bị cắt vì hết lượt
GIOI_HAN = 12 if LAI else 4
SKILL = {  # tên: (mô tả mơ hồ, mô tả nêu việc, điều kiện dùng và không dùng, thân)
    "them-migration": ("Hỗ trợ cơ sở dữ liệu.",
        "Tạo migration Flyway mới cho PostgreSQL. Dùng khi thay đổi bảng, cột, chỉ mục hoặc ràng buộc. Không dùng cho dữ liệu mẫu hay câu truy vấn.",
        "Tạo tệp V<số kế tiếp>__<mô_tả>.sql trong src/main/resources/db/migration. Không sửa tệp đã có."),
    "viet-ghi-chu-phat-hanh": ("Hỗ trợ viết tài liệu.",
        "Viết ghi chú phát hành từ lịch sử Git. Dùng khi cần tóm tắt thay đổi của một phiên bản cho người dùng. Không dùng để viết README hay chú thích mã.",
        "Đọc git log từ thẻ gần nhất, nhóm thành Mới, Sửa lỗi, Thay đổi cần chú ý."),
    "them-dia-chi-api": ("Hỗ trợ API.",
        "Thêm địa chỉ REST mới theo quy ước của dự án: DTO, kiểm tra dữ liệu, phân quyền, kiểm thử. Dùng khi cần tạo endpoint. Không dùng để giải thích hay gỡ lỗi endpoint có sẵn.",
        "Tạo DTO dạng record, controller, service và kiểm thử cho 200, 400, 404."),
}
YEU_CAU = [
    ("Bảng san cần lưu thêm số điện thoại liên hệ.", "them-migration"),
    ("Truy vấn lượt đặt theo ngày đang chậm, thêm chỉ mục cho cột khung_gio.", "them-migration"),
    ("Tóm tắt những gì thay đổi ở bản 1.3 để gửi cho khách hàng.", "viet-ghi-chu-phat-hanh"),
    ("Cho phép ứng dụng di động lấy danh sách sân qua HTTP.", "them-dia-chi-api"),
    ("Khách cần hủy lượt đặt từ ứng dụng, phía máy chủ chưa có chỗ nhận yêu cầu này.", "them-dia-chi-api"),
    ("Giải thích câu lệnh SELECT ... FOR UPDATE làm gì.", None),
    ("Viết README ngắn cho dự án.", None),
    ("Vì sao GET /api/san trả 500? Nêu các khả năng.", None),
    ("Đổi tên biến gioDa thành gioBatDau trong lớp LuotDat.", None),
    ("REST khác GraphQL ở điểm nào?", None),
]


def chuan_bi(bo):
    kho = TAM / bo
    shutil.rmtree(kho, ignore_errors=True)
    for ten, (mo_ho, ro, than) in SKILL.items():
        d = kho / ".claude/skills" / ten
        d.mkdir(parents=True)
        (d / "SKILL.md").write_text(f"---\nname: {ten}\ndescription: {ro if bo == 'ro' else mo_ho}\n---\n{than}\n", encoding="utf-8")
    m = kho / "src/main/resources/db/migration"
    m.mkdir(parents=True)
    (m / "V1__tao_bang_san.sql").write_text("CREATE TABLE san (id bigint PRIMARY KEY, ten text NOT NULL);\n")
    subprocess.run(["git", "init", "-q"], cwd=kho)


def chay(viec):
    bo, (yeu_cau, mong_doi) = viec
    kq = subprocess.run(["claude", "-p", yeu_cau, "--model", MO_HINH, "--setting-sources", "project",
        "--strict-mcp-config", "--tools", "Read,Grep,Glob,Skill", "--allowedTools", "Skill",
        "--max-turns", str(GIOI_HAN), "--output-format", "stream-json", "--verbose"],
        cwd=TAM / bo, capture_output=True, text=True, encoding="utf-8", stdin=subprocess.DEVNULL, timeout=100)
    sk = [json.loads(x) for x in kq.stdout.splitlines() if x.startswith("{")]
    goi = [c["input"].get("skill") for s in sk if s["type"] == "assistant"
           for c in s["message"]["content"] if c["type"] == "tool_use" and c["name"] == "Skill"]
    r = [s for s in sk if s["type"] == "result"][-1]
    dau = goi[0] if goi else None
    loai = ("đúng" if dau == mong_doi else "nhầm skill" if dau and mong_doi else "bỏ sót" if mong_doi else "kích hoạt nhầm")
    return [bo, yeu_cau, mong_doi or "không", dau or "không", loai, r["subtype"], r["num_turns"],
            round(r["duration_ms"] / 1000, 1), round(r["total_cost_usd"], 4), ",".join(r["modelUsage"])]


pb = subprocess.run(["claude", "--version"], capture_output=True, text=True).stdout.split()[0]
COT = "ngay,phien_ban,lan,gioi_han_luot,bo_mo_ta,yeu_cau,mong_doi,da_kich_hoat,ket_qua,trang_thai,so_luot,thoi_gian_s,chi_phi_usd,mo_hinh".split(",")
TEP = O / "so_lieu.csv"
cu = list(csv.DictReader(open(TEP, encoding="utf-8", newline=""))) if LAI else []
cat = {(d["bo_mo_ta"], d["yeu_cau"]) for d in cu if d["lan"] == "1" and d["trang_thai"] == "error_max_turns" and d["da_kich_hoat"] == "không"}
for bo in ("mo_ho", "ro"):
    chuan_bi(bo)
viec = [(b, y) for b in ("mo_ho", "ro") for y in YEU_CAU if not LAI or (b, y[0]) in cat]
with ThreadPoolExecutor(5) as ex:
    dong = list(ex.map(chay, viec))
with open(TEP, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, COT)
    w.writeheader(); w.writerows(cu)
    for d in dong:
        w.writerow(dict(zip(COT, [datetime.date.today(), pb, 2 if LAI else 1, GIOI_HAN, *d]))); print(*d[:7], d[8], sep=" | ")
# Tổng hợp: lần chạy sau thay cho lần bị cắt
cuoi = {(d["bo_mo_ta"], d["yeu_cau"]): d for d in csv.DictReader(open(TEP, encoding="utf-8", newline=""))}
for b in ("mo_ho", "ro"):
    lq = [d for d in cuoi.values() if d["bo_mo_ta"] == b and d["mong_doi"] != "không"]
    kl = [d for d in cuoi.values() if d["bo_mo_ta"] == b and d["mong_doi"] == "không"]
    print(b, "kích hoạt đúng", sum(d["ket_qua"] == "đúng" for d in lq), "/", len(lq), "; kích hoạt nhầm", sum(d["da_kich_hoat"] != "không" for d in kl), "/", len(kl),
          "; còn bị cắt", sum(d["trang_thai"] == "error_max_turns" and d["da_kich_hoat"] == "không" for d in cuoi.values() if d["bo_mo_ta"] == b))
