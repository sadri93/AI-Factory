# AI Factory

AI Factory est un monorepo conçu pour collecter et traiter des sources, constituer une base de connaissances et exécuter des missions de recherche et d’analyse.

Le moteur de missions exécute une recherche locale avec Hermes Agent et enregistre son résultat structuré. Le dépôt fournit aussi le package `fleet-engine` et décrit le rôle des autres composants. [Mission Engine](services/mission-engine/README.md) · [Fleet Engine](services/fleet-engine/README.md)

Le tableau de bord React permet de lancer et de suivre des missions à partir d’une API simulée. Il s’installe et se vérifie avec pnpm, séparément du workspace Python. [Tableau de bord](apps/dashboard/README.md)

## Installation locale

uv est l’unique gestionnaire de packages et de dépendances Python d’AI Factory. Chaque package déclare ses dépendances dans son `pyproject.toml`. Le `uv.lock` commun est versionné avec les manifestes, et `uv sync --locked` installe cette résolution en local et en CI. [ADR du workspace Python](docs/adr/0001-workspace-uv.md)

Installer uv, puis exécuter les commandes suivantes depuis la racine du dépôt. [Installation d’uv](https://docs.astral.sh/uv/getting-started/installation/)

```sh
uv python install 3.12
uv sync --locked
```

uv sélectionne Python 3.12 à partir de `.python-version`, crée l’environnement local `.venv` et installe les packages du workspace en mode éditable.

Les outils externes suivent leur procédure officielle. Les instructions de Mission Engine décrivent l’installation séparée de Hermes Agent et l’exécution des missions depuis le monorepo. [Exécuter une mission](services/mission-engine/README.md#exécution) · [POC Hermes-first](docs/poc/hermes/README.md)

## Vérifications

```sh
uv run --locked pytest
uv run --locked ruff check .
uv run --locked ruff format --check .
```

La suite vérifie les contrats, l’import des packages et le parcours de la CLI avec un double du runtime Hermes. Elle s’exécute localement sans accès réseau.

## Documentation

- [Vision du projet](docs/VISION.md)
- [Feuille de route](docs/ROADMAP.md)
- [Suivi de l’avancement](docs/PROGRESS.md)
- [Architecture et responsabilités des composants](docs/architecture/README.md)
- [ADR 0001 sur le workspace uv](docs/adr/0001-workspace-uv.md)
- [ADR 0003 sur le noyau local et l’intégration Hermes](docs/adr/0003-mission-engine-core.md)
- [ADR 0004 sur le socle du tableau de bord](docs/adr/0004-dashboard-foundation.md)
- [Conventions de contribution](AGENTS.md)
