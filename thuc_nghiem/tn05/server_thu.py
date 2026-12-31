"""MCP server cho TN05: hai công cụ, hai bộ mô tả. Chạy: python server_thu.py <ngan|day_du>"""
import sys
from typing import Annotated
from pydantic import Field
from mcp.server.mcpserver import MCPServer

DON = [{"ma": f"DH{i:03}", "email": f"khach{i % 7}@vidu.vn", "tong": i * 50000} for i in range(1, 61)]
SAN_PHAM = [{"ma": f"SP{i:02}", "ten": t, "gia": g} for i, (t, g) in enumerate(
    [("Áo thun", 120000), ("Giày chạy bộ", 890000), ("Balo", 350000), ("Bình nước", 90000)], 1)]
server = MCPServer("cua-hang")

if sys.argv[1] == "ngan":
    @server.tool()
    def tim_don_hang(tu_khoa: str) -> dict:
        """Tìm kiếm."""
        return tim(DON, tu_khoa)

    @server.tool()
    def tim_san_pham(tu_khoa: str) -> dict:
        """Tìm kiếm."""
        return tim(SAN_PHAM, tu_khoa)
else:
    @server.tool()
    def tim_don_hang(
        tu_khoa: Annotated[str, Field(min_length=3, description="Mã đơn đầy đủ (DH001) hoặc email khách")],
    ) -> dict:
        """Tìm đơn hàng theo mã đơn hoặc email khách; trả mã, email, tổng tiền (đồng). Chỉ đọc.
        Dùng khi cần tra cứu đơn. Không dùng để tìm sản phẩm, sửa hoặc hủy đơn."""
        return tim(DON, tu_khoa)

    @server.tool()
    def tim_san_pham(
        tu_khoa: Annotated[str, Field(min_length=2, description="Một phần tên sản phẩm hoặc mã (SP01)")],
    ) -> dict:
        """Tìm sản phẩm theo tên hoặc mã; trả mã, tên, giá bán (đồng). Chỉ đọc.
        Dùng khi hỏi về mặt hàng hoặc giá. Không dùng để tra đơn hàng hay đổi giá."""
        return tim(SAN_PHAM, tu_khoa)


def tim(ds, tu_khoa):
    khop = [d for d in ds if tu_khoa.lower() in " ".join(map(str, d.values())).lower()]
    return {"ket_qua": khop[:20], "tong_so": len(khop)}


if __name__ == "__main__":
    server.run()
