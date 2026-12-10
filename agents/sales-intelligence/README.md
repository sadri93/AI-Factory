# Profil Sales Intelligence

La distribution installe le profil `sales-intelligence`, qui définit le modèle local à utiliser, le périmètre d'outils et la skill `tech-mission-sourcing`. Pour les recherches élargies, utiliser le brief avancé et ses règles de qualification. [Brief avancé](../../docs/poc/sales-intelligence/advanced/brief.txt) · [Benchmark](../../docs/poc/sales-intelligence/advanced/README.md) · [POC initial](../../docs/poc/sales-intelligence/README.md)

## Installation locale

Installer [Hermes Agent](https://github.com/NousResearch/hermes-agent) séparément du workspace uv. Cette procédure a été exercée sur v0.23.6 (`a6d60eda2aa6`). Servir Qwen3-4B avec llama.cpp et son modèle GGUF sur `127.0.0.1:18644`, avec l'alias `qwen3-4b` et la prise en charge des appels d'outils. Adapter les paramètres GPU au poste. Vérifier la disponibilité du modèle avant de démarrer le gateway. [llama.cpp](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md) · [Qwen3-4B GGUF](https://huggingface.co/ggml-org/Qwen3-4B-GGUF)

```sh
llama-server -m /chemin/vers/qwen3-4b.gguf --alias qwen3-4b \
  --host 127.0.0.1 --port 18644 -c 65536 --parallel 1 --jinja --reasoning off
```

Depuis la racine d'AI Factory, au commit à déployer, installer le profil. Pour mettre à jour une distribution déjà installée depuis ce chemin local, relancer l'installation avec `--force`, qui préserve les données locales. Arrêter au préalable un éventuel gateway autonome de `sales-intelligence`. `hermes profile update` est prévu pour une distribution installée depuis Git avec un manifeste à sa racine. [Distributions Hermes](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/profile-distributions.md)

```sh
curl -fsS http://127.0.0.1:18644/v1/models | jq -r '.data[].id'
hermes profile install ./agents/sales-intelligence --yes
hermes -p sales-intelligence skills list --source local --enabled-only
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

Le modèle local et Firecrawl anonyme ont des chaînes de repli désactivées. L'API écoute sur `127.0.0.1:18646`, avec un run actif, douze tours et 240 secondes de budget. Le toolset `web` sert à découvrir et lire les annonces. Dans la version testée, `skills.auto_load` exige le toolset `skills`. Il expose aussi `skill_manage`, dont les mutations passent en attente d'approbation avec `skills.write_approval: true`. Le profil POC ne fait appel qu'aux outils web et ne valide aucune écriture de skill. [Chargement des skills](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/agent/system_prompt.py) · [Approbation d'écriture](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/hermes_cli/config_defaults.py)

La [procédure d'évaluation](../../docs/poc/sales-intelligence/README.md) vérifie les outils exposés, soumet le brief, lit les événements et contrôle les preuves, le chargement de la skill et le budget. Les sessions, journaux et sorties brutes restent locaux.
