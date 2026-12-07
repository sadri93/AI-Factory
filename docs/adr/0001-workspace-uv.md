# ADR 0001 — Python workspace with uv

## Context

AI Factory has several components that may evolve at different rates. Initially, only `fleet-engine` needs a Python package and a local runtime environment.

## Decision

The repository root is a virtual uv project with an explicit member list and a shared `uv.lock` file. It declares `fleet-engine` as a workspace dependency so installation and checks can run directly from the repository root. It also centralizes development tools. `fleet-engine` declares its runtime dependencies in its own manifest.

Each future Python package will use a `src/` layout with a sibling `tests/` directory.

## Consequences

Workspace members share an environment and must resolve compatible dependency versions. When a component becomes a Python package, declare its dependencies and register it as a workspace member. To install it with `uv sync` from the repository root, also add it to the virtual project's dependencies. Then update the lockfile. Pytest discovers tests under `services/`, `agents/`, and `packages/`.
