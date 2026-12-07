# Mission Engine

Le moteur exécute une mission de recherche locale, rattache les preuves et les erreurs au rapport, puis persiste le résultat en JSON. Le runner accepte tout runtime qui implémente le protocole asynchrone `Agent`. L’adaptateur fourni utilise les outils web natifs de Hermes pour découvrir les URL et extraire leur contenu. [ADR 0003](../../docs/adr/0003-mission-engine-core.md)

## Exécution

Depuis la racine du dépôt, synchroniser le workspace sous Python 3.12 avec `uv sync --locked`. Puis installer Hermes selon sa procédure officielle. L’adaptateur a été vérifié sous Linux avec Hermes Agent v0.23.6, révision `a6d60eda2aa6`, et le Python 3.14.9 géré par Hermes. Il utilise le lanceur d’environnement de la copie source située par défaut dans `~/.hermes/hermes-agent`. Utiliser `--hermes-checkout` si la copie est ailleurs. [Installation de Hermes Agent](https://github.com/NousResearch/hermes-agent) · [Interface Python](https://hermes-agent.nousresearch.com/docs/guides/python-library)

Fournir `OPENROUTER_API_KEY` dans l’environnement de la commande via le gestionnaire de secrets local. Le profil temporaire sélectionne Firecrawl et accepte une clé `FIRECRAWL_API_KEY` si elle est provisionnée. Le modèle OpenRouter par défaut est celui du POC, `nvidia/nemotron-3-ultra-550b-a55b:free`, servi par Nvidia. Les options `--model` et `--route` permettent de changer le couple modèle et fournisseur. Vérifier la disponibilité et les tarifs du modèle choisi auprès d’OpenRouter. [POC Hermes](../../docs/poc/hermes/resultats.md) · [Catalogue OpenRouter](https://openrouter.ai/nvidia/nemotron-3-ultra-550b-a55b:free)

```sh
uv run --locked mission-engine services/mission-engine/examples/concurrents-tunisie.json
uv run --locked mission-engine services/mission-engine/examples/concurrents-tunisie-echec-partiel.json
```

Le premier scénario demande une comparaison d’intégrateurs ERP en Tunisie et laisse Hermes sélectionner les URL issues de sa recherche. Le second ajoute une référence indisponible sur le domaine réservé `.invalid` pour vérifier que les extractions réussies restent consultables après un échec.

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

## Vérification

`uv run --locked pytest services/mission-engine` couvre les contrats et la CLI avec un double de l’interface Python de Hermes. Il vérifie la découverte suivie d’une extraction, la conservation des résultats partiels, la limite murale, le masquage des secrets et le format du fichier persistant. Les deux exemples permettent de vérifier séparément l’intégration réseau réelle. [Relevé de validation](../../docs/poc/hermes/mission-engine.md)
