# Avancement

| Jalon | État vérifié |
| --- | --- |
| Initialisation du monorepo | Package `fleet-engine` installable sous Python 3.12 avec uv. Test d’import opérationnel et autres composants documentés sous forme de squelettes. [ADR 0001](adr/0001-workspace-uv.md) |
| Dépôt GitHub et CI | Workflow GitHub Actions intégré à `main`. Le premier run de la PR a validé la résolution des dépendances, Ruff, Pytest et la construction du package. [PR n° 1](https://github.com/sadri93/AI-Factory/pull/1) |
| Contexte du projet | Vision, feuille de route et suivi reliés depuis le README. Les liens internes ont été vérifiés. [Règles de lecture et de mise à jour](../AGENTS.md) |
| Cadrage du POC Hermes Agent | Documentation officielle étudiée et scénario de recherche défini. [Évaluation et scénario](architecture/README.md#poc-hermes-agent) |
| POC Hermes-first | Lanceur CLI reproductible et rapport sourcé. Raisonnement, appels d’outils, recherche, extraction, délégation parallèle à deux enfants et MCP en lecture seule vérifiés avec le modèle OpenRouter gratuit demandé. [Résultats et mesures](poc/hermes/resultats.md) |
| Gestion des dépendances Python | uv est l’unique gestionnaire d’AI Factory. Installation depuis `uv.lock` avec `uv sync --locked` et import de `fleet_engine` vérifiés dans un environnement Python 3.12 neuf. Le workflow CI exécute la même synchronisation. [Conventions](../AGENTS.md#python-dependencies) · [ADR 0001](adr/0001-workspace-uv.md) |

Le dépôt fournit le socle technique et documentaire. Les capacités métier prévues sont recensées dans la [feuille de route](ROADMAP.md).

## Cadrage du MVP Hermes-first

La mission CLI a fourni deux sources officielles et un rapport en français. La vérification a relevé une citation hors du texte collecté après troncature. La sélection autonome des URL, la gestion d’erreurs partielles, la stabilité des quotas et le parcours avec preuves persistantes restent à valider. [Protocole](poc/hermes/README.md) · [Rapport vérifié](poc/hermes/rapport.md) · [ADR 0002](adr/0002-mvp-hermes-first.md)

La synchronisation verrouillée, Pytest, les deux vérifications Ruff et la construction du package ont réussi sous Python 3.12. Un essai local avec un processus simulé a vérifié la limite murale, le masquage de la clé dans les traces et le nettoyage du profil isolé.
