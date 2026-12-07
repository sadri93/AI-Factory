# Feuille de route

La priorité est d’exécuter et d’évaluer une mission de bout en bout avec Hermes Agent avant de commencer l’implémentation de Fleet Engine. [Scénario et critères d’évaluation](architecture/README.md#mission-de-recherche-de-bout-en-bout) · [Avancement](PROGRESS.md)

| Chantier | Résultat visé |
| --- | --- |
| **Premier jalon — POC Hermes Agent** | Activer la clé OpenRouter dans Hermes sous WSL2 et vérifier une première réponse du modèle. Configurer ensuite le backend web et tester la recherche, l’extraction, la délégation et les appels d’outils. Produire un rapport sourcé et vérifier séparément la connexion à un serveur MCP existant. [Installation et configuration](HERMES-WSL.md) |
| **Après évaluation — Collecte et traitement** | Décider du rôle de `fleet-engine` à partir des écarts observés. Cibler les besoins de collecte et d’extraction qui justifient un développement dédié. Prévoir la validation, la normalisation et la déduplication dans `data-pipeline`. |
| Base de connaissances et RAG | Conserver les documents et leur provenance dans `knowledge-base`. Les indexer avec `rag-engine` pour retrouver des passages et produire des réponses sourcées. |
| Missions et agents | Gérer le cycle de vie des missions avec `mission-engine` et mobiliser les agents de planification, de découverte, de recherche et d’analyse. |
| Accès utilisateur | Permettre de lancer et de suivre les missions, puis de consulter leurs résultats et leurs sources depuis le tableau de bord via `api-gateway`. |
| Exécution et observabilité | Préparer la conteneurisation et la collecte des journaux, métriques et traces. |

La revue du POC s’appuiera sur le rapport, les extraits qui le justifient, les échecs de collecte et les mesures disponibles. Consigner dans un ADR les choix durables sur Hermes et Fleet Engine lorsqu’ils seront arrêtés.
