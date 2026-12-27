# Globus CZ MCP

[![CI](https://github.com/slenky/globus-cz-mcp/actions/workflows/ci.yml/badge.svg)](https://github.com/slenky/globus-cz-mcp/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-blue.svg)](pyproject.toml)
[Česky](README.cs.md)

Compare groceries at [Globus Online Czechia](https://globusonline.cz/), check Můj Globus prices and build a cart from Claude Code, Codex or another local MCP client. The server drives Chromium with Playwright and communicates over stdio. It is an independent project with no affiliation to Globus.

> **Example request**
> Compare plain butter in the *Máslo* category. How much would I pay for at least 1 kg in whole packs? Check both guest and member prices. Show me the best deal before changing the cart.

A **200 g** pack at **29.90 Kč** costs **149.50 Kč/kg**. Four **250 g** packs at **36.90 Kč** cost **147.60 Kč** for the same kilogram. These example prices illustrate why the cheapest pack can lose the comparison.

## Install

### Docker · Windows, macOS and Linux

[GHCR image](https://github.com/slenky/globus-cz-mcp/pkgs/container/globus-cz-mcp) · [Docker setup, sign-in and cart viewer](DOCKER.md)

The image includes Python, Chromium and the server. Docker selects the AMD64 or ARM64 build automatically. Use Linux containers on Windows. Choose one client command after pulling the image.

```sh
docker pull ghcr.io/slenky/globus-cz-mcp:0.2.0
```

**Claude Code**

```sh
claude mcp add --scope user --transport stdio globus-cz -- docker run --rm -i --shm-size=1g -v globus-cz-profile:/data ghcr.io/slenky/globus-cz-mcp:0.2.0
```

**Codex**

```sh
codex mcp add globus-cz -- docker run --rm -i --shm-size=1g -v globus-cz-profile:/data ghcr.io/slenky/globus-cz-mcp:0.2.0
```

### Native installation · macOS and Linux

Use [uv](https://docs.astral.sh/uv/getting-started/installation/) on macOS or Linux with Python 3.12 or newer. A graphical desktop is required for login and manual checkout. The profile lock uses POSIX `fcntl`.

```sh
git clone https://github.com/slenky/globus-cz-mcp.git
cd globus-cz-mcp
uv sync --locked --no-dev
uv run --no-sync playwright install chromium --no-shell
```

On a minimal Linux system, install Chromium's system libraries with `uv run --no-sync playwright install --with-deps chromium --no-shell`. Run the following commands from the repository root.

### Claude Code

```sh
claude mcp add --scope user --transport stdio globus-cz -- "$PWD/.venv/bin/globus-cz-mcp"
claude mcp get globus-cz
```

### Codex

```sh
codex mcp add globus-cz -- "$PWD/.venv/bin/globus-cz-mcp"
codex mcp get globus-cz
```

### Other local clients

Use the absolute path printed by `echo "$PWD/.venv/bin/globus-cz-mcp"`. Adapt the outer key if your client uses a different config format.

```json
{
  "mcpServers": {
    "globus-cz": {
      "command": "/absolute/path/to/globus-cz-mcp/.venv/bin/globus-cz-mcp",
      "args": []
    }
  }
}
```

Restart the client or open a new chat. Try `search_products(query="ovesné vločky", limit=5)` as a guest. Search terms should be Czech. No API key is needed.

## Use Můj Globus

Docker users can [open the local browser viewer](DOCKER.md#sign-in-or-review-a-cart). The following steps apply to native installations.

1. Ask your client to run `login` or run `.venv/bin/globus-cz-mcp --login`.
2. Verify the official site at `ucet.globus.cz`. Enter credentials and codes only in Chromium. Wait for the storefront to return, then close the window.
3. Run `auth_status`. The server infers `guest`, `signed_in` or `unknown` from the storefront header.
4. Ask for a comparison, review quantities and explicitly approve any cart edits. Use `open_cart` or `.venv/bin/globus-cz-mcp --open` to check the selected branch, final prices and fulfilment details. **Only you can submit the order in the browser.**

The dedicated browser profile lives in `~/.local/share/globus-cz-mcp/browser`. Chromium restores sessions until they expire. Clients launched under the same OS account share that profile by default. Close the interactive window before using other profile tools. To separate accounts, set `GLOBUS_PROFILE` to a different absolute directory per client. To sign out, use the account menu in the browser, close it and check `auth_status`.

## Tools

| Tool | Purpose |
| --- | --- |
| `search_products` | Search Czech names, discover category slugs and read multiple pages. |
| `get_product` | Read a product page, including ingredient and allergen sections when available. |
| `get_promotions` | Scan the store's Akce filter and rank measurable discounts by percent, savings, pack or unit price. |
| `compare_prices` | Compare CZK per kg, litre, piece or metre and estimate whole-pack costs. |
| `get_delivery_slots` | Check tentative slots for an exact address in a temporary session. No reservation is made. |
| `get_cart` | Read quantities and the subtotal. Weighed goods can make this an estimate. |
| `add_to_cart` | Add 1–20 store-defined increments for a product slug. |
| `remove_from_cart` | Remove the entire product line. |
| `login` | Open the local sign-in window. |
| `auth_status` | Check the session without returning account details. |
| `open_cart` | Open the local cart for review, sign-out or manual checkout. |

### Comparing deals

```text
compare_prices(category="maslo", pricing="auto", target_quantity=1, target_unit="kg")
get_promotions(query="tvaroh", min_discount=20, sort="unit")
search_products(query="mléko", exclude=["kokosové"], start_page=2, max_pages=3)
```

- **Pricing.** `auto` uses the session. `guest` uses a disposable browser. `member` can estimate a member price from a public listing. Check `club_prices_estimated` and confirm eligibility in the cart.
- **Scope.** For deals and comparisons, `category="auto"` looks for an exact category match. Use `category=""` for broad search or specify a slug to replace the query. Check the names and pack sizes. Search results can include unrelated items.
- **Coverage.** Read `pages_read`, `next_page`, `skipped_prices` and `stop_reason`. Each call scans up to 20 pages and stops starting additional pages after about 35 seconds. Pass `next_page` as `start_page` to continue. Use `next_offset` as `offset` for more results within a range. Results are fetched again each time.
- **Quantities.** A negative `promo_advantage_czk_per_unit` means the regular offer is cheaper. Whole-pack estimates use one product at a time and exclude approximate weights. Stock limits can prevent increments. Cart writes can partially succeed. **Check `get_cart` before retrying.**

## Privacy and limitations

Only connect trusted local clients. Cart updates affect the actual store account. Keep approval prompts enabled for writes. The storefront receives searches and any delivery address you provide. Your client may send tool arguments and results to its model provider. Protect the browser profile like a signed-in browser. Never put it in a repository or a support ticket.

The server relies on the Czech storefront layout. Store changes, regional availability and fulfilment slots can affect results. Check product labels and basket totals before buying. See [security guidance](SECURITY.md) and [contributing](CONTRIBUTING.md).

## License

[MIT](LICENSE) © slenky
