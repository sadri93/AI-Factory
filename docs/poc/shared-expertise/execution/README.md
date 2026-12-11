# Exécution réelle et apprentissage via Hermes

Observations des 10 et 11 décembre 2026 après la PR 19. Runtime Hermes v0.23.6, révision `a6d60eda2aa6`. Les lots fermés sont fictifs. Dans les deux essais publics guidés, Codex a interrogé les API documentées et transmis à Hermes les champs utiles déjà sélectionnés, sans coordonnées, description libre ou secret. Le 11 décembre, un essai séparé a testé la découverte dans deux flux publics avec l’outil natif Hermes.

## Modèles et coût

DeepSeek V4.1 Flash 1017 via DeepInfra `fp8` était disponible à 0,098 USD par million de tokens en entrée et 0,294 USD en sortie. Gemini 3.8 Flash via Google Vertex Global était disponible à 0,75 et 3,75 USD respectivement. Les deux routes figuraient dans le registre ZDR d’OpenRouter. Le registre signale une rétention de sécurité pour la route Google. Les essais ont utilisé uniquement les lots fictifs et des champs publics sélectionnés. Les appels instrumentés requièrent ZDR, refusent le repli et les outils fournisseurs facturés, bloquent les routes hors liste et réservent le pire coût avec la fenêtre complète avant l’appel. [DeepSeek](https://openrouter.ai/deepseek/deepseek-v4.1-flash-1017) · [Gemini](https://openrouter.ai/google/gemini-3.8-flash) · [Routage OpenRouter](https://openrouter.ai/docs/guides/routing/provider-selection)

Le relevé totalise environ **0,363 USD constatés**, et environ **3,02 USD réservés ou facturés** si les appels sans reçu consommaient leur borne. Les premiers passages CLI et Desktop ont exécuté certaines requêtes dans un processus gateway distinct du gardien HTTP. Ils ont été rapprochés après exécution avec les reçus du fournisseur et sont inclus dans le relevé. Le plafond de 5 USD était fixé pour l’expérience. Le gardien instrumente le lanceur local de benchmark, distinct de la configuration interactive quotidienne de Desktop. [Reçus agrégés par modèle et essai](measurements.json)

## Mesures

| Variante | Résultat observé | Durée observée | Coût constaté |
| --- | --- | ---: | ---: |
| DeepSeek mono, lot PR 18 | 25/25 en précision, 23/24 en couverture, 155/160 champs. Le CSV contient 32 lignes avec une introduction hors format. | 24,6 s avec démarrage | 0,000761 USD |
| Gemini mono, lot PR 18 | 25/25, 23/24, 159/160. CSV récupéré depuis la session native après expiration du client. L’essai borné à 4 096 tokens a livré 24 lignes et 17/24, avec une sortie tronquée. | 182,01 s dans la session native | 0,128119 USD sur le passage complet |
| Gemini Manager et 2 Workers DeepSeek, lot PR 18 | 26/26, 24/24, 160/160. Rapport CSV complet. | 122,86 s avec démarrage | 0,024926 USD, dont 0,023320 Manager et 0,001606 Workers |
| DeepSeek Manager et reviewer Gemini, lot indépendant | 5/5 verdicts sur la qualification exacte et quatre affirmations non étayées. Une première tentative a rendu un accusé avant le verdict. | 25,47 s pour le passage achevé | 0,0110 USD pour la revue achevée et environ 0,00139 USD pour les deux appels Manager du même passage |
| Gemini avec supervision 1.1, lot indépendant | Deux paquets DeepSeek de six observations et un reviewer en contexte frais. 12/12 observations identiques conservées. Rapport JSON accepté par le contrôle strict hors ligne malgré l’état final partiel du tour. 11/12 catégories exactes, avec une republication d’une mission retenue comme exclusion dans l’annotation du rapport. | 100,98 s sur le passage | 0,0910 USD constatés sur les essais de cette variante, plus une réservation sans reçu |
| E-commerce, lot indépendant | 8/8 catégories, 8/8 observations transmises. Les paquets de ce run avaient une enveloppe JSON différente du contrat standard et échouent au mode strict. | 40,63 s sur le passage | 0,00429 USD constatés sur les essais de cette variante, plus deux réservations sans reçu |
| Sales, sources publiques guidées | 10/10 fiches inventoriées, aucune mission freelance confirmée dans les champs fournis. Le modèle a ajouté des hypothèses sur les rôles d’annonceurs. Les conclusions commerciales restent en revue. | 31,49 s | 0,001849 USD |
| E-commerce, sources publiques guidées | 3 961 vues en sept jours et trois prix historiques. Le modèle distingue les vues, le prix observé et l’absence de données de ventes ou de marge. Le total de vues a été recalculé localement. | 13,28 s | 0,000795 USD |
| Bureau Hermes, essai isolé | Saisie réelle dans Bots → Sales Intelligence. DeepSeek a rendu le contrat correct et deux champs inconnus à `null`. À la réouverture, le rapport était visible. `/review` a rendu son verdict dans le chat avec Gemini, puis DeepSeek l’a synthétisé. | 2,1 s pour la requête initiale, 4,2 s pour Gemini | 0,001550 USD DeepSeek et 0,006371 USD Gemini |

Les champs de classification du lot PR 18 sont évalués avec les annotations historiques. Les métriques qui extraient des lignes CSV d’une réponse avec du texte en plus gardent l’écart de format explicite. Les validations des sources publiques utilisent les champs d’API, sans conclure à partir de descriptions ou pages absentes. Les deux premiers passages publics restent attribués à une qualification guidée. Le passage autonome est décrit séparément. [Référence PR 18](../../sales-intelligence/advanced/README.md) · [Jobicy](https://jobicy.com/jobs-rss-feed) · [Himalayas](https://himalayas.app/docs/remote-jobs-api) · [Wikimedia](https://doc.wikimedia.org/generated-data-platform/aqs/analytics-api/documentation/getting-started.html) · [Open Prices](https://prices.openfoodfacts.org/api/docs)

## Boucle d’amélioration

**Expérience et proposition.** Les tests 1.0 limitaient la transmission à quatre observations par Worker. Le benchmark indépendant en affecte six au même Worker et demande de conserver exclusions, doublons et sources. La proposition agrandit le paquet et impose un contrôle de complétude, des originaux et de la liaison de la revue.

**Challenger et benchmark.** Le cas du paquet absent a atteint le vérificateur stdio depuis un vrai tour DeepSeek et a été refusé. Un test demande au Worker de signaler la couverture partielle en v1.0. Sur les mêmes six originaux et la même route, le paquet 1.0 contient 4/6 observations en 19,54 s pour 0,001857 USD. Le paquet 1.1 en contient 6/6 en 30,27 s pour 0,002492 USD. Deux paquets v1.1 de six observations ont ensuite survécu intacts à la synthèse Sales. Les conditions sont des mesures unitaires, avec une relance supplémentaire dans le passage v1.1.

**Promotion.** La suite vérifie les paquets et observations omis, les originaux inventés, les verdicts manquants et les affirmations modifiées. Le code et les schémas sont versionnés dans la PR. Le profil de test a chargé la nouvelle procédure. Lors d’un essai supplémentaire, la demande portait uniquement sur la correction d’un rapport important. Le bot a ajouté une section Expérience et a proposé un cas de régression sur l’identification non étayée du client. Les rapports guidés ont également proposé une expérience de preuve de contrat et un échantillonnage daté des prix. Ces propositions restent dans les résultats d’essai, à valider par un humain avant versionnement et promotion.

## Validation du 11 décembre

Le statut HTTP 429 avait expiré. Le premier essai du profil courant a toutefois échoué avant tout appel. Hermes voyait l’entrée OpenRouter issue du profil personnel, mais l’isolait de la valeur en environnement. La clé a été rendue disponible au seul profil Sales Intelligence avec l’autorisation de l’utilisateur. Le gateway existant a ensuite rendu le cas fermé en 2,07 s, avec contrat freelance, Lyon, client final et TJM à `null`. La réponse est conservée dans l’historique du profil. Le reçu est de 0,000746 USD pour DeepSeek. L’interface Desktop, la réouverture de Bot Chat et la revue Gemini avaient été vérifiées sur l’instance graphique isolée. [Configuration du profil](../../../../agents/sales-intelligence/README.md)

Hermes a choisi `react` et construit deux requêtes sur les API autorisées, sans annonce fournie par Codex. L’appel natif `web_extract` a lu les deux flux et rendu trois annonces de chacun. DeepSeek a inventorié les six annonces, avec un type Full-Time dans les six extraits et zéro mission freelance confirmée. L’essai couvre la découverte dans les flux et la qualification de champs publics. L’ouverture des pages de détail, la vérification des dates de publication et un benchmark de couverture du marché restent distincts. Durée modèle et outils de 17,97 s pour 0,001142 USD. Le premier essai, bloqué localement par le gardien avant le fournisseur web, a coûté 0,000975 USD en appels de modèle. [Brief autonome](autonomous-web.txt) · [Jobicy](https://jobicy.com/jobs-rss-feed) · [Himalayas](https://himalayas.app/docs/remote-jobs-api)

## Rejeu

Les fichiers `sales.json` et `ecommerce.json` sont des originaux fictifs. Les références d’évaluation restent chez l’évaluateur. Les briefs d’essai Sales et revue se complètent par le JSON du lot. Pour une exécution réelle, créer un `HERMES_HOME` isolé dans le répertoire du journal de coût, y placer le `config.yaml` au format JSON du profil d’essai et monter les skills choisies. Adapter les bornes du lot et les routes à celles vérifiées. Fournir l’identifiant uniquement via le gestionnaire de secrets ou l’environnement du processus.

```shell
HERMES_HOME=/chemin/essai/profil /chemin/python-hermes budget.py \
  --runtime /chemin/hermes-agent --ledger /chemin/essai/ledger.json \
  --run supervision-v11 < brief-et-originaux.txt
```

Le lanceur appelle le runtime Hermes directement, conserve les sorties et les appels d’outils dans le profil d’essai et enregistre la facturation disponible. Les cas de non-régression et le vérificateur stdio s’exécutent sous uv sans fournisseur distant. L’option `--public-jobs` admet deux extractions Firecrawl anonymes, une par API et trois annonces au plus par source, en utilisant le brief autonome. Elle conserve une liste de champs publics et omet les descriptions et coordonnées. Les essais du client Desktop utilisent une instance et un profil isolés. [Tests du vérificateur](../../../../agents/shared-expertise/README.md#version-11-et-vérification-stricte)
