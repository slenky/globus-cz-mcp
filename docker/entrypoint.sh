#!/bin/sh
set -eu

# The normal MCP process speaks stdio only. The optional viewer runs in
# a separate, explicitly started container sharing the same named volume.
case "${1:-}" in
  --login|--open) ;;
  *) exec globus-cz-mcp "$@" ;;
esac

if [ -z "${DISPLAY:-}" ]; then
    exec xvfb-run -a -s '-screen 0 1366x850x24 -nolisten tcp' "$0" "$@"
fi

umask 077
password_file=$(mktemp)
trap 'rm -f "$password_file"' EXIT
# Classic VNC authentication uses the first eight characters.
python -c 'import secrets,string; print("".join(secrets.choice(string.ascii_letters+string.digits) for _ in range(8)))' > "$password_file"
x11vnc -display "$DISPLAY" -localhost -rfbport 5900 -forever -passwdfile "$password_file" -quiet -noxdamage >&2 &
websockify --web=/usr/share/novnc 6080 127.0.0.1:5900 >&2 &
printf 'Open http://127.0.0.1:6080/vnc.html?autoconnect=1&resize=scale\nTemporary viewer password: %s\nClose Chromium with Ctrl+W when finished.\n' "$(cat "$password_file")" >&2
globus-cz-mcp "$@"
