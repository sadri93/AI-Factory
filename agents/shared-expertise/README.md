# Expertise mutualisée

Quatre skills Hermes composables couvrent la recherche autorisée, la supervision et la revue des preuves, le choix de stratégie et la proposition d’amélioration. Les règles propres au sourcing ou au commerce restent dans leurs skills métier. [Audit Hermes](../../docs/research/audit-expertise-hermes.md) · [Décision](../../docs/adr/0012-expertise-mutualisee.md)

## Publication et chargement

Depuis un commit relu, publier le contenu de `skills/` une fois. Les profils consommateurs ajoutent ce répertoire aux chemins natifs. La configuration Sales Intelligence 0.3.0 pointe vers `~/ai-factory-expertise/v1.0.0`. L’exemple Bash prépare une publication neuve via un dossier temporaire dans le même parent.

```bash
set -e
base=~/ai-factory-expertise
release=v1.0.0
revision=$(git rev-parse HEAD)
mkdir -p "$base"
test ! -e "$base/$release"
staging=$(mktemp -d "$base/.publish.XXXXXX")
git archive "$revision:agents/shared-expertise/skills" | tar -xf - -C "$staging"
printf '%s\n' "$revision" > "$staging/REVISION"
mv -T -n "$staging" "$base/$release"
test ! -d "$staging"
```

Publier une nouvelle version dans un nouveau répertoire et modifier le chemin dans la distribution. Garder les anciens répertoires pour les profils restés sur leur version. Vérifier la provenance `external` au chargement, car une copie locale du même nom prend la priorité. [Distributions et versions](../../docs/adr/0011-distributions-agents-hermes.md)

## Contrat et contrôle des preuves

Chaque Worker renvoie un objet `packet` avec un périmètre et ses observations. Le Manager remet un `report` qui conserve chaque observation reçue et la relie à une décision. Le reviewer renvoie un `review` qui associe un verdict à un texte et aux preuves exactes. Les observations pendantes et les exclusions sont conservées dans l’inventaire. Les schémas sont lisibles par `skill_view` dans les références de la skill. [Procédure de supervision](skills/ai-factory-supervision/SKILL.md)

Le contrôle local lit les exports JSON après le run. Il exige les identifiants des périmètres planifiés, réconcilie les observations des paquets fournis avec le rapport, détecte les doublons et vérifie les références des décisions. Avec `--review`, chaque décision vérifiée exige un verdict favorable sur le texte et les preuves dans le même ordre. Avec `--sources`, il cherche chaque extrait observé dans le texte original, dans un objet JSON indexé par URL finale ou identifiant source. Utiliser les paquets et le verdict effectivement retournés par Hermes. La couverture amont et le sens des citations restent des contrôles de sources. Les rapports et traces privées restent dans l’espace de travail autorisé.

```shell
uv run --locked python agents/shared-expertise/evidence.py check report.json \
  --scope A --scope B --packet packet-a.json --packet packet-b.json --review review.json
```

Pour changer le contrat, modifier les modèles Pydantic et rejouer `uv run --locked python agents/shared-expertise/evidence.py export-schemas`. Un test compare les schémas distribués avec le modèle qui les produit. [Validation et cas de régression](../../docs/poc/shared-expertise/README.md)

## Proposition d’amélioration

Demander au bot de rédiger une proposition avec `ai-factory-learning`. Le format fixe le run, l’auteur des corrections, les preuves, le coût et un test reproductible. Retirer les données privées avant de versionner une proposition. Un challenger vérifie le lien entre le défaut et l’amélioration, puis le benchmark et la revue humaine décident de la promotion. Le catalogue des modèles conserve les conditions de mesure, les limites et l’état de déploiement. [Format](skills/ai-factory-learning/references/experience.md) · [Catalogue](../../docs/poc/shared-expertise/modeles.md)

## Version 1.1 et vérification stricte

Publier les fichiers de la bibliothèque avec leur structure de répertoires. La version 1.1 place les skills sous `~/ai-factory-expertise/v1.1.0/skills` et les vérificateurs Python au niveau supérieur. Les profils 1.0 conservent leur chemin. Dans la publication 1.1, archiver l’arbre Git `agents/shared-expertise` plutôt que son sous-arbre `skills`. L’exécution de l’adaptateur utilise les dépendances uv verrouillées du workspace.

Le mode strict reçoit un plan de paquets défini avant le run. Par exemple `{"packets":[{"id":"A","locators":["record:A01"]},{"id":"B"}]}` précise la source attendue là où elle est connue. Le contrôle exige les paquets, les originaux et la revue. Il refuse les ajouts sans paquet, le passage d’un périmètre partiel à complet et toute modification des affirmations ou des références après revue. Un changement de statut vers une réserve conserve la même affirmation et le même verdict.

```shell
uv run --locked python agents/shared-expertise/evidence.py check report.json \
  --scope A --scope B --strict-plan plan.json \
  --packet packet-a.json --packet packet-b.json --sources sources.json --review review.json
```

Pour rendre le même contrôle disponible à un profil Hermes, ajouter le serveur stdio avec une seule opération. Remplacer les chemins par ceux de la publication et du workspace. Le script ne lit aucun fichier métier et n’accède à aucun réseau. Le modèle lui fournit le bundle et conserve les sorties originales pour une vérification indépendante.

```yaml
mcp_servers:
  evidence:
    command: /chemin/vers/uv
    args: [run, --locked, --project, /chemin/vers/AI-FACTORY, python, /chemin/vers/v1.1.0/evidence_mcp.py]
    tools:
      include: [validate_evidence]
```

Le plafond natif du contrat est de 16 observations. Pour un scope plus grand, prévoir des paquets distincts avec des identifiants stables et un point de reprise. Le nombre d’observations par paquet doit tenir dans les sorties des Workers et la fenêtre de synthèse du Manager. Un lot dont le paquet a été tronqué reste partiel. [Comparaison v1.0 et v1.1](../../docs/poc/shared-expertise/execution/README.md)
