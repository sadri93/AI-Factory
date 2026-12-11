# Profil Sales Intelligence

Sales Intelligence 0.4.0 utilise Gemini 3.8 Flash comme Manager de recherche, DeepSeek V4.1 Flash pour les Workers et Gemini pour la commande de revue. Les deux routes ont été vérifiées sur des lots contrôlés via OpenRouter. Le choix reste ajustable depuis Desktop. Les contenus envoyés aux modèles doivent rester dans le périmètre autorisé. [Résultats et tarifs](../../docs/poc/shared-expertise/execution/README.md)

## Installation et mise à jour

Installer Hermes séparément du workspace uv. Publier le socle 1.1.0 dans `~/ai-factory-expertise/v1.1.0`. La distribution utilise le sous-répertoire `skills`. Un profil neuf peut être installé avec la CLI native.

```shell
hermes profile install ./agents/sales-intelligence --yes
hermes -p sales-intelligence skills list --enabled-only
hermes -p sales-intelligence auth list openrouter
```

Pour un profil existant, préserver les canaux, secrets, routines et sessions. Appliquer les changements de modèle, d’outils et de skills au profil dédié. Le statut du profil et les outils du chat sont à confirmer sur une nouvelle session. Le profil doit pouvoir résoudre son identifiant OpenRouter. Une clé issue du fichier `.env` du profil personnel n’est pas héritée par le gateway dans le contexte du profil dédié. Configurer l’identifiant du profil dédié avec l’accord de son propriétaire. Hermes peut le mettre en temporisation à la suite d’un refus. [Bibliothèque](../shared-expertise/README.md) · [Distributions Hermes](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/profile-distributions.md)

Le contrôle strict dans le chat s’expose via le seul outil MCP `validate_evidence`, lancé par stdio avec le script publié et les dépendances uv verrouillées du dépôt. Sa fonction accepte les preuves et les paquets en entrée et renvoie un verdict. L’outil peut également servir dans un profil de vérification isolé. [Configuration du vérificateur](../shared-expertise/README.md)

## Ouvrir le bot dans Hermes Desktop

Le profil rejoint le gateway partagé par Hermes Desktop. Il conserve son répertoire, sa configuration et ses sessions. Sélectionner **Bots → Sales Intelligence**. Sur un gateway déjà actif, le profil est pris en compte lors du prochain rescan, normalement sous 30 secondes. Le statut doit indiquer que le profil est servi par le multiplexer.

```sh
hermes -p sales-intelligence gateway status
```

Si `Bot Chat` renvoie `profile_mismatch` après une ancienne installation autonome, vérifier que le gateway autonome de ce profil est arrêté et réactiver son rattachement. Réouvrir ensuite le bot après le rescan. [Gateways multi-profils](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/multi-profile-gateways.md)

```sh
hermes -p sales-intelligence config set --force gateway.standalone false
```

### Produire et retrouver un rapport

Dans **Bots → sales-intelligence → Bot Chat**, envoyer un lot fermé fictif pour vérifier le parcours ou établir le périmètre exact des sources d’un run autorisé. Par exemple :

> Rapport Sales Intelligence sur le lot fermé suivant, au 10 décembre 2026. A1. Mission React freelance. Le client final est confidentiel et le TJM absent. B1. L’annonce React a été retirée. Utilise seulement ces deux records. Vérifie indépendamment le contrat, le rôle et la disponibilité. Garde les exclusions, la couverture et les preuves dans le JSON du rapport. Si un contrôle échoue, indique ce qui reste en attente.

Pour un essai web, indiquer les hôtes et chemins autorisés, les règles d’accès, la date d’observation et les limites de requêtes et de pages. Un brief complexe peut répartir des périmètres indépendants entre deux Workers. Attendre la livraison native des résultats au chat avant d’évaluer la synthèse. Le modèle sélectionné doit réussir le lot fermé et la validation web avant un usage commercial de production.

Pour un lot fermé simple, choisir **DeepSeek V4.1 Flash 1017** dans le sélecteur de modèle. Pour une recherche ou une synthèse de sources, choisir **Gemini 3.8 Flash**. La configuration `provider_routing.models` épingle la route par modèle à chaque requête. Pour contester un rapport important, lancer `/review` avec les preuves originales et la portée du contrôle. La revue utilise le modèle de `auxiliary.review`. Une revue stricte applique aussi le contrat de transmission et l’outil de preuve quand il est disponible. La recherche d’un profil existant obéit au modèle affiché dans son composeur.

Les rapports générés restent dans le fil `Bot Chat`. Pour retrouver un résultat, rouvrir le bot et rechercher la date, le titre `Rapport Sales Intelligence` ou la référence de commande. Pour une observation nouvelle, citer le rapport daté et vérifier à nouveau la source. Pour garder une leçon, demander une proposition via `ai-factory-learning` dans le même chat. Les exports historiques sur disque suivent le parcours indiqué dans la capitalisation de la PR 18. [Validation Desktop et limites](../../docs/poc/shared-expertise/README.md) · [Exports historiques](../../docs/research/capitalisation-sales-intelligence.md#profil-desktop-et-accès-aux-rapports)

## Accès à l'API Runs pour l'évaluation

Créer le jeton une fois dans le répertoire `sales-intelligence` affiché par l'installateur. Cet exemple utilise l'emplacement par défaut et conserve un éventuel fichier `.env` existant. Le profil utilise Firecrawl anonyme. Garder les identifiants de fournisseurs payants hors de son environnement.

```sh
profile_dir="$HOME/.hermes/profiles/sales-intelligence"
(
  umask 077
  set -C
  printf 'API_SERVER_KEY=%s\n' "$(openssl rand -hex 32)" > "$profile_dir/.env"
)
```

Si le gateway partagé expose déjà Runs, utiliser son port et le préfixe `/p/sales-intelligence/v1`, avec le jeton de `sales-intelligence`. Le benchmark a utilisé un gateway autonome temporaire sur `127.0.0.1:18646`. Pour le rejouer sur ce port, à un moment où le bot est libre, appliquer `gateway.standalone: true` à ce profil et attendre que le gateway partagé le retire de ses profils servis. Démarrer ensuite le gateway d'évaluation. [Gateways multi-profils](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/multi-profile-gateways.md)

```sh
hermes -p sales-intelligence config set --force gateway.standalone true
# Après le rescan du gateway partagé.
hermes -p sales-intelligence gateway run --force
```

Après l'évaluation, arrêter le processus au premier plan avec `Ctrl+C`, puis remettre `gateway.standalone` à `false` pour retrouver le bot dans Desktop.

## Périmètre du profil

Les routes OpenRouter et Firecrawl anonyme sont épinglées au profil. La chaîne de repli de modèles Hermes est vide. L’API écoute sur `127.0.0.1:18646`, avec un run actif, douze tours et 240 secondes de budget par exécution. Le profil distribué expose `web`, `skills` et `delegation`. La limite native est de deux enfants simultanés, profondeur un, cinq itérations et 45 secondes d’inactivité par enfant. Le plafond de quatre enfants au total couvre les sessions CLI `oneshot`. Dans le chat interactif, le nombre total de délégations et la réparation unique sont des consignes de la skill. Les écritures `skill_manage` demandent une approbation, et la boucle d’amélioration propose des changements en chat. Les contrôles d’accès aux sites dépendent aussi du comportement du fournisseur web et de ses redirections. Réduire le périmètre si ce comportement ne respecte pas les autorisations de la source. [Chargement des skills](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/agent/system_prompt.py) · [Limites Hermes](https://hermesagent.com/docs/user-guide/features/delegation)

La [procédure d'évaluation](../../docs/poc/sales-intelligence/README.md) vérifie les outils exposés, soumet le brief, lit les événements et contrôle les preuves, le chargement de la skill et le budget. Les sessions, journaux et sorties brutes restent locaux.
