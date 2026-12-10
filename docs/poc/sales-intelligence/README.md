# POC de découverte de missions freelance

Cette page conserve le premier protocole et ses mesures historiques. Le benchmark avancé élargit la découverte et conserve toute opportunité pertinente, quel que soit son TJM. [Benchmark avancé](advanced/README.md)

L'évaluation soumet un brief à l'API native Runs du profil `sales-intelligence`. Le freelance renseigne ses critères personnels hors dépôt. Pour l'essai daté, le brief fixe le périmètre France et les compétences React, TypeScript et Node.js. Le TJM cible, la préférence de télétravail et la région sont ouverts. [Installation du profil](../../../agents/sales-intelligence/README.md) · [Brief](brief.txt) · [Résultats](resultats.md)

## Capacités natives à utiliser

Vérification du 10 décembre 2026 avec Hermes Agent v0.23.6, révision `a6d60eda2aa6`.

| Capacité | Usage et niveau de vérification |
| --- | --- |
| Profil isolé et toolsets | Utiliser le profil dédié, un modèle gratuit ou local et une seule exécution à la fois. Vérifier les outils réellement exposés par `platform_toolsets.api_server`, en particulier l'absence de délégation, de terminal, d'écriture de fichiers et de messagerie. Avec `skills.write_approval`, les mutations de skill nécessitent une approbation. [Profils](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/profiles.md) · [Configuration](../../../agents/sales-intelligence/config.yaml) |
| Runs et sessions | Réutiliser l'admission idempotente, le suivi par SSE, la lecture de l'état, l'arrêt et l'usage de tokens disponible. Référencer le run et examiner les sorties d'outils de sa session. Le code du gateway expose ces interfaces et le parcours historique a exercé suivi et arrêt. [API Runs](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/features/api-server.md#runs-api-streaming-friendly-alternative) · [Comparaison historique](../../legacy/ecommerce/chaussures-tunisie.md) |
| Recherche et extraction | Utiliser `web_search` pour découvrir les candidats et `web_extract` pour lire les pages autorisées. Les deux outils sont implémentés dans la version installée et ont été exercés lors des essais historiques. Vérifier le backend effectif, ses conditions, ses quotas et l'accès aux sources du POC avant le run. Un extrait tronqué, un refus ou un HTTP 429 doit être visible dans le bilan. [Outils web](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/features/web-search.md) · [Implémentation](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/tools/web_tools.py) |
| Skill métier | Les règles de sourcing sont dans `tech-mission-sourcing`. La découverte CLI, le compteur natif de chargement et l'application des règles dans le rapport donnent des preuves complémentaires. La skill native `grounded-citations` couvre la tenue d'un registre de citations via le terminal, tandis que le POC exige des règles de qualification métier et des preuves dans un rapport sans terminal. [Skills Hermes](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/features/skills.md) · [Skill métier](../../../agents/sales-intelligence/skills/tech-mission-sourcing/SKILL.md) |

La planification se testera ensuite avec `hermes cron` et une sortie locale. La CLI installée liste les tâches et propose `--deliver local` et `--skill`. Aucun job n'a été planifié pour ce cadrage. La délégation native sera évaluée après la mesure mono-agent. MCP reste une option pour une source autorisée dont le besoin est démontré. [Cron](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/features/cron.md) · [Délégation](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/features/delegation.md) · [MCP](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/features/mcp.md)

## Protocole d'essai

1. Choisir deux sources publiques après vérification de leurs conditions et du backend. Documenter les sources autorisées et exclues. Constituer un petit lot daté et annoté avec une mission explicite, un signal sans offre, une republication, une annonce obsolète ou hors profil et un cas sans TJM. [Lot](lot-reference.txt) · [Grille de revue](grille.md)
2. Versionner le brief et une grille de revue. Soumettre le brief via Runs avec le profil local. Fixer douze tours, 240 secondes, un run actif et cinq opportunités au maximum dans le rapport. Consigner le modèle réellement utilisé et distinguer un dépassement de budget d'une absence de résultat.
3. Vérifier un passage sur le lot annoté et un passage manuel sur les sources autorisées. Tester l'arrêt sur un run séparé. Évaluer les résultats en rapprochant les affirmations des sorties d'outils et des sources. Conserver les échecs et les limites dans le relevé.

Le rapport présente pour chaque opportunité son intitulé, le type (mission explicite ou signal), l'état observé, les entreprises et leur rôle quand celui-ci est établi, les éléments d'adéquation au profil et le TJM s'il est publié. Il indique l'URL source, la date d'observation et l'extrait probant pour chaque fait décisif. Une republication garde ses liens de preuve. Un rapprochement incertain est signalé à la revue. Un accès refusé ou un fait invérifiable reste dans les limites du rapport et ne devient pas une opportunité confirmée.

## Exécuter depuis le profil Hermes

Après [installation et préparation de l'API Runs](../../../agents/sales-intelligence/README.md#accès-à-lapi-runs-pour-lévaluation), ouvrir un shell à la racine du dépôt. L'exemple utilise le port du gateway d'évaluation autonome. Avec une API partagée, adapter `api` au port du gateway et au préfixe `/p/sales-intelligence/v1`. Les commandes Bash requièrent `curl` et `jq`. Le jeton est lu depuis le profil dédié et les fichiers du run sont privés, hors dépôt.

```bash
umask 077
profile_dir="$HOME/.hermes/profiles/sales-intelligence"
source "$profile_dir/.env"
api=http://127.0.0.1:18646/v1
out=$(mktemp -d)
hermes_get() { curl -fsS -H "Authorization: Bearer $API_SERVER_KEY" "$@"; }
hermes_get "$api/toolsets" | jq '.data[] | select(.enabled) | {name, tools}'
hermes_get "$api/skills" | jq '.data[] | select(.name == "tech-mission-sourcing")'

brief=docs/poc/sales-intelligence/brief.txt
{
  cat "$brief"
  printf '\nObservation date: %s Europe/Paris.\n' "$(TZ=Europe/Paris date +%F)"
} > "$out/input.txt"
# Pour le contrôle guidé daté, utiliser le brief suivi de controle-web.txt.

start=$(date +%s)
request_key="sales-$(openssl rand -hex 16)"
jq -Rs '{input: .}' "$out/input.txt" |
  curl -fsS -H "Authorization: Bearer $API_SERVER_KEY" \
    -H 'Content-Type: application/json' -H "Idempotency-Key: $request_key" \
    --data-binary @- "$api/runs" > "$out/admission.json"
run_id=$(jq -er .run_id "$out/admission.json")
printf 'Run %s, fichiers %s\n' "$run_id" "$out"
hermes_get --max-time 260 -N "$api/runs/$run_id/events" > "$out/events.sse"
hermes_get "$api/runs/$run_id" > "$out/resultat.json"
printf '%s secondes\n' "$(($(date +%s) - start))"
jq '{status, usage, output, error}' "$out/resultat.json"
```

Pour tester l'arrêt, lancer un run indépendant avec une demande sans recherche web et appeler `POST /v1/runs/$run_id/stop` depuis un second terminal pendant l'exécution. Lire l'état terminal par `GET /v1/runs/$run_id`. En cas de coupure SSE, le même `GET` permet de reprendre le diagnostic. Si le budget est dépassé et que le run est encore actif, appeler l'arrêt. En cas de nouvelle soumission à la suite d'une réponse d'admission perdue, réutiliser la même clé et le même contenu. [API Runs](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/features/api-server.md)

### Lot fermé

Lorsque le gateway dédié est libre, réduire temporairement `platform_toolsets.api_server` à `[skills]` et contrôler le résultat avec `GET /v1/toolsets`. La version testée charge ce réglage à la création du run. Préparer le JSON ci-dessous et l'envoyer sur `POST /v1/runs` avec `--data-binary @"$out/lot.json"`, puis suivre le run comme ci-dessus. Restaurer `[web, skills]` à la fin de l'essai. Le texte de la grille reste réservé à la revue.

```bash
hermes -p sales-intelligence config set platform_toolsets.api_server '[skills]'
hermes_get "$api/toolsets" | jq -e '[.data[] | select(.enabled) | .name] == ["skills"]'
jq -Rs --arg instructions 'Évalue ce lot fermé. Fais le travail de qualification en français et sans outils. Rends une ligne par opportunité distincte, signal ou exclusion, avec les identifiants de preuve, le statut, le motif, les rôles et le TJM si connu. Donne un bref extrait probant pour chaque verdict. Ne recopie pas les fiches. Applique la skill chargée et arrête-toi après le pied de page.' \
  '{instructions: $instructions, input: .}' docs/poc/sales-intelligence/lot-reference.txt > "$out/lot.json"
# Soumettre lot.json, attendre l'état terminal, puis restaurer le périmètre web.
hermes -p sales-intelligence config set platform_toolsets.api_server '[web, skills]'
```

### Preuves de session

Dans la session du `run_id`, rapprocher chaque `tool.started` et `tool.completed` des contenus d'outil. Les événements signalent l'activité. Le détail d'une erreur ou d'une troncature peut être dans le résultat de l'outil. Le SQLite local `state.db` du profil contient les compteurs d'appels LLM, de tokens et de facturation dans `sessions` et les sorties d'outil dans `messages`. Lire la base en mode lecture seule. Comparer le `use_count` de `tech-mission-sourcing` dans `skills/.usage.json` avant et après le run, puis vérifier les comportements attendus dans le rapport. La version testée peut persister seulement l'empreinte du prompt système. Le compteur, l'horodatage et le pied de page demandé par la skill établissent le chargement et son application sans exporter les prompts et traces complets.

## Critères d'évaluation

- Au moins une mission pertinente vérifiée sur le passage réel pour conclure à la faisabilité. Si le fournisseur ou les sources empêchent ce résultat, documenter le blocage et conserver le verdict ouvert.
- Sur le lot annoté, vérifier le regroupement du doublon connu, le classement séparé du signal et la restitution des champs manquants sans invention. Chaque opportunité confirmée doit avoir une preuve consultable.
- Relever les opportunités pertinentes parmi les résultats revus, la part des missions pertinentes du lot annoté retrouvées, les doublons résiduels et les faits vérifiés parmi les faits audités. Donner les dénominateurs. La couverture du lot ne représente pas celle du marché.
- Relever par run la durée, le statut, le nombre d'appels et d'erreurs par source, les tokens disponibles et les coûts observés par fournisseur. Distinguer coût nul attesté, coût estimé et coût inconnu. Noter le temps de revue humaine.
- Contrôler le périmètre des outils du profil et l'absence d'envoi externe. L'historique métier, les contacts, les brouillons, la planification et les essais multi-agents sont des incréments ultérieurs. [Feuille de route](../../ROADMAP.md)
