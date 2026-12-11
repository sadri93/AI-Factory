# AI Factory

AI Factory est le dépôt de développement, de versionnement, de déploiement et d'évaluation des agents spécialisés. Le profil Hermes `ecommerce-intelligence` est le chantier prioritaire. Sales Intelligence conserve ses skills et ses benchmarks comme référence de non-régression. [Profil E-commerce & Marketing Intelligence](agents/ecommerce-intelligence/README.md) · [Décision](docs/adr/0014-hermes-metier-ecommerce-marketing.md)

Le dashboard React et la CLI historique restent des références exécutables pour le suivi des runs et la relecture des preuves locales. [Tableau de bord](apps/dashboard/README.md) · [Référence e-commerce](docs/legacy/ecommerce/README.md)

## Installation locale

uv est l’unique gestionnaire de packages et de dépendances Python d’AI Factory. Chaque package déclare ses dépendances dans son `pyproject.toml`. Le `uv.lock` commun est versionné avec les manifestes, et `uv sync --locked` installe cette résolution en local et en CI. [ADR du workspace Python](docs/adr/0001-workspace-uv.md)

Installer uv, puis exécuter les commandes suivantes depuis la racine du dépôt. [Installation d’uv](https://docs.astral.sh/uv/getting-started/installation/)

```sh
uv python install 3.12
uv sync --locked
```

uv sélectionne Python 3.12 à partir de `.python-version`, crée l’environnement local `.venv` et installe les packages du workspace en mode éditable.

Les outils externes suivent leur procédure officielle. Le profil Hermes et la CLI de référence ont chacun leur procédure d’exécution. [Profil interactif](infrastructure/hermes/README.md) · [CLI de référence](services/mission-engine/README.md#exécution)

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
- [Expertise partagée et déploiement des skills](agents/shared-expertise/README.md)
- [ADR 0010 sur le premier cas d'usage commercial](docs/adr/0010-premier-cas-usage-commercial.md)
- [ADR 0009 sur le runtime Hermes](docs/adr/0009-hermes-runtime.md)
- [ADR 0001 sur le workspace uv](docs/adr/0001-workspace-uv.md)
- [ADR 0003 sur le noyau local et l’intégration Hermes](docs/adr/0003-mission-engine-core.md)
- [ADR 0004 sur le socle du tableau de bord](docs/adr/0004-dashboard-foundation.md)
- [Conventions de contribution](AGENTS.md)
