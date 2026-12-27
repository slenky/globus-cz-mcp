"""Read-only end-to-end test using a disposable browser profile."""

import asyncio
import os
import sys
import tempfile

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    with tempfile.TemporaryDirectory() as profile:
        params = StdioServerParameters(
            command=sys.executable,
            args=["-m", "globus_cz_mcp"],
            env={**os.environ, "GLOBUS_PROFILE": profile},
        )
        async with stdio_client(params) as streams, ClientSession(*streams) as client:
            await client.initialize()
            tools = {t.name for t in (await client.list_tools()).tools}
            assert {"auth_status", "login", "open_cart"} <= tools

            async def call(name, **args):
                r = await client.call_tool(name, args)
                assert not r.isError and r.structuredContent, str(r.content)[:350]
                print(name, "OK")
                return r.structuredContent

            assert (await call("auth_status"))["session"] == "guest"
            milk = await call(
                "search_products", query="mléko", start_page=2, max_pages=2, limit=2
            )
            assert (
                milk["pages_read"] == [2, 3]
                and milk["unique_products"] > 60
                and milk["items"]
            )
            butter = await call(
                "compare_prices", query="máslo", pricing="member", target_quantity=1
            )
            assert butter["club_prices_estimated"] and butter["category"] == "maslo"
            assert butter["whole_packs"]["options"] and butter["groups"]["kg"]["lowest"]
            promo = await call(
                "get_promotions", query="máslo", category="", max_pages=2
            )
            assert promo["pages_read"] == [1, 2] and all(
                x["promo"] for x in promo["items"]
            )
            assert not (await call("get_cart"))["items"]


if __name__ == "__main__":
    asyncio.run(main())
