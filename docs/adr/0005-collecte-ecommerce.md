# ADR 0005 — Collecte parallèle de catalogues publics

## Contexte

La mission e-commerce doit relever des prix et des promotions sur au moins cinq sites tunisiens, puis permettre de rattacher chaque donnée à sa page source. La recherche Hermes fournit des URL, tandis que les pages publiques exposent des prix balisés en JSON-LD et dans le HTML. Les règlements d’exploration, les formats de catalogue et l’accès peuvent différer par site.

## Décision

Réutiliser le contrat Mission, son runner, la CLI et le processus isolé de Hermes. Lorsqu’une mission fournit des requêtes, appeler `web_search` par le dispatcher Python de Hermes. Une mission peut aussi confier la formulation des requêtes à `AIAgent` avec le toolset `search`. Les URL proviennent des résultats de l’outil dans les deux cas. [Dispatcher Hermes](https://hermes-agent.nousresearch.com/docs/developer-guide/tools-runtime) · [Interface Python](https://hermes-agent.nousresearch.com/docs/guides/python-library)

Le scénario, ses modèles, son extracteur et ses rapports sont intégrés dans `mission_engine_demos.ecommerce`. La composition locale enregistre cette démonstration dans le registre commun. [ADR 0007](0007-registre-scenarios.md)

La collecte lit le HTML par HTTP direct sous l’identité `AIFactory`. Le scénario groupe les URL par domaine et borne la concurrence. Le client HTTP respecte `robots.txt`, les redirections autorisées et les refus HTTP. Le HTML est persisté comme artefact générique avant l’extraction. L’extracteur e-commerce relit cet artefact et exploite le JSON-LD et les cartes produit reconnues. Chaque champ publié conserve sa valeur source et un repère dans la page. Les rapports terminal, JSON et HTML sont dérivés du même résultat typé. [ADR 0006](0006-artefacts-acquisition.md) · [Protocole robots.txt](https://www.rfc-editor.org/rfc/rfc9309.html)

## Conséquences

Les prix correspondent au contenu reçu à la date indiquée. La prise en charge varie selon le balisage et le rapport signale les formats non reconnus. Le niveau d’accès d’un site peut réduire l’échantillon. Les limites s’appliquent séparément à la découverte, à la durée HTTP et à la taille reçue. Le rapport permet de suivre le coût d’inférence indépendamment de celui de la recherche web. [Périmètre et exécution](../../services/mission-engine/README.md#mission-e-commerce-tunisienne)
