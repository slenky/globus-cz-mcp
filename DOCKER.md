# Docker installation

Use the same commands in **Windows PowerShell**, macOS Terminal and Linux shells. Docker Desktop on Windows needs **Linux containers**. On macOS, Docker Desktop and OrbStack both run Linux images. The registry serves native `linux/amd64` and `linux/arm64` builds, including Apple Silicon. You only need Docker on the host.

## Start with the pinned release

```sh
docker pull ghcr.io/slenky/globus-cz-mcp:0.2.0
docker run --rm ghcr.io/slenky/globus-cz-mcp:0.2.0 --help
```

If you prefer building locally, run `docker build -t globus-cz-mcp:local .` from the repository root and use that tag in place of the registry image below.

## Connect a client

These examples register a local **stdio** process. Docker creates the named volume on first use. Keep `-i` and omit `-t` so that terminal output cannot interfere with JSON-RPC. Use one client entry per name. If you have a native installation, use a different name such as `globus-docker` to try both.

### Claude Code

```sh
claude mcp add --scope user --transport stdio globus-cz -- docker run --rm -i --shm-size=1g -v globus-cz-profile:/data ghcr.io/slenky/globus-cz-mcp:0.2.0
claude mcp get globus-cz
```

### Codex

```sh
codex mcp add globus-cz -- docker run --rm -i --shm-size=1g -v globus-cz-profile:/data ghcr.io/slenky/globus-cz-mcp:0.2.0
codex mcp get globus-cz
```

### Other MCP clients

```json
{
  "mcpServers": {
    "globus-cz": {
      "command": "docker",
      "args": [
        "run", "--rm", "-i", "--shm-size=1g",
        "-v", "globus-cz-profile:/data",
        "ghcr.io/slenky/globus-cz-mcp:0.2.0"
      ]
    }
  }
}
```

Open a new chat. Try asking for a comparison of `ovesné vločky` with `pricing="guest"`. Anonymous searches work without login. The regular server publishes no network ports.

## Sign in or review a cart

For a visible browser, start a separate viewer from a **local terminal** on the same computer. Use the same Docker engine and volume as the MCP server. Wait for any active browser tool to finish. The `login` and `open_cart` tools return guidance in Docker mode.

**Sign in**

```sh
docker run --rm --log-driver none --shm-size=1g -p 127.0.0.1:6080:6080 -v globus-cz-profile:/data ghcr.io/slenky/globus-cz-mcp:0.2.0 --login
```

**View the cart or sign out**

```sh
docker run --rm --log-driver none --shm-size=1g -p 127.0.0.1:6080:6080 -v globus-cz-profile:/data ghcr.io/slenky/globus-cz-mcp:0.2.0 --open
```

1. Open [the local viewer](http://127.0.0.1:6080/vnc.html?autoconnect=1&resize=scale). Enter the temporary **viewer password** printed in your terminal. It changes each time you launch a viewer. Keep it private.
2. Inside Chromium, check the address before entering any credentials. Sign in on `ucet.globus.cz`. Wait for the storefront to return. Review the cart and complete any purchase yourself.
3. Close Chromium **inside the viewer** using Ctrl+W. Closing the outer tab only disconnects the viewer. Wait for the terminal command to exit, then call `auth_status` in your MCP client.

For a separate shopper, replace `globus-cz-profile` in all commands with a different volume name. The volume survives `--rm` and can contain an authenticated session. It is separate from the native browser profile. Sign out via the account menu when done on a shared machine.

## Troubleshooting

- **Connection failed** — start Docker, pull the image first, and check that the client can run `docker` on its PATH.
- **Profile in use** — close the viewer's inner browser or let the current request finish. Avoid concurrent calls on the same volume.
- **Port 6080 occupied** — use `127.0.0.1:6081:6080` and open port 6081 instead. Only use the loopback binding on a trusted local machine. The viewer uses local HTTP and is unsuitable for public networks or remote Docker daemons.
- **Updating** — pull the desired release tag and update both the client and viewer commands. The floating `latest` tag follows stable releases. Prefer a versioned tag for repeatable installations.
