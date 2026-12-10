# ADR 0010 — Premier cas d'usage commercial sur Hermes

## Contexte

AI Factory dispose d'un dashboard relié à Hermes Runs et d'une CLI qui produit des preuves rejouables. Les premiers essais e-commerce ont exercé la recherche, la collecte et la reprise d'un run. Le premier besoin utilisateur est désormais de détecter et qualifier des missions freelance React, TypeScript et Node.js. [ADR 0009](0009-hermes-runtime.md) · [Référence e-commerce](../legacy/ecommerce/README.md)

## Décision

Garder Hermes propriétaire du cycle d'exécution. Commencer par un agent dans un profil local dédié, avec des critères métier et un format de rapport vérifiable. Qualifier la découverte et la lecture via les outils natifs sur un lot de référence. Une limite reproductible pourra justifier un connecteur autorisé ou un traitement déterministe ciblé. L'historique d'opportunités, la préparation de contacts et la planification suivent ce premier essai. La délégation native est une variante à comparer avec la mesure mono-agent. [Feuille de route](../ROADMAP.md) · [Protocole](../poc/sales-intelligence/README.md)

Geler Mission Engine et Task Engine comme références exécutables. Le premier conserve la CLI, ses contrats, l'adaptateur historique et les artefacts v1. Le second reste une dépendance du scénario `task-graph-demo`. Les documents et données d'entrée du scénario e-commerce rejoignent les références historiques. Le registre de la CLI conserve ses entrées existantes.

Retirer les squelettes sans consommateur actif après revue des imports, scripts, manifestes, workflows et appels du dashboard.

| Périmètre retiré | Dépendances constatées |
| --- | --- |
| Fleet Engine | Seul le workspace uv installait le package. La CI le construisait et son unique test importait le module. Aucun appel de collecte ni entry point. Le verrou uv retire aussi les dépendances devenues orphelines. |
| API Gateway, Data Pipeline, Knowledge Base et RAG Engine | README uniquement. Le dashboard utilise Runs ou son API simulée MSW. |
| Quatre rôles sous `agents/`, deux packages sous `packages/`, Docker et monitoring | README uniquement. Aucun module, configuration d'exécution ou étape CI ne les consommait. |

## Conséquences

Le dépôt conserve le profil Hermes, le dashboard, ses données simulées, la CLI et les artefacts. La CI garde les validations Python et dashboard ainsi que le build des deux packages Python actifs. Les décisions antérieures restent consultables comme historique. Le dossier de l'exemple e-commerce change, avec mise à jour de la procédure et du test CLI. [Exécution de référence](../../services/mission-engine/README.md#mission-e-commerce-tunisienne)
