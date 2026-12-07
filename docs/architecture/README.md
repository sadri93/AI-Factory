# Architecture cible

Le monorepo rassemble des composants aux responsabilités et aux interfaces distinctes. Le socle installe le package `fleet-engine` et documente les autres composants dans leurs README.

## POC Hermes Agent

Le POC précède l’implémentation de Fleet Engine. Il évalue Hermes dans une session CLI ponctuelle, avec un modèle OpenRouter compatible avec le *tool calling* et un backend web configuré explicitement. Firecrawl est un candidat pour couvrir les deux opérations web avec un seul backend. Le POC produit un rapport Markdown et un relevé de sources local. Les services du monorepo font partie de la cible décrite plus bas.

| Capacité | Réutilisation pour le POC | Responsabilité d’AI Factory |
| --- | --- | --- |
| Recherche web | `web_search` utilise le backend sélectionné. Hermes permet de choisir des backends distincts pour la recherche et l’extraction. [Outils web Hermes](https://hermes-agent.nousresearch.com/docs/user-guide/features/web-search) | Définir les critères de découverte et de sélection. Mesurer la pertinence et la diversité avant d’envisager un classement propre au projet. |
| Extraction | `web_extract` récupère le texte lisible à partir d’URL. Les pages longues peuvent être tronquées dans le résultat présenté à l’agent. [Outils web Hermes](https://hermes-agent.nousresearch.com/docs/user-guide/features/web-search) | Conserver les extraits utiles dans leur langue d’origine et leur provenance. Réserver la collecte spécialisée, les formats mal couverts et les reprises à Fleet Engine si les essais montrent un besoin. Le stockage durable et la normalisation relèvent des composants prévus. |
| Délégation | `delegate_task` lance un sous-agent au contexte isolé qui hérite des outils activés. En session ponctuelle, le parent attend son résultat. Le résumé du sous-agent remonte au parent. [Délégation Hermes](https://hermes-agent.nousresearch.com/docs/user-guide/features/delegation) | Donner au sous-agent un objectif de découverte et une forme de résultat. Garder l’extraction des preuves chez le parent pour conserver les passages utilisés dans le rapport. Le suivi durable du cycle de vie des missions relève de `mission-engine`. |
| MCP | Hermes se connecte à des serveurs MCP locaux via stdio ou distants via HTTP et permet de sélectionner les outils exposés. Tester à part un appel en lecture sur un serveur existant. [Client MCP Hermes](https://hermes-agent.nousresearch.com/docs/user-guide/features/mcp) | Définir les contrats et développer un adaptateur ou un serveur MCP uniquement si une capacité propre à AI Factory doit être exposée. |
| OpenRouter | Hermes prend en charge OpenRouter comme fournisseur d’inférence. Choisir un modèle compatible avec les appels d’outils et vérifier ces appels en pratique. Le backend web Hermes se règle séparément. [Fournisseurs Hermes](https://hermes-agent.nousresearch.com/docs/integrations/providers) · [Appels d’outils OpenRouter](https://openrouter.ai/blog/tutorials/tool-calling/) | Choisir le modèle et relever la latence et le coût disponible pour la mission. La synthèse repose sur le modèle. Le format du rapport et la vérification des citations relèvent du projet. |

### Mission de recherche de bout en bout

**Question proposée** — Comment uv et pip contribuent-ils à l’installation reproductible des dépendances d’un projet Python 3.12 ?

1. **Découvrir.** Le parent délègue à un sous-agent la formulation de requêtes complémentaires et la recherche de sources publiques. Le sous-agent privilégie les documentations officielles, écarte les doublons et renvoie les URL candidates avec une justification par source.
2. **Collecter.** Le parent retient deux ou trois sources, appelle `web_extract` et relève pour chacune l’URL, le titre, la date de consultation, les passages utiles dans leur langue d’origine et les éventuels échecs ou troncatures. Si une conclusion manque d’appui, il affine la recherche ou signale la lacune.
3. **Restituer.** Le parent génère un court rapport Markdown en français. Chaque conclusion est reliée à une source et à un passage du relevé. Le rapport indique les limites et les questions restées ouvertes.

**Évaluation proposée.** Relancer la même mission et contrôler manuellement les citations et leur correspondance avec les extraits. Examiner la pertinence des sources, les échecs d’extraction et la qualité du rapport. Noter le modèle, le backend, la durée et les coûts mesurables. Le test MCP est un essai d’intégration indépendant du rapport. Le bilan identifie les capacités à réutiliser et les écarts qui justifieraient un développement dans Fleet Engine.

## Composants cibles

| Répertoire | Responsabilité |
| --- | --- |
| [`services/`](../../services/) | Fournir les capacités de collecte, de traitement, de stockage, de recherche et d’orchestration. |
| [`agents/`](../../agents/) | Apporter des capacités spécialisées de planification, de découverte, de recherche et d’analyse. |
| [`packages/`](../../packages/) | Partager les contrats de données et les utilitaires génériques utilisés par plusieurs composants. |
| [`infrastructure/`](../../infrastructure/) | Définir les moyens d’exécuter et d’observer les composants. |
| [`apps/`](../../apps/) | Fournir l’interface utilisateur et accéder aux capacités du système via l’API publique. |
| [`docs/`](../) | Décrire le projet et son architecture, suivre son avancement et consigner les décisions structurantes. |

## Flux prévus

- **Collecte et indexation.** `fleet-engine` collecte les sources et en extrait le contenu. `data-pipeline` prépare ces données pour `knowledge-base`, qui conserve les documents et leur provenance. `rag-engine` indexe les documents et s’appuie sur les passages retrouvés pour répondre aux questions.
- **Exécution d’une mission.** Le tableau de bord passe par `api-gateway` pour déposer et suivre une mission. `mission-engine` gère son cycle de vie. L’agent manager propose un plan qui fait intervenir les agents de découverte, de recherche et d’analyse selon la mission.
- **Dépendances partagées.** Les composants peuvent utiliser `shared-models` pour leurs contrats et `shared-utils` pour les fonctions génériques. Ces packages sont indépendants des services et des agents.

Chaque service ou agent porte son implémentation et ses tests. Les échanges entre composants passent par des interfaces explicites. Le transport et le déploiement seront documentés lors de l’implémentation des premiers échanges.
