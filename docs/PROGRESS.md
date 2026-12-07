# Avancement

| Jalon | État vérifié |
| --- | --- |
| Initialisation du monorepo | Package `fleet-engine` installable sous Python 3.12 avec uv. Test d’import opérationnel et autres composants documentés sous forme de squelettes. [ADR 0001](adr/0001-workspace-uv.md) |
| Dépôt GitHub et CI | Workflow GitHub Actions intégré à `main`. Le premier run de la PR a validé la résolution des dépendances, Ruff, Pytest et la construction du package. [PR n° 1](https://github.com/sadri93/AI-Factory/pull/1) |
| Contexte du projet | Vision, feuille de route et suivi reliés depuis le README. Les liens internes ont été vérifiés. [Règles de lecture et de mise à jour](../AGENTS.md) |
| Cadrage du POC Hermes Agent | Documentation officielle étudiée et scénario de recherche défini. [Évaluation et scénario](architecture/README.md#poc-hermes-agent) |
| Installation de Hermes Agent sous WSL2 | Version stable 0.23.6 installée le 7 décembre 2026 sous Debian 12, dans `~/.hermes`. Script comparé à la copie amont et syntaxe Bash vérifiée. Le tag Git correspond au commit exécuté, Python 3.14.9 est actif et `hermes pm doctor` valide les outils requis. Le diagnostic général relève des vulnérabilités npm en attente de correctifs amont. [Procédure et diagnostics](HERMES-WSL.md) |
| Préparation d’OpenRouter | Fournisseur `openrouter` et modèle `google/gemini-3.1-flash-lite` enregistrés dans la configuration locale. Catalogue public accessible. Il reste à renseigner `OPENROUTER_API_KEY` dans `~/.hermes/.env` et à vérifier une réponse authentifiée avant le POC. [Configuration et test](HERMES-WSL.md#configurer-openrouter) |

Le dépôt fournit le socle technique et documentaire. Les capacités métier prévues sont recensées dans la [feuille de route](ROADMAP.md).
