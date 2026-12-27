"""Offline regression check for Chromium session restore in a disposable profile."""

import tempfile
from pathlib import Path
from unittest.mock import patch

from playwright.sync_api import Page

from globus_cz_mcp import server


def main():
    navigate = Page.goto
    # Exercise the actual visit() lifecycle. No requests leave the disposable browser.
    with (
        tempfile.TemporaryDirectory() as folder,
        patch.object(server, "PROFILE", Path(folder)),
        patch.object(server, "BASE", "https://example.test"),
    ):
        for first in (True, False):

            def intercept(page, url, first=first, **kwargs):
                def respond(route):
                    if route.request.resource_type != "document":
                        route.abort()
                        return
                    active = "session_demo=1" in route.request.all_headers().get(
                        "cookie", ""
                    )
                    route.fulfill(
                        content_type="text/html",
                        body=f'<input id="search-input"><p>{active}</p>',
                        headers={
                            "Set-Cookie": "session_demo=1; HttpOnly; Secure; Path=/"
                        }
                        if first
                        else {},
                    )

                page.route("**/*", respond)
                return navigate(page, url, **kwargs)

            with patch.object(Page, "goto", intercept), server.visit("/") as page:
                assert page.locator("p").inner_text() == str(not first)
    print("Session restored across two Chromium launches.")


if __name__ == "__main__":
    main()
