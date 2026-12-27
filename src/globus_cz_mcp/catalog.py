"""Globus shelf prices and comparison rules. No browser or account data here."""

import re
import unicodedata
from decimal import ROUND_CEILING, ROUND_HALF_UP, Decimal

BASE = "https://globusonline.cz"
SPLIT = re.compile(r"(?m)^(\d+)\n(\d{2})$")
MEASURES = {
    "kg": ("kg", 1),
    "g": ("kg", 1000),
    "l": ("l", 1),
    "ml": ("l", 1000),
    "cl": ("l", 100),
    "ks": ("ks", 1),
    "kus": ("ks", 1),
    "m": ("m", 1),
    "cm": ("m", 100),
}


def path(slug):
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,250}", slug):
        raise ValueError("Use a product slug from search_products.")
    return "/p/" + slug


def fold(text):
    return "".join(
        c
        for c in unicodedata.normalize("NFD", text.casefold())
        if not unicodedata.combining(c)
    )


def norm(unit, price):
    m = re.fullmatch(r"(\d+(?:[.,]\d+)?)\s*([a-z]+)\.?", unit.strip().lower())
    if not m or m[2] not in MEASURES or price is None:
        return None, None
    qty = Decimal(m[1].replace(",", "."))
    if qty <= 0:
        return None, None
    base, divisor = MEASURES[m[2]]
    return base, float(
        (Decimal(str(price)) * divisor / qty).quantize(
            Decimal(".01"), rounding=ROUND_HALF_UP
        )
    )


def parse_card(data, member=False):
    slug, raw, meta = data
    lines = raw.replace("\xa0", " ").strip().splitlines()
    if not lines:
        return None
    if len(lines) > 1 and lines[-1].startswith("Dostupné:"):
        lines.pop()
    unit = re.search(r"(?m)^/ *(.+)$", "\n".join(lines[:-1]))
    estimated = False
    by_role = {}
    prices = meta["prices"]
    # Signed-in cards omit the PerUnitPriceTag wrapper. The trailing amount(s)
    # immediately before "/ 1 kg" etc. still identify unit prices.
    unit_count = (2 if "|" in lines else 1) if unit else 0
    for index, (role, value) in enumerate(prices):
        if index >= len(prices) - unit_count:
            role = "unit"
        if "cca" in value:
            estimated = True
            value = value.replace("cca", "").strip()
        value = value.replace("\xa0", " ").split("Kč")[0].strip().replace(" ", "")
        value = SPLIT.sub(r"\1.\2", value).replace(",", ".")
        if re.fullmatch(r"\d+\.\d{2}", value):
            by_role.setdefault(role, []).append(float(value))
    # Once signed in, the club price replaces the regular offer.
    if meta.get("clubTag") and "club" not in by_role and "public" in by_role:
        by_role["club"] = by_role.pop("public")
    if len(by_role.get("public", [])) > 1 or len(by_role.get("club", [])) > 1:
        return None
    regular = by_role.get("before", [None])[0]
    public = by_role.get("public", [None])[0]
    club = by_role.get("club", [None])[0]
    use_club = member and club is not None and (public is None or club < public)
    price = club if use_club else public
    if price is None:
        return None
    reference = regular if regular is not None else (public or price)
    saving = round(max(0, reference - price), 2)
    per = by_role.get("unit", [])
    # Match the lower unit price to the lower pack price even if login changes display order.
    public_unit = club_unit = None
    if len(per) == 1 and club is None:
        public_unit = per[0]
    elif len(per) == 1 and public is None:
        club_unit = per[0]
    elif len(per) == 2 and club is not None and public is not None:
        public_unit, club_unit = sorted(per, reverse=public >= club)
    unit_text = unit[1] if unit else ""
    base, rate = norm(unit_text, club_unit if use_club else public_unit)
    result = {
        "slug": slug,
        "name": lines[-1],
        "url": BASE + path(slug),
        "public_czk": public,
        "price_czk": price,
        "unit": base,
        "czk_per_unit": rate,
        "available": meta["available"],
        "promo": saving > 0,
        "saving_czk": saving,
        "discount_pct": round(100 * saving / reference, 1) if reference else 0,
    }
    if estimated:
        result["approximate"] = True
    else:
        size = re.fullmatch(
            r"(?:(\d+)\s*[x×]\s*)?(\d+(?:[.,]\d+)?)\s*(kg|g|l|ml|cl|ks|m|cm)",
            lines[0].lower(),
        )
        if size and MEASURES[size[3]][0] == base:
            qty = (
                Decimal(size[2].replace(",", "."))
                * int(size[1] or "1")
                / MEASURES[size[3]][1]
            )
            if qty > 0:
                result["pack_quantity"] = float(qty)
    if regular is not None:
        result["before_czk"] = regular
    if club is not None:
        result.update(
            club_czk=club,
            club_applied=use_club,
            public_per_unit=norm(unit_text, public_unit)[1],
            club_per_unit=norm(unit_text, club_unit)[1],
        )
    return result


def select(items, include, exclude, min_discount, max_price, available_only):
    required = [fold(t.strip()) for t in include if t.strip()]
    blocked = [fold(t.strip()) for t in exclude if t.strip()]
    result = []
    for item in items:
        name = fold(item["name"])
        if any(t not in name for t in required) or any(t in name for t in blocked):
            continue
        if available_only and not item["available"]:
            continue
        if item["discount_pct"] < min_discount or (
            max_price is not None and item["price_czk"] > max_price
        ):
            continue
        result.append(item)
    return result


def compare(items, limit):
    groups = {}
    for item in items:
        if item["czk_per_unit"] is not None:
            groups.setdefault(item["unit"], []).append(item)
    result = {}
    for unit, offers in groups.items():
        offers.sort(
            key=lambda i: (i["czk_per_unit"], i["price_czk"], -i["discount_pct"])
        )
        deal = next((x for x in offers if x["promo"]), None)
        plain = next((x for x in offers if not x["promo"]), None)
        result[unit] = {
            "compared": len(offers),
            "lowest": offers[:limit],
            "best_promo": deal,
            "best_non_promo": plain,
            "promo_advantage_czk_per_unit": round(
                plain["czk_per_unit"] - deal["czk_per_unit"], 2
            )
            if deal and plain
            else None,
        }
    return result


def plan(items, unit, target, limit):
    """Minimum spend for identical sealed packs. Never infer weight from the unit price."""
    if not 0 < target <= 10000:
        raise ValueError("Use a positive target up to 10000.")
    plans = []
    for item in items:
        if item["unit"] != unit or not item.get("pack_quantity"):
            continue
        pack = Decimal(str(item["pack_quantity"]))
        n = int((Decimal(str(target)) / pack).to_integral_value(rounding=ROUND_CEILING))
        plans.append(
            {
                "slug": item["slug"],
                "name": item["name"],
                "packs": n,
                "quantity": float(n * pack),
                "total_czk": round(item["price_czk"] * n, 2),
                "saving_czk": round(item["saving_czk"] * n, 2),
            }
        )
    return sorted(plans, key=lambda x: (x["total_czk"], x["quantity"]))[:limit]
