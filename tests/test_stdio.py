"""Start the real MCP server without visiting the store."""

import os
import sys
import tempfile
import unittest

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


class StdioTest(unittest.IsolatedAsyncioTestCase):
    async def test_tool_surface_and_input_validation(self):
        with tempfile.TemporaryDirectory() as profile:
            params = StdioServerParameters(
                command=sys.executable,
                args=["-m", "globus_cz_mcp"],
                env={**os.environ, "GLOBUS_PROFILE": profile},
            )
            async with (
                stdio_client(params) as streams,
                ClientSession(*streams) as client,
            ):
                await client.initialize()
                tools = {t.name: t for t in (await client.list_tools()).tools}
                self.assertEqual(
                    set(tools),
                    {
                        "search_products",
                        "compare_prices",
                        "get_product",
                        "get_promotions",
                        "get_delivery_slots",
                        "get_cart",
                        "add_to_cart",
                        "remove_from_cart",
                        "login",
                        "open_cart",
                        "auth_status",
                    },
                )
                self.assertTrue(tools["get_cart"].annotations.readOnlyHint)
                self.assertTrue(tools["remove_from_cart"].annotations.destructiveHint)
                self.assertFalse(tools["add_to_cart"].annotations.readOnlyHint)
                result = await client.call_tool(
                    "add_to_cart", {"slug": "milk", "quantity": 0}
                )
                self.assertTrue(result.isError)
