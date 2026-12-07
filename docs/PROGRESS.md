# Avancement

| Jalon | État vérifié |
| --- | --- |
| Initialisation du monorepo | Package `fleet-engine` installable sous Python 3.12 avec uv. Test d’import opérationnel et autres composants documentés sous forme de squelettes. [ADR 0001](adr/0001-workspace-uv.md) |
| Dépôt GitHub et CI | Workflow GitHub Actions intégré à `main`. Le premier run de la PR a validé la résolution des dépendances, Ruff, Pytest et la construction du package. [PR n° 1](https://github.com/sadri93/AI-Factory/pull/1) |
| Contexte du projet | Vision, feuille de route et suivi reliés depuis le README. Les liens internes ont été vérifiés. [Règles de lecture et de mise à jour](../AGENTS.md) |
| Cadrage du POC Hermes Agent | Documentation officielle étudiée et scénario de recherche défini. L’exécution et la mesure du POC constituent le prochain jalon. [Évaluation et scénario](architecture/README.md#poc-hermes-agent) |

Le dépôt fournit le socle technique et documentaire. Les capacités métier prévues sont recensées dans la [feuille de route](ROADMAP.md).

## Cadrage du MVP Hermes-first

La feuille de route, l’architecture et les responsabilités des composants décrivent le parcours de la mission au rapport sourcé et les conditions de réexamen de Fleet Engine. Les liens internes et les vérifications du monorepo ont été contrôlés. L’exécution du scénario de bout en bout et la collecte de mesures restent à réaliser. [ADR 0002](adr/0002-mvp-hermes-first.md)
