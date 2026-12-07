# ADR 0007 — Composition explicite des scénarios

> Cette décision décrit la CLI de référence. Les missions interactives suivent l’[ADR 0009](0009-hermes-runtime.md).

## Contexte

La collecte et les artefacts sont indépendants du domaine marchand. L’ancienne composition importait encore le modèle e-commerce dans `mission_engine.scenarios` et sélectionnait son traitement par un branchement spécifique. Ajouter un scénario demandait de modifier ce module du noyau.

## Décision

Mettre la CLI de démonstration et ses scénarios dans `mission_engine_demos`. Le package Python `mission_engine` expose le runner, le registre de scénarios et les capacités techniques. Les dépendances d’import vont de la démonstration vers le noyau. La recherche web via Hermes reçoit ses consignes du scénario. L’acquisition HTTP reçoit sa politique de périmètre et le stockage d’artefacts reste indépendant de leurs usages. [ADR 0003](0003-mission-engine-core.md) · [ADR 0006](0006-artefacts-acquisition.md)

Le point de composition enregistre un nom, un modèle d’entrée et une fonction asynchrone pour chaque scénario. Le registre résout le champ JSON `scenario` et valide les paramètres avec le modèle associé. Il prend aussi en charge un scénario par défaut et des sélecteurs hérités fournis à l’enregistrement. La CLI installe ainsi les deux démonstrations actuelles tout en conservant la commande `mission-engine` et les fichiers de mission existants.

## Conséquences

Une intégration peut créer son registre, y enregistrer son scénario et appeler le runner avec son propre contexte. Le registre ne charge que les fonctions que l’intégration lui donne. Le wheel distribue les deux packages Python pour conserver la commande et ses exemples. Un test bloque les imports des démonstrations et du parseur marchand, importe le noyau et exécute un scénario tiers. [Construction uv](https://docs.astral.sh/uv/concepts/build-backend/)
