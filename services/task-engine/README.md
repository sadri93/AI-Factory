# Task Engine

Le moteur est gelé comme référence déterministe pour le scénario `task-graph-demo` de la CLI. Les missions interactives utilisent les mécanismes natifs de Hermes. [ADR 0010](../../docs/adr/0010-premier-cas-usage-commercial.md)

Le moteur exécute localement un graphe statique de fonctions asynchrones. Le code appelant construit les tâches, injecte les adaptateurs et fournit les entrées initiales. Le moteur gère les dépendances, la concurrence et les états techniques. [ADR 0008](../../docs/adr/0008-task-engine-local.md)

## Contrat

`run_graph` reçoit des `TaskSpec`, une limite de concurrence positive et, en option, un identifiant UUID et un rappel `on_transition`. Une tâche reçoit un `TaskContext` immuable et les sorties de ses dépendances directes dans un mapping en lecture seule. Le contexte expose l’identifiant d’exécution, celui de la tâche et l’échéance monotone éventuelle, dans le référentiel de `asyncio.get_running_loop().time()`. Le code appelant choisit la représentation des valeurs et transmet de préférence des références d’artefacts pour les contenus volumineux.

| État | Déclencheur |
| --- | --- |
| `pending` | Le graphe entier a été validé, la tâche attend son lancement. |
| `running` | L’exécution de la tâche commence. |
| `succeeded` | L’action a renvoyé sa valeur. |
| `failed` | L’action a levé une exception ordinaire. |
| `timed_out` | Le délai coopératif de la tâche a expiré, ou l’action a signalé un `TimeoutError`. |
| `blocked` | Au moins un prérequis direct s’est terminé sans succès. |
| `cancelled` | Le graphe a été annulé avant la fin de la tâche. |

Le bilan normal contient un résultat terminal par tâche. Les branches indépendantes peuvent terminer malgré un échec. Lors d’une annulation, le moteur attend la fin du nettoyage des tâches actives, signale les annulations via le rappel et propage `CancelledError` à l’appelant. L’échéance optionnelle concerne le temps d’exécution de la tâche. Une action reste responsable de ses opérations bloquantes et de ses délais externes.

Le rappel reçoit uniquement l’UUID d’exécution, l’identifiant de tâche, l’état et l’horodatage UTC. Il s’exécute dans la boucle asyncio et doit rester rapide. Les notifications vivent en mémoire pendant l’exécution.
