# syntax=docker/dockerfile:1.7
###############################################################################
# AgentCore runtime image
#
# Two stages:
#   1. builder — uv resolves and installs the `agent` dependency group from
#      pyproject.toml + uv.lock into /opt/venv (frozen against the lockfile).
#   2. runtime — slim python image; copies the populated venv and the agent
#      source. uv is not needed at runtime.
#
# Build context is the repo root, so this file references pyproject.toml,
# uv.lock, and src/agent/ relative to the project root.
###############################################################################

FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim AS builder

ENV UV_LINK_MODE=copy \
    UV_COMPILE_BYTECODE=1 \
    UV_PROJECT_ENVIRONMENT=/opt/venv

WORKDIR /app

COPY pyproject.toml uv.lock ./

# --no-install-project: pyproject has `package = false`, so there's no project
# wheel to install — just the resolved deps from the agent group.
# --only-group agent: skip default groups (dev) and main project deps.
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-install-project --no-default-groups --group agent


FROM public.ecr.aws/docker/library/python:3.12-slim

ENV PATH=/opt/venv/bin:$PATH \
    PYTHONUNBUFFERED=1

COPY --from=builder /opt/venv /opt/venv

RUN useradd -m -u 1000 bedrock_agentcore

WORKDIR /app
COPY src/apps/__init__.py ./apps/__init__.py
COPY src/apps/agents/__init__.py ./apps/agents/__init__.py
COPY src/apps/agents/lead_qualification/ ./apps/agents/lead_qualification/
COPY src/lib/ ./lib/

USER bedrock_agentcore

EXPOSE 8080
EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:8080/ping || exit 1

CMD ["opentelemetry-instrument", "python", "-m", "apps.agents.lead_qualification.agent"]
