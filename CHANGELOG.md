# Changelog

## 0.2.0

- Run the server from GHCR on AMD64 and ARM64 Linux containers, including Docker Desktop on Windows and macOS.
- Keep a dedicated browser profile in a named volume. Use a separate local viewer for interactive login and cart review.
- Test the stdio connection and Chromium session restore on both architectures before publishing release tags.

## 0.1.0

First public release.

- Search and filter multiple pages of Czech groceries, compare unit prices and estimate whole-pack costs.
- Check Akce deals and Můj Globus pricing with an isolated local sign-in.
- Read or update the cart, including estimated subtotals for weighed goods. Verify persisted quantities after adding items.
- Look up approximate delivery windows and open Chromium for manual checkout.
