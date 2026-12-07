# Fleet Engine

Le service recevra des références de sources, récupérera les documents web et en extraira le contenu principal pour `data-pipeline`. [Documentation de Data Pipeline](../data-pipeline/README.md)

La stack prévue combine `asyncio` pour les entrées-sorties concurrentes, `curl-cffi` pour les requêtes HTTP, Trafilatura pour l’extraction et Pydantic pour la validation aux frontières du service.

Le package `fleet_engine` se trouve sous `src/`. Le répertoire `tests/` contient le test d’import asynchrone. [Commandes d’installation et de vérification](../../README.md)
