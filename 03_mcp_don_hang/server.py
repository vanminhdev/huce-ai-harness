from typing import Annotated
from pydantic import Field
from mcp.server.mcpserver import MCPServer

DON = [{"ma": f"DH{i:03}", "email": f"khach{i % 7}@vidu.vn", "tong": i * 50000}
       for i in range(1, 61)]
KICH_THUOC = 20

server = MCPServer("don-hang")


@server.tool()
def tim_don_hang(
    tu_khoa: Annotated[str, Field(min_length=3, description="Mã đơn hoặc email")],
    trang: Annotated[int, Field(ge=1)] = 1,
) -> dict:
    """Tìm đơn hàng theo mã hoặc email khách. Chỉ đọc.
    Dùng khi cần tra cứu đơn. Không dùng để sửa hoặc hủy đơn."""
    khop = [d for d in DON if tu_khoa.lower() in (d["ma"] + " " + d["email"]).lower()]
    dau = (trang - 1) * KICH_THUOC
    ket_qua = khop[dau:dau + KICH_THUOC]
    con = len(khop) - dau - len(ket_qua)
    return {"don": ket_qua, "tong_so": len(khop),
            "trang_sau": trang + 1 if con > 0 else None}


if __name__ == "__main__":
    server.run()
