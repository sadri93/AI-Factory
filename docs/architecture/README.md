# Architecture cible

Le monorepo rassemble les agents, services et contrats d’AI Factory. Le MVP réutilise Hermes Agent pour la recherche web, l’extraction et la délégation. AI Factory relie ces capacités au suivi de mission, à la conservation des sources et à la restitution sourcée. [ADR 0002](../adr/0002-mvp-hermes-first.md)

## POC Hermes Agent

Le POC valide les appels d’outils sur une mission courte en session CLI. Il utilise un modèle OpenRouter compatible avec les appels d’outils et un backend web configuré explicitement. Firecrawl est un candidat pour couvrir les deux opérations web avec un seul backend.

| Capacité | Vérification |
| --- | --- |
| Recherche web | Appeler `web_search` et vérifier la pertinence des URL candidates. [Outils web Hermes](https://hermes-agent.nousresearch.com/docs/user-guide/features/web-search) |
| Extraction | Appeler `web_extract` sur les URL retenues et vérifier le texte restitué, les troncatures et les erreurs par source. [Outils web Hermes](https://hermes-agent.nousresearch.com/docs/user-guide/features/web-search) |
| Délégation | Utiliser `delegate_task` pour confier une recherche à un sous-agent. Vérifier que son résumé permet au parent de sélectionner les sources avant d’extraire les preuves. [Délégation Hermes](https://hermes-agent.nousresearch.com/docs/user-guide/features/delegation) |

Le POC reprend la question du scénario de bout en bout et livre un relevé de sources local et un court rapport Markdown. Un appel en lecture seule sur un serveur MCP existant constitue un essai d’intégration indépendant. [Scénario de recherche](#mission-de-recherche-de-bout-en-bout) · [Client MCP Hermes](https://hermes-agent.nousresearch.com/docs/user-guide/features/mcp)

## MVP Hermes-first

Le MVP prolonge le POC par une exécution locale pilotée par `mission-engine`. Le moteur suit l’état des étapes et rattache leurs résultats et erreurs à la mission. L’agent manager prépare le plan de recherche. Le parent Hermes délègue la découverte et récupère les résultats des sous-agents. L’extraction des preuves est pilotée par le parent à partir des URL retenues, afin que le pipeline reçoive le contenu extrait et sa provenance.

Le noyau exécute une fonction asynchrone qui produit un résultat typé. La CLI de démonstration sélectionne cette fonction dans le registre et compose les capacités utiles au scénario. L’adaptateur Hermes lance une session dédiée avec les outils web. Une mission JSON fixe l’objectif, la langue et les limites d’exécution. La délégation de tâches et le passage des extraits au pipeline relèvent des étapes suivantes du MVP. [Contrats et exécution](../../services/mission-engine/README.md) · [ADR 0007](../adr/0007-registre-scenarios.md)

La mission e-commerce réutilise le runner et Hermes pour la découverte d’URL. Elle collecte les pages publiques en parallèle et les persiste en artefacts, avant l’extraction des offres et la génération des rapports. Un autre consommateur peut relire les mêmes octets. Les scénarios locaux composent les capacités d’acquisition et d’exploitation, tandis que le runner suit les résultats et le temps d’exécution. [ADR 0005](../adr/0005-collecte-ecommerce.md) · [ADR 0006](../adr/0006-artefacts-acquisition.md)

Le scénario `task-graph-demo` utilise Task Engine pour ordonnancer un graphe local statique. Le moteur exécute uniformément les fonctions asynchrones et rapporte leurs états techniques. Mission Engine fournit l’identifiant de mission, le scénario compose l’appel à Hermes et les traitements déterministes, puis qualifie et publie le résultat. [Task Engine](../../services/task-engine/README.md) · [ADR 0008](../adr/0008-task-engine-local.md)

| Étape | Composant | Résultat |
| --- | --- | --- |
| Planification et suivi | [Mission Engine](../../services/mission-engine/) et [agent manager](../../agents/manager/) | Mission identifiée, plan, état des étapes et bilan d’exécution. |
| Découverte | [Agent de découverte](../../agents/discovery/) | URL candidates issues de `web_search`, accompagnées d’un motif de sélection. |
| Recherche et extraction | [Agent de recherche](../../agents/research/) | Passages issus de `web_extract`, avec URL, titre, date de consultation, langue d’origine et indications d’échec ou de troncature. |
| Traitement minimal | [Data Pipeline](../../services/data-pipeline/) | Structure validée, métadonnées normalisées et doublons de contenu rapprochés. Le texte source reste dans sa langue d’origine et les références de provenance sont conservées. |
| Stockage durable | [Base de connaissances](../../services/knowledge-base/) | Documents et passages accessibles après redémarrage, avec identifiants stables, provenance et association aux missions qui les ont utilisés. |
| Recherche dans le corpus | [RAG Engine](../../services/rag-engine/) | Passages pertinents pour la question, retrouvés à partir d’un index du corpus persistant et accompagnés de leurs identifiants. L’index peut être reconstruit à partir de la base. |
| Analyse et rapport | [Agent d’analyse](../../agents/analysis/) | Rapport Markdown rattaché à la mission. Les conclusions citent les passages retrouvés et leurs sources. Les lacunes et divergences sont explicites. |

L’entrée du pipeline contient le texte restitué par `web_extract` et les métadonnées associées à chaque URL. Le rapport cite les identifiants de passage renvoyés par le RAG. Les composants partagent dans `shared-models` les contrats nécessaires à ces échanges. Une extraction répétée du même contenu peut réutiliser les identifiants persistés. Une modification du texte doit préserver les passages déjà cités dans les rapports précédents. Les choix de transport, de stockage et d’indexation seront documentés à l’implémentation.

### Mission de recherche de bout en bout

**Question proposée** — Comment uv et pip contribuent-ils à l’installation reproductible des dépendances d’un projet Python 3.12 ?

La comparaison sert de sujet de recherche pour vérifier la collecte et les citations. Les packages d’AI Factory suivent la procédure d’installation verrouillée avec uv. [Installation du monorepo](../../README.md#installation-locale)

1. Le manager prépare le plan. Le parent délègue la recherche de sources publiques et reçoit les URL candidates.
2. Le parent sélectionne deux ou trois sources, lance l’extraction et transmet au pipeline les extraits et leur provenance. Un échec ou une troncature est enregistré avec la source concernée. Si les preuves sont insuffisantes, la mission consigne cette limite dans son résultat.
3. Le pipeline valide les données et la base conserve les documents et leurs passages. Après redémarrage, vérifier qu’ils sont consultables par identifiant et que le RAG les retrouve pour la question. Réexécuter la collecte sur le même contenu pour vérifier la déduplication et la conservation des liens de provenance.
4. L’agent d’analyse rédige un rapport Markdown en français à partir des passages retrouvés. Contrôler que chaque citation renvoie à un passage consultable et que celui-ci étaye la conclusion.

Relever le modèle, le backend, le nombre de sources demandées et exploitables, les échecs et troncatures, le temps de collecte, la durée de la mission et les coûts mesurables. Ces données servent à comparer les exécutions et à diagnostiquer les écarts.

### Conditions de réexamen de Fleet Engine

Mesurer la collecte sur un scénario représentatif avec des objectifs explicites de volume, de durée et de budget. Reproduire les écarts qui empêchent de tenir ces objectifs, par exemple un plafond de débit, une latence de collecte trop élevée ou un coût par source exploitable au-delà du budget. Attribuer l’écart à la recherche ou à l’extraction avant d’évaluer un service de collecte.

Ajuster le backend Hermes et les paramètres adaptés à l’écart observé, comme la taille des lots ou la concurrence, puis comparer les résultats à charge équivalente. Si la limite persiste, documenter dans un ADR les mesures, le besoin prioritaire, le bénéfice attendu de Fleet Engine et son coût d’exploitation. Le package existant est le point d’extension si cette décision est prise. Les résultats d’un collecteur spécialisé emprunteront la même interface d’entrée du pipeline.

## Organisation du monorepo

| Répertoire | Responsabilité |
| --- | --- |
| [`services/`](../../services/) | Orchestration de mission, traitement, stockage et recherche dans le MVP. Collecte spécialisée selon les mesures et API publique dans une étape ultérieure. |
| [`agents/`](../../agents/) | Planification, découverte, recherche et analyse. |
| [`packages/`](../../packages/) | Contrats de données et utilitaires génériques partagés, indépendants des services et des agents. |
| [`infrastructure/`](../../infrastructure/) | Exécution, conteneurisation et observabilité opérationnelle. |
| [`apps/`](../../apps/) | Tableau de bord qui lance les missions et présente leur état et leurs résultats. Il s’appuie sur une API simulée par MSW jusqu’à la disponibilité d’`api-gateway`. [Socle du tableau de bord](../../apps/dashboard/README.md) · [ADR 0004](../adr/0004-dashboard-foundation.md) |
| [`docs/`](../) | Architecture, décisions structurantes, feuille de route et avancement. |

Chaque composant porte son implémentation et ses tests. Les échanges passent par des interfaces explicites et le MVP utilise les répertoires existants.
