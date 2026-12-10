# ADR 0002 — MVP Hermes-first

> Le périmètre du MVP a été remplacé par le parcours interactif de l’[ADR 0009](0009-hermes-runtime.md).

## Contexte

AI Factory doit démontrer qu’une mission de recherche multi-agent peut aboutir à un rapport vérifiable. Hermes Agent fournit déjà des outils de recherche web, d’extraction et de délégation. Leur comportement sur les sources, les volumes et les budgets du projet reste à mesurer.

## Décision

Utiliser `web_search`, `web_extract` et `delegate_task` de Hermes pour le POC et le MVP. AI Factory porte le suivi de mission, le traitement minimal, le stockage persistant avec provenance, la recherche de passages par RAG et le rapport sourcé. Ces responsabilités s’inscrivent dans les répertoires existants. [Architecture du MVP](../architecture/README.md#mvp-hermes-first)

Reporter l’implémentation de Fleet Engine jusqu’à ce qu’une limite de passage à l’échelle, de coût ou de performance soit mesurée sur une charge représentative, reproduite et attribuée à la collecte. Toute proposition de mise en œuvre précisera les capacités à ajouter et le bénéfice attendu. [Audit de la collecte](../research/audit-hermes-first.md#cache-et-observations-commerciales)

## Conséquences

Le parcours initial dépend de la couverture, des quotas et de la latence du backend web utilisé par Hermes. Les extractions partielles et les échecs sont visibles dans le suivi de mission. La conservation durable des passages et des références permet de vérifier et de réutiliser les résultats de la collecte.

L’intégration peut commencer par une exécution locale. Le choix du transport, du backend de stockage et du mécanisme d’indexation sera précisé lors de l’implémentation des composants concernés.

La couche locale d’artefacts conserve les observations avant leur exploitation. Le pipeline pourra consommer ces observations et garder leur provenance dans les étapes suivantes du MVP. [ADR 0006](0006-artefacts-acquisition.md)
