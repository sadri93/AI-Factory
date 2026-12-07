# AI Factory

AI Factory is a monorepo for collecting and processing sources, building a knowledge base, and running research and analysis missions.

The initial setup provides one installable Python package, `fleet-engine`. Each other component describes its intended responsibilities in its README. [Fleet Engine documentation](services/fleet-engine/README.md)

## Local setup

Install uv, then run these commands from the repository root. [Install uv](https://docs.astral.sh/uv/getting-started/installation/)

```sh
uv python install 3.12
uv sync --locked
```

uv uses `.python-version` to select Python 3.12, creates the local `.venv` environment, and installs `fleet-engine` in editable mode. The `uv.lock` file records the resolved versions of the workspace dependencies.

## Checks

```sh
uv run --locked pytest
uv run --locked ruff check .
uv run --locked ruff format --check .
```

The smoke test checks that the installed package can be imported from a test run by `pytest-asyncio`. It runs locally without network access.

## Documentation

- [Architecture and component responsibilities](docs/architecture/README.md)
- [Development conventions](AGENTS.md)
- [ADR 0001 on the uv workspace](docs/adr/0001-workspace-uv.md)
