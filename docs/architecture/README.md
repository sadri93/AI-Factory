# Architecture cible

Le monorepo rassemble des composants aux responsabilités et aux interfaces distinctes. Le socle installe le package `fleet-engine` et documente les autres composants dans leurs README.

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
