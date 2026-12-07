# Development conventions

Work from the monorepo root with Python 3.12 and uv. The architecture documentation describes each component's responsibilities.

## Language

- Write all source code, including identifiers, comments, docstrings, and test descriptions, in English. Use English for internal agent prompts, technical documentation, logs, error messages, and Git commit messages.
- Support multiple languages in user interactions and generated deliverables.
- Preserve the original language of collected source data.

## Readability and simplicity

- Name modules, functions, and variables according to their roles. Give each function a single responsibility and make its errors explicit.
- Introduce an abstraction when it addresses a concrete need for reuse, isolation, or testing. Prefer the standard library when it meets the need.
- Keep each change within the component that owns the behavior. Update its README when its role or contract changes and record architectural decisions in `docs/adr/`.

## Typing and separation of concerns

- Annotate function parameters and return types, including in tests. Prefer precise types over `Any` and handle optional values explicitly. Ruff checks annotation conventions. Review type consistency during code review.
- Validate external data with Pydantic at component boundaries. Use typed structures in internal logic.
- Separate network and storage I/O from business logic. Pass external dependencies through explicit interfaces when multiple implementations or a test double are needed.
- Have components communicate through public interfaces. Declare each package's dependencies in its `pyproject.toml` and keep the dependency graph acyclic. Use `shared-models` for contracts shared by multiple components and `shared-utils` for generic utilities.
- Use `asyncio` for concurrent I/O. Keep blocking operations off the event loop and set explicit timeouts for external calls.

## Tests and checks

- Put each package's tests in its `tests/` directory. Test observable behavior with deterministic data and test doubles for external services. Mark asynchronous tests with `@pytest.mark.asyncio`.
- Include changes to `uv.lock` whenever dependency resolution changes. Declare runtime dependencies in the package that uses them and shared tools in the root `dev` dependency group.
- Run `uv sync --locked`, `uv run --locked pytest`, `uv run --locked ruff check .`, and `uv run --locked ruff format --check .` before delivering a change.
