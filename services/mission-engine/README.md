# Mission Engine

Ce composant est gelé comme CLI de référence pour la collecte et la relecture des preuves. Le POC commercial passe par le mode interactif du dashboard et l'API Hermes. [ADR 0010](../../docs/adr/0010-premier-cas-usage-commercial.md)

Le runner chronomètre une exécution asynchrone et reçoit son résultat typé. Le noyau `mission_engine` expose les capacités réutilisables et le registre de scénarios. La CLI de `mission_engine_demos` compose les démonstrations de recherche et d’e-commerce, qualifie leurs résultats et publie leurs rapports. [ADR 0003](../../docs/adr/0003-mission-engine-core.md) · [ADR 0007](../../docs/adr/0007-registre-scenarios.md)

## Exécution

Depuis la racine du dépôt, synchroniser le workspace sous Python 3.12 avec `uv sync --locked`. Puis installer Hermes selon sa procédure officielle. L’adaptateur a été vérifié sous Linux avec Hermes Agent v0.23.6, révision `a6d60eda2aa6`, et le Python 3.14.9 géré par Hermes. Il utilise le lanceur d’environnement de la copie source située par défaut dans `~/.hermes/hermes-agent`. Utiliser `--hermes-checkout` si la copie est ailleurs. [Installation de Hermes Agent](https://github.com/NousResearch/hermes-agent) · [Interface Python](https://hermes-agent.nousresearch.com/docs/guides/python-library)

Pour une mission pilotée par un modèle, fournir `OPENROUTER_API_KEY` dans l’environnement de la commande via le gestionnaire de secrets local. Le profil temporaire sélectionne Firecrawl et accepte une clé `FIRECRAWL_API_KEY` si elle est provisionnée. Le modèle OpenRouter par défaut est celui du POC, `nvidia/nemotron-3-ultra-550b-a55b:free`, servi par Nvidia. Les options `--model` et `--route` permettent de changer le couple modèle et fournisseur. Vérifier la disponibilité et les tarifs du modèle choisi auprès d’OpenRouter. [POC Hermes](../../docs/poc/hermes/resultats.md) · [Catalogue OpenRouter](https://openrouter.ai/nvidia/nemotron-3-ultra-550b-a55b:free)

```sh
uv run --locked mission-engine services/mission-engine/examples/concurrents-tunisie.json
uv run --locked mission-engine services/mission-engine/examples/concurrents-tunisie-echec-partiel.json
```

Le premier scénario demande une comparaison d’intégrateurs ERP en Tunisie et laisse Hermes sélectionner les URL issues de sa recherche. Le second ajoute une référence indisponible sur le domaine réservé `.invalid` pour vérifier que les extractions réussies restent consultables après un échec.

## Composition et capacités réutilisables

Une intégration enregistre dans `ScenarioRegistry` un nom, un modèle Pydantic et une fonction asynchrone qui reçoit le modèle validé et son contexte. Le champ JSON `scenario` sélectionne l’entrée. La CLI de démonstration utilise `research` par défaut et conserve la sélection des anciens fichiers par leur bloc `ecommerce`. Le sélecteur explicite est séparé des paramètres métier avant validation. Ajouter un scénario consiste à l’enregistrer au point de composition de l’application.

| Capacité | Interface et responsabilité |
| --- | --- |
| Recherche web | `HermesAgent.discover()` accepte des requêtes ou une consigne fournies par le scénario. `execute()` reçoit une consigne et restitue le rapport, les sources et les métriques Hermes. |
| Collecte HTTP | `PublicWeb` applique les contrôles d’accès et la politique d’URL injectée. `acquire_page()` transforme le résultat d’un `PageFetcher` en artefact persistant. |
| Artefacts | `ArtifactStore` enregistre et relit les captures. Les consommateurs utilisent les références et contenus vérifiés sans dépendre du site ni de la politique de collecte. |

## Contrats et résultat

La mission JSON contient `name`, `objective` et éventuellement `language` (`fr` par défaut), `reference_urls` (deux URL HTTP ou HTTPS au plus), `timeout_seconds`, `max_turns` et `max_output_tokens`. La limite murale est de 120 s par défaut et peut atteindre 600 s. Les limites Hermes sont de six tours et 2 048 tokens générés par réponse du modèle par défaut, configurables jusqu’à 12 et 4 096. Hermes peut demander une synthèse finale sans outil au plafond de tours. La limite murale couvre aussi ce cas et la préparation du runtime.

La CLI affiche le statut et le chemin vers un fichier `mission-results/<run_id>.json`. Utiliser `--output-dir` pour changer la destination. Le fichier est publié par remplacement atomique et contient la mission, les dates UTC, le rapport Markdown, les candidats issus de la recherche et les extraits dans leur langue d’origine. Chaque tentative conserve l’URL demandée, l’URL renvoyée si disponible, le texte collecté, l’indication de troncature et l’erreur éventuelle.

| Statut | Code de sortie | Interprétation |
| --- | ---: | --- |
| `succeeded` | 0 | Rapport disponible, au moins une extraction exploitable et aucune erreur de collecte relevée. |
| `partial` | 3 | Au moins une extraction exploitable malgré un échec d’étape, une erreur du runtime ou l’absence de rapport final. |
| `failed` | 1 | La mission n’a livré aucune extraction exploitable. |
| `timed_out` | 124 | Le processus a dépassé la limite murale. Les résultats d’outils enregistrés jusque-là restent dans le fichier. |

Une entrée CLI invalide retourne le code 2. Une erreur d’écriture retourne le code 1 et s’affiche sur la sortie d’erreur. Le résultat agrège la durée, les appels d’outils terminés, les candidats distincts et les tentatives d’extraction, y compris les échecs et les troncatures. Les métriques LLM de Hermes sont renseignées lorsqu’elles sont disponibles dans son retour final. Une valeur de coût correspond à une estimation Hermes.

Les traces d’outils vérifient que chaque URL exploitée est issue des candidats ou des références fournies. Le statut reflète l’exécution et la disponibilité des preuves. La vérification éditoriale compare les affirmations du rapport aux extraits collectés, notamment lorsque Hermes tronque une page.

## Mission e-commerce tunisienne

Ce scénario sert de référence historique. [Benchmarks e-commerce](../../docs/legacy/ecommerce/README.md)

```sh
uv sync --locked
uv run --locked mission-engine services/mission-engine/examples/legacy/ecommerce-tunisie.json
```

Le bloc `ecommerce` active la collecte de fiches ou catalogues publics. La mission fournie cible les smartphones et accessoires. Elle transmet quatre requêtes de recherche à l’outil natif de Hermes, qui découvre les URL. Ce mode utilise Firecrawl et consomme zéro token LLM. Sans `search_queries`, Hermes formule les requêtes à partir de l’objectif avec le modèle configuré. Le rapport comptabilise alors les métriques LLM retournées par Hermes. [Relevé de validation](../../docs/legacy/ecommerce/ecommerce-tunisie.md)

Le moteur retient une URL découverte par domaine marchand en `.tn`, dans l’ordre des résultats, avec un objectif de cinq domaines ayant fourni des produits. `site_limit` règle la taille de l’échantillon entre 5 et 15 (12 par défaut). `concurrency` borne les sites simultanés entre 1 et 8 (5 par défaut). La découverte dispose des deux tiers du délai global et chaque site a jusqu’à 20 secondes pour la collecte HTTP. Les requêtes directes portent l’identifiant `AIFactory`. Le moteur vérifie `robots.txt` avant la page et après un changement d’origine lors d’une redirection. Il conserve l’URL complète, y compris ses paramètres. Un refus, une politique impossible à vérifier ou une redirection hors du site est enregistré sans relance sur une autre URL.

Les preuves proviennent de fiches JSON-LD ou d’éléments HTML de catalogue pris en charge. La collecte échantillonne jusqu’à 12 produits uniques par page. Chaque produit conserve la valeur observée, son emplacement dans la page et le lien de la fiche s’il est disponible. Un prix barré explicite et supérieur au prix actuel dans la même devise donne une promotion. Les champs absents ou ambigus restent à `null`. Au-delà de 2 Mio, la page est signalée comme tronquée. Seuls ses blocs JSON-LD fermés et valides sont alors exploités.

Le terminal présente les mesures, l’état de chaque site et jusqu’à trois produits par site. Les fichiers JSON et HTML portant le même identifiant contiennent tous les produits et les preuves retenues. Le HTML est autonome et s’ouvre localement. Les mesures de la mission regroupent la durée totale, les latences par site, le pic de concurrence, les résultats de collecte et la consommation LLM. Le coût de la recherche web reste à `null` quand le backend ne le communique pas.

Le code 3 signale une collecte partielle, par exemple lorsqu’un site refuse l’accès, lorsqu’il manque des données structurées ou lorsque cinq sites exploitables n’ont pas pu être atteints malgré des résultats disponibles. Le code 1 signale l’absence de produits exploitables. Le code 124 signale le dépassement du délai global et conserve les sites qui ont déjà répondu.

## Graphe de tâches de démonstration

```sh
uv run --locked mission-engine services/mission-engine/examples/task-graph-demo.json
```

Le scénario `task-graph-demo` appelle Hermes, puis ouvre deux branches indépendantes qui listent les références exploitables et recensent les sources inexploitables ou tronquées. Une tâche finale en fait un rapport Markdown. Les branches reçoivent les métadonnées des captures, avec les identifiants disponibles, et les extraits restent consultables via le JSON de mission et les artefacts existants. Le bilan conserve les sources utilisables lors d’un échec et le code 124 lorsque le délai Hermes est dépassé. La trace d’une mission ayant réussi à collecter des preuves peut être consultée même si l’agrégation est bloquée. [Task Engine](../task-engine/README.md) · [ADR 0008](../../docs/adr/0008-task-engine-local.md)

## Artefacts et retraitement

Les artefacts sont stockés à côté du rapport, sous `<run_id>.artifacts/<artifact_id>/`. Chaque capture possède un `artifact.json` et, si elle contient des octets, un `content.bin`. La CLI conserve ses commandes, ses formats de rapport et ses codes de retour. Le fichier `bindings.json` associe des chemins dans le rapport, comme `/ecommerce/sites/0` ou `/sources/0`, aux identifiants d’artefact. La clé `journal` identifie la trace Hermes lorsqu’elle existe.

| Champs du contrat v1 | Rôle |
| --- | --- |
| `schema_version`, `id`, `parent_id` | Version du contrat, identifiant propre à la capture et lien éventuel vers sa trace source. |
| `producer`, `requested_ref`, `resolved_ref`, `captured_at` | Origine de la donnée, références demandée et reçue et date UTC de l’observation. |
| `status`, `error`, `http_status`, `latency_seconds`, `truncated` | État technique et limites de l’acquisition. Le statut HTTP et la latence dépendent de la source. |
| `media_type`, `encoding`, `normalized_text` | Format et encodage observés et texte normalisé facultatif. Pour Hermes, le texte Markdown restitué est le contenu capturé. |
| `content_ref`, `content_size`, `content_sha256`, `redacted` | Référence relative, taille et empreinte des octets stockés après masquage, avec indication d’un masquage à l’écriture. Les trois premiers champs sont nuls pour une capture sans contenu. |

`LocalArtifactStore.get()` relit un manifeste par identifiant et `read()` vérifie la taille et le SHA-256 avant de livrer les octets. Un consommateur qui appelle `extract_products(artifact, store)` peut retraiter la page sans contacter son site. Le contenu est immuable via cette interface. Les preuves dérivées conservent l’identifiant et le localisateur dans cette capture. Le client HTTP n’utilise aucun compte et les captures écartent les en-têtes et l’environnement d’authentification. Les valeurs d’authentification reconnues sont masquées. Le HTML est traité comme donnée et reste dans le fichier de contenu, à part du rapport HTML.

## Vérification

`uv run --locked pytest services/mission-engine` couvre les contrats, la CLI, la collecte parallèle, les refus d’accès, les réponses tronquées et la concordance des rapports, avec des doubles de Hermes et des sites. Les exemples permettent de vérifier séparément l’intégration réseau réelle. [Recherche de concurrents](../../docs/poc/hermes/mission-engine.md) · [Collecte e-commerce](../../docs/legacy/ecommerce/ecommerce-tunisie.md)
