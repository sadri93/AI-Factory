# Target architecture

The monorepo brings the components together in one repository, with distinct responsibilities and interfaces. The initial setup installs the `fleet-engine` package and provides a README for each planned component.

| Directory | Responsibility |
| --- | --- |
| [`services/`](../../services/) | Provide collection, processing, storage, search, and orchestration capabilities. |
| [`agents/`](../../agents/) | Provide specialized capabilities for planning, discovery, research, and analysis. |
| [`packages/`](../../packages/) | Share data contracts and generic utilities used by several components. |
| [`infrastructure/`](../../infrastructure/) | Define how to run and observe the components. |
| [`apps/`](../../apps/) | Provide the user interface and access system capabilities through the public API. |
| [`docs/`](../) | Describe the architecture and record architectural decisions. |

## Planned workflows

- **Collection and indexing.** `fleet-engine` retrieves sources and extracts their content. `data-pipeline` prepares this data for `knowledge-base`, which stores the documents and their provenance. `rag-engine` builds a search index from these documents and uses the retrieved passages to answer questions.
- **Mission execution.** The dashboard uses `api-gateway` to submit and track a mission. `mission-engine` manages the mission lifecycle. The manager agent proposes a plan that calls on the discovery, research, and analysis agents as needed.
- **Shared dependencies.** Components can use `shared-models` for data contracts and `shared-utils` for generic functions. These packages are independent of services and agents.

Each service or agent owns its implementation and tests. Components communicate through explicit interfaces. The choices for transport and deployment will be documented when the first exchanges between components are implemented.
