# syntax=docker/dockerfile:1
FROM ghcr.io/astral-sh/uv:0.13.13@sha256:b22461f453ec935bce4a4c3f81f6a0b108868936a28d19ba268187a561bb27af AS uv
FROM python:3.13-slim-bookworm@sha256:e7eb637a371cde6969075753238611dfda78dc9eeea4b5790708ebf4f1addee7
LABEL org.opencontainers.image.source="https://github.com/slenky/globus-cz-mcp" \
      org.opencontainers.image.licenses="MIT" \
      org.opencontainers.image.description="Local MCP server for Czech Globus Online groceries"

ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 \
    PLAYWRIGHT_BROWSERS_PATH=/ms-playwright \
    GLOBUS_PROFILE=/data/browser GLOBUS_CONTAINER=1
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN --mount=from=uv,source=/uv,target=/bin/uv \
    uv sync --locked --no-dev --no-install-project --no-cache
RUN apt-get update \
    && apt-get install -y --no-install-recommends libatomic1 novnc websockify x11vnc xvfb xauth tini \
    && rm -rf /var/lib/apt/lists/* \
    && playwright install-deps chromium \
    && rm -rf /var/lib/apt/lists/*
RUN playwright install chromium --no-shell && chmod -R a+rX /ms-playwright
COPY README.md LICENSE ./
COPY src/ src/
RUN --mount=from=uv,source=/uv,target=/bin/uv \
    uv sync --locked --no-dev --no-editable --no-cache \
    && useradd --uid 10001 --create-home globus \
    && install -d -m 0700 -o globus -g globus /data
COPY --chmod=755 docker/entrypoint.sh /usr/local/bin/globus-entrypoint
USER globus
ENTRYPOINT ["/usr/bin/tini", "--", "/usr/local/bin/globus-entrypoint"]
