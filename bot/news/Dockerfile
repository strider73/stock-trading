# Image of the Trading project only. Never used by another project, and it uses nothing from another project.
# The Claude settings are in here. The login and the headlines (stdin) are given when it starts.
FROM node:22-bookworm-slim
ARG CLAUDE_VERSION=2.1.358
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates && rm -rf /var/lib/apt/lists/* \
 && npm install -g @anthropic-ai/claude-code@${CLAUDE_VERSION} && npm cache clean --force
# "trading-only check-news": one Claude with no tools and no MCP servers, at most 5 minutes. Everything else is rejected
RUN printf '%s\n' '#!/bin/sh' \
 '[ "$#" = 1 ] && [ "$1" = check-news ] || { echo "Rejected: this image is only for the trading news check" >&2; exit 64; }' \
 'exec timeout 5m claude -p --model claude-sonnet-5-6 --tools "" --strict-mcp-config --output-format json' \
 > /usr/local/bin/trading-only && chmod 755 /usr/local/bin/trading-only
USER node
WORKDIR /home/node
ENTRYPOINT ["trading-only"]
