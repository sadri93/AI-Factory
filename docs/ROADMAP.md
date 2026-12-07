# Feuille de route

Les chantiers ci-dessous décrivent les capacités prévues dans l’architecture. Le suivi indique les jalons réalisés. [Architecture cible](architecture/README.md) · [Avancement](PROGRESS.md)

| Chantier | Résultat visé |
| --- | --- |
| Collecte et traitement | Récupérer et extraire le contenu des sources avec `fleet-engine`, puis le valider, le normaliser et le dédupliquer avec `data-pipeline`. |
| Base de connaissances et RAG | Conserver les documents et leur provenance dans `knowledge-base`. Les indexer avec `rag-engine` pour retrouver des passages et produire des réponses sourcées. |
| Missions et agents | Gérer le cycle de vie des missions avec `mission-engine` et mobiliser les agents de planification, de découverte, de recherche et d’analyse. |
| Accès utilisateur | Permettre de lancer et de suivre les missions, puis de consulter leurs résultats et leurs sources depuis le tableau de bord via `api-gateway`. |
| Exécution et observabilité | Préparer la conteneurisation et la collecte des journaux, métriques et traces. |
