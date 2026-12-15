FROM node:24-bookworm-slim AS node
FROM nousresearch/hermes-sandbox:desktop@sha256:38f4c5b07424b3292cfc1034746b593de3a3b4ee77bec459261ce0ec30999728

COPY --from=node /usr/local/bin/node /usr/local/bin/node
ENV UV_PYTHON_INSTALL_DIR=/opt/ai-factory/python \
    UV_CACHE_DIR=/opt/ai-factory/uv-cache \
    COREPACK_HOME=/opt/ai-factory/corepack \
    COREPACK_DEFAULT_TO_LATEST=0

WORKDIR /opt/ai-factory/seed
COPY pyproject.toml uv.lock ./
COPY services/mission-engine/pyproject.toml services/mission-engine/pyproject.toml
COPY services/task-engine/pyproject.toml services/task-engine/pyproject.toml
RUN uv python install 3.12 \
    && ln -sf "$(uv python find --managed-python 3.12)" /usr/local/bin/python3 \
    && uv sync --locked --no-install-workspace

COPY apps/dashboard/package.json apps/dashboard/pnpm-lock.yaml ./dashboard/
RUN cd dashboard \
    && pnpm fetch --frozen-lockfile --store-dir /opt/ai-factory/pnpm-store \
    && chmod -R a+rwX /opt/ai-factory/uv-cache /opt/ai-factory/pnpm-store /opt/ai-factory/corepack

WORKDIR /workspace
