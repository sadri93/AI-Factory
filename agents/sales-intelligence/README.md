# Profil Sales Intelligence

La distribution installe le profil `sales-intelligence` avec la skill métier `tech-mission-sourcing` et le socle de recherche, supervision et routage partagé. La route locale Qwen3-4B sert aux essais. Les variantes candidates pour un usage commercial et leurs conditions sont décrites dans le catalogue. [Expertise mutualisée](../shared-expertise/README.md) · [Catalogue](../../docs/poc/shared-expertise/modeles.md) · [Benchmark](../../docs/poc/sales-intelligence/advanced/README.md)

## Installation locale

Installer [Hermes Agent](https://github.com/NousResearch/hermes-agent) séparément du workspace uv. Cette procédure a été exercée sur v0.23.6 (`a6d60eda2aa6`). Servir Qwen3-4B avec llama.cpp et son modèle GGUF sur `127.0.0.1:18644`, avec l'alias `qwen3-4b` et la prise en charge des appels d'outils. Adapter les paramètres GPU au poste. Vérifier la disponibilité du modèle avant de démarrer le gateway. [llama.cpp](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md) · [Qwen3-4B GGUF](https://huggingface.co/ggml-org/Qwen3-4B-GGUF)

```sh
llama-server -m /chemin/vers/qwen3-4b.gguf --alias qwen3-4b \
  --host 127.0.0.1 --port 18644 -c 65536 --parallel 1 --jinja --reasoning off
```

Publier d’abord le socle dans `~/ai-factory-expertise/v1.0.0` selon sa procédure. Depuis la racine d’AI Factory, au commit à déployer, installer le profil. Pour mettre à jour une distribution déjà installée depuis ce chemin local, relancer l’installation avec `--force` après revue de la configuration locale. Cette option remplace les fichiers gérés par la distribution et conserve les données locales. `hermes profile update` est prévu pour une distribution Git dont le manifeste se trouve à la racine. [Publication du socle](../shared-expertise/README.md#publication-et-chargement) · [Distributions Hermes](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/profile-distributions.md)

```sh
curl -fsS http://127.0.0.1:18644/v1/models | jq -r '.data[].id'
hermes profile install ./agents/sales-intelligence --yes
hermes -p sales-intelligence skills list --enabled-only
```

Pour mettre à jour uniquement la skill d’un profil existant, recopier son fichier dans le répertoire natif de ce profil puis ouvrir une nouvelle conversation pour charger le nouveau brief. Vérifier la copie locale avant de la remplacer si elle a été personnalisée.

```sh
skill=skills/tech-mission-sourcing/SKILL.md
cp "agents/sales-intelligence/$skill" "$HOME/.hermes/profiles/sales-intelligence/$skill"
hermes -p sales-intelligence skills list --source local --enabled-only
```

## Ouvrir le bot dans Hermes Desktop

Le profil rejoint le gateway partagé par Hermes Desktop. Il conserve son répertoire, sa configuration et ses sessions. Vérifier que le modèle local répond, puis sélectionner **Bots → sales-intelligence**. Sur un gateway déjà actif, le profil est pris en compte lors du prochain rescan, normalement sous 30 secondes. Le statut doit indiquer que le profil est servi par le multiplexer.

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

Le modèle local et Firecrawl anonyme ont des chaînes de repli désactivées. L’API écoute sur `127.0.0.1:18646`, avec un run actif, douze tours et 240 secondes de budget par exécution. Le profil distribué expose `web`, `skills` et `delegation`. La limite native est de deux enfants simultanés, profondeur un, cinq itérations et 45 secondes par enfant. Le plafond de quatre enfants au total couvre les sessions CLI `oneshot`. Dans le chat interactif, le nombre total de délégations et la réparation unique sont des consignes de la skill. Les écritures `skill_manage` demandent une approbation, et la boucle d’amélioration propose des changements en chat. Les contrôles d’accès aux sites dépendent aussi du comportement du fournisseur web et de ses redirections. Réduire le périmètre si ce comportement ne respecte pas les autorisations de la source. [Chargement des skills](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/agent/system_prompt.py) · [Limites Hermes](https://hermesagent.com/docs/user-guide/features/delegation)

La [procédure d'évaluation](../../docs/poc/sales-intelligence/README.md) vérifie les outils exposés, soumet le brief, lit les événements et contrôle les preuves, le chargement de la skill et le budget. Les sessions, journaux et sorties brutes restent locaux.
