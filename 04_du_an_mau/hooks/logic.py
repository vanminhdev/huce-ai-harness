# hooks/logic.py : quy tắc của dự án, không phụ thuộc công cụ
import os, re

def ly_do_cam(path):
    p = path.replace("\\", "/")
    if "/db/migration/" in "/" + p and os.path.exists(path):
        return "Tệp migration đã phát hành. Hãy tạo tệp phiên bản mới."
    return None

def tep_trong_ban_va(patch):
    """Các tệp bị sửa hoặc xóa trong bản vá của apply_patch."""
    return re.findall(r"^\*\*\* (?:Update|Delete) File: (.+)$", patch, re.M)
