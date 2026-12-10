# Tableau de bord

Le tableau de bord permet de lancer des missions de recherche, de suivre leur progression et de consulter leurs résultats, leurs sources, leurs erreurs, l’activité des agents et les métriques d’exécution. Il est indépendant du domaine des missions : sujets, langues et sources sont traités de manière générique. [ADR 0004](../../docs/adr/0004-dashboard-foundation.md)

Le mode Hermes permet de lancer une mission réelle en langage naturel depuis le même tableau de bord. Le mode de démonstration utilise [MSW](https://mswjs.io/) pour la vue d’ensemble, l’historique et les agents simulés.

## Pile technique

| Besoin | Choix |
| --- | --- |
| Interface et typage | React 19, TypeScript, Vite |
| Gestion des paquets | pnpm, verrouillé par `pnpm-lock.yaml` |
| Données serveur | TanStack Query, avec validation des réponses par Zod |
| Navigation | React Router, pages chargées à la demande |
| Styles et composants | Tailwind CSS 4, composants shadcn/ui (Radix), thèmes clair et sombre |
| Graphiques | Recharts via le composant `chart` de shadcn/ui |
| API simulée | MSW dans le navigateur et dans les tests |
| Qualité | Vitest et Testing Library, oxlint, Prettier |

## Organisation du code

```text
src/
├── api/          Couche d’accès à l’API, seule dépendance réseau des fonctionnalités
├── app/          Routes, fournisseurs globaux et mise en page
├── features/     Fonctionnalités autonomes : overview, missions, agents
│   └── <feature>/{components,hooks,lib,pages}
├── components/ui Primitives shadcn/ui générées
├── shared/       Composants et clés de requêtes partagés entre fonctionnalités
├── theme/        Thème clair, sombre ou système
├── mocks/        API simulée : données déterministes, magasin en mémoire, handlers MSW
└── lib/          Utilitaires génériques (formatage, environnement)
tests/            Tests unitaires et d’intégration
```

Les fonctionnalités importent les données uniquement depuis `@/api`. Les requêtes TanStack Query sont définies dans le dossier `hooks/` de chaque fonctionnalité et leurs clés dans `src/shared/query-keys.ts`, afin qu’une fonctionnalité puisse invalider les données d’une autre sans en dépendre.

## Mode Hermes

Après avoir démarré le [profil Hermes local](../../infrastructure/hermes/README.md), ouvrir un second terminal. La variable `HERMES_API_KEY` est fournie au processus Vite depuis la configuration locale. Les variables de mode se configurent avant de lancer Vite.

```sh
pnpm install --frozen-lockfile
VITE_ENABLE_HERMES=true pnpm dev
```

Ouvrir l'adresse `http://127.0.0.1:5173` affichée par Vite, puis **New mission**. Saisir un brief de recherche sur des sources autorisées et cliquer sur **Launch mission**. Le détail montre le statut natif, les événements reçus, les erreurs, les métriques disponibles et le rapport. **Stop mission** demande à Hermes d'interrompre le tour. Un rechargement reprend le suivi par l'identifiant présent dans l'URL pendant la rétention du run.

Le proxy local Vite transmet les appels Runs de même origine et garde la clé côté serveur. Les paramètres du modèle et les permissions sont définis dans le profil Hermes. Lancer `pnpm dev` sans la variable de mode pour retrouver l'interface de démonstration. [Contrat Hermes Runs](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/features/api-server.md)

Le protocole commercial décrit le premier brief freelance et ses critères de validation. Les mesures antérieures restent disponibles pour comparaison. [Protocole du POC](../../docs/poc/sales-intelligence/README.md) · [Référence e-commerce](../../docs/legacy/ecommerce/README.md)

## Couche API de démonstration

`src/api/` regroupe la configuration, un client `fetch` qui valide chaque réponse avec Zod et convertit toute erreur en `ApiError`, ainsi que les fonctions par ressource (`listMissions`, `getMission`, `createMission`, `listAgents`, `getOverview`).

Les schémas de `src/api/schemas/` sont des modèles de vue provisoires propres au tableau de bord. Ils reprennent les notions du résultat de mission de `mission-engine` sans en constituer le contrat. Le client Hermes applique ses propres schémas aux réponses de l’API Runs. Les fonctionnalités importent les deux clients via `src/api/index.ts`.

| Méthode | Chemin simulé | Usage |
| --- | --- | --- |
| `GET` | `/api/overview` | Indicateurs, activité quotidienne et missions récentes |
| `GET` | `/api/missions?status=&search=` | Historique filtrable |
| `POST` | `/api/missions` | Création d’une mission |
| `GET` | `/api/missions/:missionId` | Détail : rapport, sources, erreurs, activité, métriques |
| `GET` | `/api/agents` | Agents, hiérarchie de délégation et charge |

L’historique simulé contient des missions terminées, dont des échecs et des résultats partiels. Une mission de démonstration est en cours au chargement et se termine en un peu plus d’une minute. Une mission créée depuis l’interface passe par les états `queued`, `running` puis `succeeded` en une dizaine de secondes. Les pages interrogent l’API tant qu’une mission est active. Les données simulées sont régénérées à chaque chargement de page.

## Installation et commandes

Le tableau de bord requiert Node.js 24 (`.nvmrc`) et la version de pnpm déclarée dans `packageManager`, disponible par exemple avec `corepack enable`. Les commandes s’exécutent depuis `apps/dashboard`.

```sh
pnpm install --frozen-lockfile
pnpm dev            # serveur de développement avec l’API simulée
pnpm lint           # oxlint
pnpm format:check   # Prettier
pnpm typecheck      # TypeScript
pnpm test           # Vitest
pnpm build          # build de production dans dist/
```

| Variable | Effet | Valeur par défaut |
| --- | --- | --- |
| `VITE_API_BASE_URL` | Préfixe des appels à l’API | `/api` |
| `VITE_ENABLE_MOCKS` | `false` désactive MSW et envoie les requêtes à l’API configurée | activé en mode démonstration |
| `VITE_ENABLE_HERMES` | `true` active les pages et le transport Hermes | désactivé |
| `HERMES_API_KEY` | Clé d'accès au serveur Hermes, transmise seulement par Vite | requise en mode Hermes |
| `HERMES_API_PORT` | Port du gateway sur la boucle locale | `8642` |

## Tests

Les tests s’exécutent sans réseau. MSW sert l’API simulée dans Node.js avec une horloge fixe. Ils couvrent le client API, le cycle de vie simulé des missions, la validation du formulaire, l’analyse du rapport, la hiérarchie des agents et les parcours principaux : vue d’ensemble, filtres de l’historique, onglets du détail, création d’une mission, visualisation des agents et changement de thème.

## Limites connues

- L’interface est en anglais. L’internationalisation de l’interface reste à prévoir. Les objectifs, rapports et sources restent dans leur langue d’origine.
- Le rendu du rapport couvre les titres, les listes, les paragraphes et les liens HTTP(S).
- Le mode Hermes est mono-opérateur. L'historique transversal, la consultation des preuves persistées et la ventilation des coûts entre agents et fournisseurs sont des incréments ultérieurs.
