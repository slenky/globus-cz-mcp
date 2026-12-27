"""Test the image's real stdio entrypoint. No client, account or network required."""

import json
import subprocess
import sys


def main(image):
    with subprocess.Popen(
        ["docker", "run", "--rm", "-i", "--network=none", image],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
    ) as process:

        def send(method, params, request_id=None):
            data = {"jsonrpc": "2.0", "method": method, "params": params}
            if request_id is not None:
                data["id"] = request_id
            print(json.dumps(data), file=process.stdin, flush=True)
            if request_id is not None:
                reply = json.loads(process.stdout.readline())
                assert reply["id"] == request_id, reply
                return reply["result"]

        send(
            "initialize",
            {
                "protocolVersion": "2025-06-18",
                "capabilities": {},
                "clientInfo": {"name": "docker-smoke", "version": "1"},
            },
            1,
        )
        send("notifications/initialized", {})
        names = {tool["name"] for tool in send("tools/list", {}, 2)["tools"]}
        assert len(names) == 11 and {"search_products", "login", "get_cart"} <= names
        for i, name in enumerate(("login", "open_cart"), 3):
            result = send("tools/call", {"name": name, "arguments": {}}, i)
            assert result["structuredContent"]["window"] == "manual_viewer_required"
        process.stdin.close()
        assert process.wait(timeout=20) == 0
    print("Docker stdio handshake, 11 tools and interactive viewer guidance OK")


if __name__ == "__main__":
    main(sys.argv[1])
