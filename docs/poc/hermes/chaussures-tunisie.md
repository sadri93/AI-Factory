# Comparaison sur les chaussures de sport en Tunisie

Essais du 7 décembre 2026 avec Hermes Agent v0.23.6 (`a6d60eda2aa6`). Le [brief](chaussures-tunisie.txt) demande un rapport sourcé à partir de pages marchandes publiques, avec prix courant, promotion si attestée, date et extrait. La collecte de référence et le parcours natif utilisent des profils séparés. Les essais privilégient les petits échantillons et le repli sur les données accessibles. Le statut technique de Hermes et la validation du contenu du rapport sont évalués séparément.

## Mesures

| Variante | Sources et qualité | Durée, tokens et coûts | Conservation |
| --- | --- | --- | --- |
| API Runs, modèle Nvidia gratuit sur OpenRouter | HTTP 429 dès l'inférence, quota journalier gratuit atteint. Aucun vendeur ni résultat web vérifié. | 1,43 s jusqu'au statut d'échec. API Runs retourne 0 token. Aucun coût d'inférence observé. | État, événement d'échec et diagnostic disponibles dans Hermes. |
| Dashboard, Hermes natif, Qwen3-4B sur CPU | Trois appels de recherche web observés. Du matériel candidat, sans rapport vérifié à l'arrêt demandé pour passer au test accéléré. | 596,6 s jusqu'à la confirmation de l'arrêt, 16 473 tokens, dont 105 générés. Aucun coût d'inférence fournisseur. | Activité visible par SSE. |
| Dashboard, Hermes natif, Qwen3-4B avec accélération CUDA | Une recherche et trois lots d'extraction. Dix lectures demandées, six succès dont deux lectures en cache, quatre erreurs HTTP 429 et trois domaines marchands exploitables. | Inférence locale. Mesure de la synthèse en cours. | Rechargement de la vue et reprise du flux vérifiés. La capture Le Sportif a aussi été relue hors réseau dans un autre processus. |
| Dashboard, essai restreint, Qwen3-1.7B sur CPU | Une seule source demandée. Recherche et extraction en parallèle. Le tour terminé a promis une synthèse après une erreur d'outil et n'a fourni ni prix ni citation finale. | 216 s, 16 500 tokens, dont 170 générés. Aucun coût d'inférence fournisseur. | Réponse et erreur d'outil affichées dans le navigateur. Un second essai restreint a lu l'extrait en cache, répété des outils et a été annulé depuis le dashboard après 197 s et 10 172 tokens. |
| Collecte existante e-commerce | 31 URL distinctes, 9 marchands candidats et tentés. 5 sites fournissent des données reconnues, dont 4 avec des chaussures identifiables, 2 sans données reconnues et 2 refusés. Les 18 lignes incluent des produits hors brief et une page de catégorie. | 9,63 s, dont 7,27 s de recherche et 2,36 s de collecte. Pic de 5 collectes. 0 token, coût LLM 0 USD, coût web non remonté. | 18 lignes reproduites à l'identique depuis 9 captures par le parseur existant, sans requête réseau. |

### Comparaison du code nécessaire

La collecte de référence passe par la CLI et ses modules Python de composition, d'acquisition et de restitution. Sur le dashboard interactif, les quatre nouveaux fichiers TypeScript de production totalisent 372 lignes à l'introduction. Ils couvrent le client Runs, le proxy local et les deux vues. Le profil comporte 50 lignes YAML. L'exécution, les dépendances d'outils, le suivi et la session résident dans Hermes. Le parcours de référence reste disponible pour la vérification des preuves.

### Accès aux sources et relecture native

Le premier lot a reçu quatre refus de quota sur cinq URL. Le second a récupéré Stadium et ProSport. Les journaux montrent que Hermes a basculé de Firecrawl à Keenable dans son anneau gratuit après des refus du fournisseur. Les deux pages ont fourni des résultats de cache au troisième lot. La capture Le Sportif, relue par un second processus dans les dix minutes, a ensuite été recollectée une fois son TTL expiré. Garder les URL demandées et finales permet de reconnaître `stadium.tn` et sa redirection vers `www.stadium.tn`.

Les directives des fichiers `robots.txt` des trois pages collectées ont été relues pour les chemins concernés. L'extrait Le Sportif comprend des prix de fiches produit, dont 299,900 TND contre 479,800 TND pour la Samira. Stadium affiche notamment une remise de 27,78 % associée à la Court Line, avec prix absolu absent dans le passage vérifié. Le passage ProSport est tronqué et n'étaye pas un prix d'offre, même s'il comporte un sous-total de panier à zéro. Un comparatif de prix entre modèles équivalents exige des preuves supplémentaires. [Le Sportif](https://lesportif.com.tn/chaussures-de-sport) · [Stadium](https://www.stadium.tn/) · [ProSport](https://prosport.tn/collections/puma)

### Contrôle de la référence déterministe

La collecte a enregistré cinq prix et trois promotions. Après revue des produits, quatre prix et deux promotions concernent des chaussures. La promotion du tee-shirt Hummel est hors périmètre et « Chaussures » de Decathlon désigne une catégorie. Supersport fournit plusieurs produits identifiables, avec prix absent dans les preuves du lot.

| Page marchande dans la capture | Prix courant | Prix de référence explicite |
| --- | ---: | ---: |
| Neptune, Nike Revolution 6 | 259 TND | Inconnu. [Fiche](https://neptune.tn/products/47578/) |
| Tuttosport, Puma Maxstride Lite | 249,90 TND | Inconnu. [Fiche](https://www.tuttosport.com.tn/femme/23836-74416-puma-chaussures-maxstride-lite.html) |
| Hummel, HML Tyro II, référence 2042, taille 42 | 149,890 TND | 249,900 TND. [Fiche](https://www.hummel.tn/training/16922-173645-hml-tyro-ii-900899-2042.html#/1152-taille-42) |
| Hummel, HML Tyro II, référence 2001, taille 42 | 179,928 TND | 249,900 TND. [Fiche](https://www.hummel.tn/training/16921-173635-hml-tyro-ii-900899-2001.html#/1152-taille-42) |

Ces prix datent de la capture. Les liens permettent de retrouver les produits, et les extraits conservés permettent d'auditer les observations même si les pages évoluent. Aucun doublon exact d'URL candidate n'a été publié. Les deux variantes Hummel ont des références distinctes. Les prix de produits différents ne prouvent pas un écart de prix pour une même référence.

Wildkard a été écarté car `robots.txt` n'a pas pu être vérifié. Citymode a été écarté à la redirection hors périmètre. Pazario et Drest n'ont fourni aucun balisage pris en charge. La collecte déterministe restitue les preuves de prix, et ses catégories heuristiques laissent passer des produits hors sujet. Le rapport comparatif doit donc vérifier la pertinence métier en plus des valeurs.

## Procédure de reproduction

### A. Parcours natif

1. Démarrer le [profil Hermes](../../../infrastructure/hermes/README.md) et le [mode Hermes du dashboard](../../../apps/dashboard/README.md#mode-hermes). Garder un seul run actif pour les mesures.
2. Ouvrir **New mission** à l'adresse Vite indiquée et coller le [brief](chaussures-tunisie.txt). Cliquer sur **Launch mission**. Conserver l'identifiant affiché et noter les outils et enfants effectivement mobilisés. Recharger la page pendant le run et vérifier le retour de l'état.
3. Relever le statut et les tokens du run. Pour une durée mesurée côté gateway, soustraire la création du run à l'horodatage de son événement terminal. Consulter le résultat d'outil dans la session Hermes pour transcrire les preuves et distinguer un extrait d'index d'une page collectée.
4. Vérifier les prix relevés par URL, date, produit, devise et champ source. Dédupliquer au niveau de l'offre, compter les erreurs et les refus, puis vérifier si le rapport indique correctement les lacunes. Refaire un essai à froid et à chaud avant d'attribuer un gain au cache. Tester l'arrêt sur une mission séparée.

Le premier essai local a utilisé le GGUF Qwen3-4B Q4_K_M, révision `2f3b082b1356`, avec llama.cpp `b13046`. Le serveur expose 65 536 tokens avec YaRN (`--rope-scaling yarn --rope-scale 2 --yarn-orig-ctx 32768`), Jinja activé et le mode de raisonnement du serveur désactivé. À 16 384 tokens, Hermes refuse l'initialisation du modèle. [Modèle](https://huggingface.co/ggml-org/Qwen3-4B-GGUF/tree/2f3b082b1356a6123f7ed71e65aea340da25d53c) · [llama.cpp](https://github.com/ggml-org/llama.cpp/releases/tag/b13046)

### B. Parcours de référence

Depuis la racine, créer une entrée temporaire avec le même brief et les requêtes de référence, puis lancer la CLI. Le code de sortie 3 identifie une observation partielle.

```sh
benchmark_dir="$(mktemp -d)"
jq --rawfile brief docs/poc/hermes/chaussures-tunisie.txt '
  .name = "Chaussures de sport en Tunisie"
  | .objective = $brief
  | .ecommerce.site_limit = 10
  | .ecommerce.search_queries = [
      "chaussures de sport running Tunisie prix boutique en ligne",
      "chaussures sport promotions Tunisie soldes baskets magasin",
      "chaussures running acheter en Tunisie site catalogue dinars"
    ]
' services/mission-engine/examples/ecommerce-tunisie.json > "$benchmark_dir/mission.json"

uv sync --locked
uv run --locked mission-engine "$benchmark_dir/mission.json" --output-dir "$benchmark_dir/results"
```

Le parcours e-commerce au point de départ utilise Mission Engine, le registre, la recherche Firecrawl en appels directs au worker Hermes, la collecte HTTP et l'extracteur local. Task Engine n'ordonne que `task-graph-demo` dans la PR nº 12. Il ne fait pas partie du point de comparaison e-commerce. Le chemin interactif n'ajoute aucun processus Python propriétaire. [Task Engine](../../../services/task-engine/README.md) · [Contrat artefacts](../../../services/mission-engine/README.md#artefacts-et-retraitement)
