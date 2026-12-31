"""Kiểm thử vòng lặp tác tử bằng mô hình giả lập (không gọi mạng)."""
from tac_tu import execute, run_agent

GIA_SAI = "def giam(gia, pt):\n    return gia - pt\n"
GIA_DUNG = "def giam(gia, pt):\n    return gia * (100 - pt) // 100\n"


def mo_hinh_gia(kich_ban):
    """Trả lần lượt các câu trả lời soạn sẵn: (văn bản, [(công cụ, tham số)])."""
    luot = iter(enumerate(kich_ban, 1))

    def goi(messages, tools):
        so, (text, calls) = next(luot)
        return {"text": text, "cost": 0.01,
                "tool_calls": [{"id": f"{so}.{i}", "name": n, "args": a}
                               for i, (n, a) in enumerate(calls)]}
    return goi


def bo_cong_cu():
    tep = {"gia.py": GIA_SAI}

    def run_tests():
        ns = {}
        exec(tep["gia.py"], ns)
        kq = ns["giam"](200, 10)
        return "1 passed" if kq == 180 else f"FAILED: giam(200, 10) = {kq}, cần 180"

    def write_file(path, content):
        tep[path] = content
        return "Đã ghi " + path

    return {"run_tests": run_tests, "write_file": write_file,
            "read_file": lambda path: tep[path]}


def cho_phep(name, args):
    return not (name == "write_file" and args["path"].startswith("test_"))


def test_sua_loi_giam_gia():
    kq = run_agent("Sửa lỗi giảm giá", mo_hinh_gia([
        ("", [("run_tests", {})]),
        ("", [("read_file", {"path": "gia.py"})]),
        ("", [("write_file", {"path": "test_gia.py", "content": ""})]),
        ("", [("write_file", {"path": "gia.py", "content": GIA_DUNG})]),
        ("", [("run_tests", {})]),
        ("Đã sửa, kiểm thử đạt.", []),
    ]), bo_cong_cu(), cho_phep)
    assert kq["status"] == "done" and kq["turns"] == 6
    assert kq["trace"] == [(1, "run_tests", "ok"), (2, "read_file", "ok"),
                           (3, "write_file", "denied"), (4, "write_file", "ok"),
                           (5, "run_tests", "ok")]


def test_gioi_han():
    lap = [("", [("run_tests", {})])] * 99
    assert run_agent("x", mo_hinh_gia(lap), bo_cong_cu(), cho_phep,
                     max_turns=5)["status"] == "max_turns"
    assert run_agent("x", mo_hinh_gia(lap), bo_cong_cu(), cho_phep,
                     max_turns=99, max_cost=0.1)["status"] == "budget"


def test_bao_cat():
    kq = execute({"name": "f", "args": {}}, {"f": lambda: "a" * 9000}, lambda *a: True)
    assert kq["content"].endswith("[Đã cắt, còn 1000 ký tự]")
