# ADR 0004 — Socle du tableau de bord

> Le mode réel utilise désormais l’API native Hermes selon l’[ADR 0009](0009-hermes-runtime.md).

## Contexte

Le tableau de bord doit permettre de lancer des missions, de suivre leur exécution et de consulter leurs résultats sourcés. L’API publique n’existe pas encore et le format des résultats de `mission-engine` évoluera avec la délégation multi-agent, le pipeline et le RAG. L’interface doit pourtant être développée et testée dès maintenant, sans figer de contrat backend. [Architecture](../architecture/README.md#organisation-du-monorepo)

## Décision

Créer dans `apps/dashboard` une application React et TypeScript construite avec Vite et gérée avec pnpm. Le dépôt Python conserve uv, et l’application front-end dispose de son propre lockfile. Les composants proviennent de shadcn/ui sur Tailwind CSS, les graphiques de Recharts, la navigation de React Router et les données serveur de TanStack Query.

Organiser le code par fonctionnalité : vue d’ensemble, missions et agents. Isoler tout accès réseau dans `src/api`, qui valide les réponses avec Zod et expose des fonctions par ressource. Les schémas de cette couche sont des modèles de vue provisoires. Ils seront remplacés par un client généré depuis la spécification OpenAPI d’`api-gateway`, par exemple avec Orval, sans modifier les fonctionnalités.

Servir l’API par MSW en développement, en démonstration et dans les tests, à partir de données déterministes et d’un cycle de vie simulé des missions. Vérifier le tableau de bord dans un job CI distinct du job Python. [README du tableau de bord](../../apps/dashboard/README.md)

## Conséquences

L’interface peut évoluer indépendamment des services. Les écarts entre les modèles provisoires et l’API réelle seront corrigés dans `src/api` lors de l’intégration. Le build de démonstration embarque le service worker de MSW. Il doit être désactivé avec `VITE_ENABLE_MOCKS=false` dès qu’une API réelle est disponible.

Le monorepo comprend désormais deux chaînes d’outils, uv pour Python et pnpm pour le front-end. Les mises à jour de dépendances du tableau de bord passent par `pnpm-lock.yaml` et Node.js 24.
