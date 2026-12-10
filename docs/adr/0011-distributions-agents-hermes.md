# ADR 0011 — Déployer les agents par distribution de profil Hermes

## Contexte

Le premier agent de sourcing doit disposer d'un profil versionné, activable et évalué séparément du profil personnel. Hermes v0.23.6 fournit un installateur de distributions locales, le chargement de skills par profil et une API native pour exécuter et observer les runs. Le POC de référence a déjà utilisé cette API depuis le dashboard. [ADR 0009](0009-hermes-runtime.md) · [ADR 0010](0010-premier-cas-usage-commercial.md) · [Distributions Hermes](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/profile-distributions.md)

## Décision

Versionner les distributions dans `agents/` et les protocoles, briefs et mesures sous `docs/poc/`. La spécialisation s'installe depuis le répertoire de la distribution au commit choisi. Les profils et leurs sessions restent distincts sur le gateway partagé de Desktop. Pour une évaluation Runs, utiliser l'API partagée avec son préfixe de profil ou un gateway local temporaire si le gateway partagé ne publie pas l'API. Vérifier les résultats dans les sessions et les sources. [Distribution Sales Intelligence](../../agents/sales-intelligence/README.md) · [Protocole](../poc/sales-intelligence/README.md)

Pour une distribution dans un monorepo, le chemin local donne à l'installateur le répertoire qui contient le manifeste. Un export de profil fige une instance installée et exigerait un nouvel export pour chaque évolution du profil. La distribution rend les modifications de configuration et de skill lisibles dans les diffs Git.

## Conséquences

Hermes reste propriétaire des outils, budgets, sessions et états des runs. Le profil local contient le jeton du gateway et les traces brutes. Le dépôt conserve les preuves strictement nécessaires et les mesures après revue. Dashboard, Mission Engine et Task Engine sont des références gelées. Une limite reproductible se traite d'abord par configuration, par les outils natifs ou par le choix du modèle et de ses sources.
