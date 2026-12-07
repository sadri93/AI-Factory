# AI Factory

AI Factory est un monorepo conçu pour collecter et traiter des sources, constituer une base de connaissances et exécuter des missions de recherche et d’analyse.

Le socle fournit un package Python installable, `fleet-engine`. Chaque autre composant décrit son rôle cible dans son README. [Documentation de Fleet Engine](services/fleet-engine/README.md)

## Installation locale

Installer uv, puis exécuter les commandes suivantes depuis la racine du dépôt. [Installation d’uv](https://docs.astral.sh/uv/getting-started/installation/)

```sh
uv python install 3.12
uv sync --locked
```

uv sélectionne Python 3.12 à partir de `.python-version`, crée l’environnement local `.venv` et installe `fleet-engine` en mode éditable. Le fichier `uv.lock` enregistre les versions résolues des dépendances du workspace.

## Vérifications

```sh
uv run --locked pytest
uv run --locked ruff check .
uv run --locked ruff format --check .
```

Le test vérifie l’import du package installé via `pytest-asyncio`. Il s’exécute localement sans accès réseau.

## Documentation

- [Vision du projet](docs/VISION.md)
- [Feuille de route](docs/ROADMAP.md)
- [Suivi de l’avancement](docs/PROGRESS.md)
- [Architecture et responsabilités des composants](docs/architecture/README.md)
- [ADR 0001 sur le workspace uv](docs/adr/0001-workspace-uv.md)
- [Conventions de contribution](AGENTS.md)
