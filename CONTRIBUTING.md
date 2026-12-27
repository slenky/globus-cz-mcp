# Contributing

Open an issue for reproducible storefront changes. Include the storefront language, a public product URL if applicable, the tool name, and a minimal example with synthetic data. Report sensitive issues via [SECURITY.md](SECURITY.md).

## Local checks

```sh
uv sync --locked
uv run ruff check .
uv run ruff format --check .
uv run python -m unittest discover -s tests -v
uv run playwright install chromium --no-shell
uv run python tests/session_test.py
uv build
```

Unit tests include a real stdio handshake. The browser regression test uses a mock site and a disposable profile. CI runs both without accessing Globus.

For an optional live check, run `uv run python tests/smoke.py`. It searches the Czech storefront in a temporary guest profile. Availability and the number of pages can change. Never point automated tests at your personal cart.

## Pull requests

- Keep changes focused. Explain the observed issue and how to reproduce it.
- Add a small regression test using invented data. Do not commit full storefront pages, account data, profiles, screenshots or request logs.
- Keep MCP stdout reserved for protocol messages. Keep authentication in the local browser and checkout under user control.
- Run the checks above. Include `uv.lock` if dependencies changed.

## Docker checks

Run these commands from the repository root with a local Docker engine.

```sh
docker build -t globus-cz-mcp:local .
python3 tests/docker_smoke.py globus-cz-mcp:local
docker run --rm -i --network=none --shm-size=1g --entrypoint python globus-cz-mcp:local - < tests/session_test.py
```

The Docker workflow builds and tests on native AMD64 and ARM64 runners. A manual run on a branch tests without publishing. Pushing a stable version tag publishes the architecture images, then the combined manifest after both pass. Keep the image tag in the documentation in sync with the package version.
