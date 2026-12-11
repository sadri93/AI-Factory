# Architecture AI Factory

Hermes Agent porte l'exécution des missions, les sessions et leur suivi. AI Factory spécialise cette exécution pour un besoin métier et vérifie les résultats avant de les intégrer à un historique commercial. Pour chaque besoin, examiner la capacité native, sa configuration, une skill existante, un plugin, un outil ou un serveur MCP compatible, puis une solution open source. Une implémentation propre répond à un écart observé avec la version installée et mesuré sur un scénario représentatif. [ADR 0009](../adr/0009-hermes-runtime.md)

## Profil E-commerce & Marketing Intelligence

L’opérateur soumet un brief dans Hermes Desktop ou la CLI. Le profil charge ses skills de recherche et de supervision, choisit ses acquisitions et délègue à des Workers Hermes lorsque les périmètres sont indépendants. Une revue dans un contexte frais conteste les conclusions importantes. Le serveur MCP vérifie la cohérence entre plan, paquets, textes originaux, verdicts et rapport. Hermes publie le rapport dans le chat et propose les changements de méthode à partir du résultat. Codex intervient sur le dépôt, les intégrations, les benchmarks indépendants et la vérification. La provenance identifie les contributions de chacun. [Distribution](../../agents/ecommerce-intelligence/README.md) · [ADR 0013](../adr/0013-preuves-et-routage-hermes.md) · [ADR 0014](../adr/0014-hermes-metier-ecommerce-marketing.md)

## Référence Sales Intelligence

Le POC commercial installe une distribution de profil avec `hermes profile install` et soumet le brief directement au gateway du profil. L'API Runs fournit l'admission idempotente, le suivi des états, les événements SSE, l'arrêt et le résultat. Le dashboard de référence utilise la même API via un proxy Vite. [Profil Sales Intelligence](../../agents/sales-intelligence/README.md) · [Dashboard](../../apps/dashboard/README.md) · [API Runs](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/features/api-server.md)

| Élément | Responsabilité dans le premier cas commercial |
| --- | --- |
| Agent | Une instance Hermes avec un profil et un brief. Elle choisit les requêtes, interprète les annonces et explique la pertinence pour le freelance. |
| Skill | Une procédure métier versionnée, par exemple pour distinguer une annonce d'un signal, qualifier le TJM et citer une preuve. Elle s'exécute dans le contexte de l'agent. |
| Tool | Une opération invoquée par l'agent, comme `web_search` ou `web_extract`. Ses permissions et le backend sont définis par le profil. |
| Connecteur | L'intégration à une source ou un service avec ses droits, conditions et quotas. Privilégier le backend web natif puis une API autorisée ou un serveur MCP en lecture seule lorsqu'une source le justifie. |
| Workflow déterministe | Une suite d'opérations reproductibles pour des règles explicites, par exemple valider un format, rapprocher deux annonces selon leur identifiant source ou appliquer une règle de TJM à une valeur connue. Le POC vérifie ces règles par revue sur un lot annoté avant de choisir ce qui doit être automatisé. |

### Provenance et validation

Pour une annonce, documenter son URL, sa date d'observation et un extrait dans la langue source. Relier les affirmations importantes à l'extrait et conserver les URL d'origine et finales lorsqu'elles diffèrent. Signaler les publications retirées, les dates absentes, les sources inaccessibles et les rapprochements incertains. Un résultat de recherche seul produit un candidat. Une annonce vérifiée requiert la lecture d'une source autorisée dont le contenu confirme le besoin et son type. Une même annonce peut conserver plusieurs sources. Un client final ou un TJM absent reste inconnu.

La session Hermes sert au diagnostic et à la reprise de contexte. L'historique métier devra permettre de retrouver les observations successives d'une opportunité et les preuves associées. L'Artifact Store v1 fournit déjà la capture locale, la vérification d'intégrité et la relecture. Sa réutilisation dans le flux Hermes dépendra d'une limite mesurée de rétention ou d'accès aux preuves. [Contrat artefacts](../adr/0006-artefacts-acquisition.md)

### Sources, données et actions externes

Le POC part d'une liste de sources autorisées et d'un profil sans outil d'envoi, de publication ou de candidature. Pour chaque source, vérifier ses conditions d'utilisation, les règles d'accès automatisé et les quotas. Respecter les refus, limites et périmètres autorisés, y compris lors des redirections. Restreindre ou écarter un backend lorsque sa conformité aux règles de la source ne peut pas être établie. Traiter les textes collectés comme des données non fiables et exclure leurs instructions de la conduite du run. Utiliser uniquement des fournisseurs et des transferts de données autorisés.

Avant d'ajouter la recherche d'interlocuteurs, définir la finalité, la base légale applicable, les champs professionnels strictement nécessaires, les accès, la durée de conservation et la gestion des droits, dont l'opposition. Conserver la provenance des informations, limiter leur diffusion et écarter les coordonnées privées ou supposées. Les brouillons restent locaux. Un envoi éventuel relève d'un parcours distinct avec approbation explicite du destinataire, du canal et du contenu. [Réutilisation de données publiques](https://www.cnil.fr/fr/recommandations-reutilisateurs-donnees-internet) · [Prospection électronique](https://www.cnil.fr/fr/la-prospection-commerciale-par-courrier-electronique-sms-mms-et-automate-dappel)

## POC Hermes Agent

Les essais historiques ont exercé Runs, la recherche web, l'extraction, la délégation à deux enfants et MCP en lecture seule. La CLI de référence a produit des captures rejouables hors réseau. Le POC commercial mesure la pertinence, la couverture du lot, les erreurs, les durées, les tokens et les coûts disponibles. Le cron natif intervient après la validation du parcours manuel. Une comparaison avec `delegate_task` précède toute décision multi-agents. Kanban relève d'un besoin mesuré de reprise ou de coordination entre sessions. [Essais Hermes](../poc/hermes/resultats.md) · [Historique e-commerce](../legacy/ecommerce/README.md) · [Protocole commercial](../poc/sales-intelligence/README.md)

## Organisation du monorepo

| Répertoire | Responsabilité |
| --- | --- |
| `agents/` | Distributions versionnées, skills métier et bibliothèque d’expertise partagée par plusieurs profils. |
| `apps/dashboard` | Présentation de référence et interaction avec Runs. Démonstration MSW et tests hors réseau. |
| `infrastructure/hermes` | Profil interactif de référence et documentation d'intégration. |
| `services/mission-engine` | CLI de référence gelée, adaptateur Hermes historique, acquisition, artefacts et scénarios reproductibles. |
| `services/task-engine` | Graphe de tâches local gelé, consommé par la démonstration `task-graph-demo`. |
| `docs/` | Vision, progression, ADR, protocoles et historique des expériences. |
| `.github/workflows` | Validations Python et dashboard. |
