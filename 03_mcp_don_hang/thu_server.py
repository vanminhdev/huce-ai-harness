import asyncio, json
from mcp import Client
from server import server

async def main():
    async with Client(server) as client:
        kq = await client.call_tool("tim_don_hang", {"tu_khoa": "DH0"})
        dl = json.loads(kq.content[0].text)
        print(dl["tong_so"], dl["trang_sau"])
        loi = await client.call_tool("tim_don_hang", {"tu_khoa": "D"})
        print(loi.is_error)

asyncio.run(main())
