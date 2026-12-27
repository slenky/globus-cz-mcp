import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from globus_cz_mcp.catalog import compare, norm, parse_card, path, plan, select
from globus_cz_mcp.server import (
    add_to_cart,
    cart_summary,
    profile_lock,
    route,
    session_state,
)

BUTTER = (
    "tatra",
    "200 g\n/ 1 kg\nTatra Máslo",
    {
        "available": True,
        "prices": [
            ("before", "49\n90\nKč"),
            ("public", "34\n90"),
            ("club", "29\n90"),
            ("unit", "174\n50"),
            ("unit", "149\n50"),
        ],
    },
)
PLAIN = (
    "milkpol",
    "250 g\n/ 1 kg\nMilkpol Máslo",
    {"available": True, "prices": [("public", "36\n90"), ("unit", "147\n60")]},
)


class StoreTests(unittest.TestCase):
    def test_estimated_cart(self):
        text = "Hodnota košíku\n\ncca 1\xa0234,56\xa0Kč\nRezervováno do vyzvednutí\n1 300,00 Kč"
        self.assertEqual(
            cart_summary(text), {"subtotal": "1\xa0234,56\xa0Kč", "estimated": True}
        )
        self.assertEqual(
            cart_summary("Hodnota košíku\n49,90 Kč"),
            {"subtotal": "49,90 Kč", "estimated": False},
        )
        self.assertIsNone(cart_summary("Celkem vč. DPH")["subtotal"])

    def test_delivery_note_does_not_replace_name(self):
        card = (PLAIN[0], PLAIN[1] + "\nDostupné: úterý - neděle", PLAIN[2])
        self.assertEqual(parse_card(card)["name"], "Milkpol Máslo")

    def test_loyalty(self):
        a, b = parse_card(BUTTER), parse_card(BUTTER, True)
        self.assertEqual(
            (a["price_czk"], a["czk_per_unit"], a["saving_czk"]), (34.9, 174.5, 15)
        )
        self.assertEqual(
            (b["price_czk"], b["czk_per_unit"], b["saving_czk"]), (29.9, 149.5, 20)
        )

    def test_member_only_card(self):
        card = (
            *BUTTER[:2],
            {
                "available": True,
                "clubTag": True,
                "prices": [
                    ("before", "49.90"),
                    ("public", "29.90"),
                    ("public", "149.50"),
                ],
            },
        )
        self.assertIsNone(parse_card(card, False))
        x = parse_card(card, True)
        self.assertIsNone(x["public_czk"])
        self.assertTrue(x["club_applied"])
        self.assertEqual((x["price_czk"], x["czk_per_unit"]), (29.9, 149.5))

    def test_non_sale_wins(self):
        items = [parse_card(BUTTER, True), parse_card(PLAIN)]
        self.assertEqual(compare(items, 1)["kg"]["promo_advantage_czk_per_unit"], -1.9)
        self.assertEqual(plan(items, "kg", 1, 1)[0]["packs"], 4)
        self.assertEqual(plan(items, "kg", 0.4, 1)[0]["slug"], "tatra")
        self.assertFalse(plan(items, "l", 1, 1))

    def test_filters(self):
        items = [parse_card(BUTTER), parse_card(PLAIN)]
        self.assertEqual(
            select(items, ["maslo"], ["milkpol"], 20, 35, True), [items[0]]
        )
        self.assertFalse(select(items, [], [], 40, None, True))

    def test_estimate(self):
        item = parse_card(
            (
                "syr",
                "cca 120 g\n/ 1,00 kg\nSýr",
                {
                    "available": True,
                    "prices": [("public", "cca\n55\n08"), ("unit", "459\n00")],
                },
            )
        )
        self.assertEqual(item["price_czk"], 55.08)
        self.assertEqual(item["czk_per_unit"], 459)
        self.assertFalse(plan([item], "kg", 0.1, 1))

    def test_multipack(self):
        item = parse_card(
            (
                "mleko",
                "6 x 250 ml\n/ 100 ml\nMléko",
                {
                    "available": True,
                    "prices": [("public", "30\n00"), ("unit", "2\n00")],
                },
            )
        )
        self.assertEqual(item["pack_quantity"], 1.5)
        self.assertEqual(item["czk_per_unit"], 20)
        self.assertEqual(norm("100 g", 5.5), ("kg", 55))
        self.assertEqual(norm("0 g", 1), (None, None))

    def test_pagination(self):
        self.assertEqual(route("máslo", "", False, 3), "/hledani?q=m%C3%A1slo&page=3")
        self.assertIn("/k/maslo?filter=", route("", "maslo", True, 1))

    def test_lock(self):
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch("globus_cz_mcp.server.PROFILE", Path(tmp)),
            profile_lock(),
            self.assertRaises(RuntimeError),
            profile_lock(),
        ):
            self.fail("Concurrent access")

    def test_status(self):
        page = MagicMock()
        for login, account, status in [
            (1, 0, "guest"),
            (0, 1, "signed_in"),
            (0, 0, "unknown"),
        ]:
            page.locator.return_value.count.side_effect = [login, account]
            self.assertEqual(session_state(page), status)

    def test_invalid(self):
        for value in ("../kosik", "https://example.com", "bad?q=1", ""):
            with self.assertRaises(ValueError):
                path(value)
        for qty in (0, -1, 21):
            with self.assertRaises(ValueError):
                add_to_cart("mleko", qty)
