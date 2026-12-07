# Fleet Engine

The service will receive references to sources, retrieve web documents, and extract their main content for `data-pipeline`. [Data Pipeline documentation](../data-pipeline/README.md)

The planned stack uses `asyncio` for concurrent I/O, `curl-cffi` for HTTP requests, Trafilatura for content extraction, and Pydantic for data validation at service boundaries.

The `fleet_engine` package lives under `src/`. The `tests/` directory contains the asynchronous import test. [Installation and check commands](../../README.md)
