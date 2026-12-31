# dot_bien.py : đưa lỗi cố ý vào mã rồi xem kiểm thử có phát hiện không
import pathlib, subprocess, sys

TEP = pathlib.Path("huy.py")
DOT_BIEN = [(">=", ">"), (">=", "<="), ("hours=2", "hours=3")]

goc = TEP.read_text(encoding="utf-8")
try:
    for cu, moi in DOT_BIEN:
        TEP.write_text(goc.replace(cu, moi, 1), encoding="utf-8")
        kq = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", sys.argv[1]],
                            capture_output=True)
        print(f"{cu} -> {moi}:", "phát hiện" if kq.returncode else "BỎ SÓT")
finally:
    TEP.write_text(goc, encoding="utf-8")
