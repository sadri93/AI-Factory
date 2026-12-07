# Avancement

| Jalon | État vérifié |
| --- | --- |
| Initialisation du monorepo | Package `fleet-engine` installable sous Python 3.12 avec uv. Test d’import opérationnel et autres composants documentés sous forme de squelettes. [ADR 0001](adr/0001-workspace-uv.md) |
| Dépôt GitHub et CI | Workflow GitHub Actions intégré à `main`. Le premier run de la PR a validé la résolution des dépendances, Ruff, Pytest et la construction du package. [PR n° 1](https://github.com/sadri93/AI-Factory/pull/1) |
| Contexte du projet | Vision, feuille de route et suivi reliés depuis le README. Les liens internes ont été vérifiés. [Règles de lecture et de mise à jour](../AGENTS.md) |
| Cadrage du POC Hermes Agent | Documentation officielle étudiée et scénario de recherche défini. [Évaluation et scénario](architecture/README.md#poc-hermes-agent) |
| POC Hermes-first | Lanceur CLI reproductible et rapport sourcé. Raisonnement, appels d’outils, recherche, extraction, délégation parallèle à deux enfants et MCP en lecture seule vérifiés avec le modèle OpenRouter gratuit demandé. [Résultats et mesures](poc/hermes/resultats.md) |
| Gestion des dépendances Python | uv est l’unique gestionnaire d’AI Factory. Installation depuis `uv.lock` avec `uv sync --locked` et import de `fleet_engine` vérifiés dans un environnement Python 3.12 neuf. Le workflow CI exécute la même synchronisation. [Conventions](../AGENTS.md#python-dependencies) · [ADR 0001](adr/0001-workspace-uv.md) |
| Noyau local de Mission Engine | Contrats Pydantic, protocole de runtime, adaptateur Hermes et CLI. La recherche d’intégrateurs tunisiens a confirmé la découverte autonome et la conservation de trois extraits malgré l’échec d’une quatrième URL. Les tests hors réseau couvrent aussi la limite murale et le fichier de résultat. [Relevé de validation](poc/hermes/mission-engine.md) |
| Audit des composants réutilisables | Recommandations fondées sur les résultats du POC, les révisions amont, leurs licences et les avis de sécurité. Synchronisation uv verrouillée, Pytest et les deux vérifications Ruff réussis sous Python 3.12. La qualité des nouvelles intégrations et leurs coûts restent à mesurer avec le protocole proposé. [Audit](research/audit-skills-et-composants.md) |
| Socle du tableau de bord | Application React et TypeScript indépendante du domaine, avec vue d’ensemble, création et historique des missions, détail des résultats, sources, erreurs, activité des agents et métriques, visualisation des agents et thèmes clair et sombre. Données servies par MSW. oxlint, Prettier, TypeScript, 22 tests Vitest et le build de production réussis sous Node.js 24. Parcours vérifiés dans un navigateur en développement et sur le build de production. Le contrat définitif dépend de la spécification OpenAPI d’`api-gateway`, et l’interface reste à internationaliser. [Tableau de bord](../apps/dashboard/README.md) · [ADR 0004](adr/0004-dashboard-foundation.md) |
| Collecte multi-sites e-commerce | La CLI a tenté 12 sites découverts par Hermes avec un pic de cinq collectes en parallèle. Le résultat partiel conserve 66 produits et huit promotions sur six sites. Le JSON et le HTML contiennent les preuves de chaque valeur. Les tests couvrent les restrictions d’accès, les données manquantes, les troncatures et les délais. [Relevé de validation](poc/hermes/ecommerce-tunisie.md) |

Le dépôt fournit le socle technique et documentaire. Les capacités métier prévues sont recensées dans la [feuille de route](ROADMAP.md).

## Cadrage du MVP Hermes-first

La mission CLI du POC a fourni deux sources officielles et un rapport en français. La vérification a relevé une citation hors du texte collecté après troncature. Le noyau enregistre les preuves d’une mission locale et rapproche les URL extraites des candidats découverts. La stabilité des quotas et le parcours de bout en bout avec réutilisation des preuves restent à mesurer. [Protocole](poc/hermes/README.md) · [Rapport vérifié](poc/hermes/rapport.md) · [ADR 0003](adr/0003-mission-engine-core.md)

La synchronisation verrouillée, Pytest, les deux vérifications Ruff et la construction du package ont réussi sous Python 3.12. Un essai local avec un processus simulé a vérifié la limite murale, le masquage de la clé dans les traces et le nettoyage du profil isolé.
