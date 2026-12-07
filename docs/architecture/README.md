# Architecture AI Factory

Hermes Agent possède l'exécution et le suivi des missions interactives. AI Factory apporte un tableau de bord métier, des critères de qualité et des données vérifiables avec leur provenance. Chaque nouveau développement examine les extensions natives disponibles avant d'introduire du code. [ADR 0009](../adr/0009-hermes-runtime.md) · [Audit](../research/audit-hermes-first.md)

## MVP Hermes-first

```mermaid
flowchart LR
    A[Dashboard React] --> B[Proxy Vite local]
    B --> C[API Runs du gateway Hermes]
    C --> D[Agent principal]
    D --> E[Recherche et extraction web]
    D --> F[Délégation native à la demande]
    F --> E
    D --> G[Rapport sourcé]
    G --> C
    C -->|État, événements, résultat| A
```

| Couche | Responsabilité |
| --- | --- |
| Dashboard | Saisie libre, suivi du run, activité, arrêt, affichage du rapport et liens HTTP(S) affichés comme références. [Application](../../apps/dashboard/README.md) |
| Transport local | Le proxy Vite injecte la clé de Hermes et limite l'accès aux routes consommées par le dashboard. Le runtime et le proxy écoutent sur la boucle locale. [Configuration](../../infrastructure/hermes/README.md) |
| Hermes | Admission idempotente, état, session et outils. Le parent construit le plan, utilise les outils web et décide si une délégation est utile. Le profil de recherche fixe le modèle et la liste d'outils. [API Runs](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/features/api-server.md) |
| Preuves | Les sorties d'outils et extraits d'une session servent à vérifier le rapport natif. L'Artifact Store actuel permet de vérifier et rejouer les captures du parcours de référence. Une intégration supplémentaire sera décidée après comparaison. [Contrat artefacts](../adr/0006-artefacts-acquisition.md) |

Runs fournit l'identifiant et l'état du tour. Le dashboard récupère l'état via GET et écoute les événements d'outils et de sous-agents via SSE. Le navigateur conserve l'identifiant dans l'URL. La visualisation après rechargement dépend de la rétention du runtime. La vue distingue un diagnostic d'échec d'un rapport. Les données collectées et les états sont stockés par Hermes dans son profil.

La délégation en ligne permet à un parent de poursuivre une fois les enfants terminés dans le même tour. Pour des tâches qui dépassent ce périmètre, le Kanban natif permet les assignations, les dépendances et la reprise. Le cron natif est la piste pour les missions récurrentes. [Délégation](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/features/delegation.md) · [Audit orchestration](../research/audit-hermes-first.md#exécution-et-orchestration)

### Mission de recherche de bout en bout

Le brief tunisien demande des vendeurs de chaussures de sport, des produits et des observations vérifiables sur les prix et promotions. L'utilisateur ouvre **New mission** dans le mode Hermes, saisit la demande et suit l'exécution. Le rapport cite la page marchande, la date et une preuve pour les valeurs significatives, et indique les lacunes. La vérification compare les sorties natives aux captures de la collecte de référence. [Brief](../poc/hermes/chaussures-tunisie.txt) · [Mesures](../poc/hermes/chaussures-tunisie.md)

### Conditions de réexamen de Fleet Engine

Une limite persistante de coût, de débit ou de couverture se mesure d'abord par source exploitable, sur le backend web et le navigateur de Hermes. Si un backend ne suffit pas pour des pages autorisées, évaluer un outil libre de collecte ou d'extraction sur le même lot. Toute extension conserve la provenance des captures et les motifs de refus. [Audit de la collecte](../research/audit-hermes-first.md#cache-et-observations-commerciales)

## POC Hermes Agent

Le premier POC a confirmé la recherche web, l'extraction, deux enfants en parallèle et un accès MCP en lecture seule. La CLI de Mission Engine a ensuite montré l'archivage des captures et leur retraitement hors réseau. Ces essais forment la référence comparative de la mission interactive. [POC CLI](../poc/hermes/README.md) · [Mission Engine](../../services/mission-engine/README.md)

## Organisation du monorepo

| Répertoire | Responsabilité |
| --- | --- |
| `apps/dashboard` | Présentation et interaction avec l'API native en mode Hermes. Démonstration MSW et tests hors réseau. |
| `infrastructure/hermes` | Profil local et documentation d'intégration. |
| `services/mission-engine` et `services/task-engine` | CLI de référence, collecte et preuves existantes, graphe comparatif. |
| `agents/`, autres `services/` et `packages/` | Descriptions et squelettes historiques. Les décisions de remplacement ou de retrait figurent dans l'audit. |
| `docs/` | Vision, progression, ADR, audits et mesures. |
