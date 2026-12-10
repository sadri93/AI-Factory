# Capitalisation du benchmark Sales Intelligence

Observation du 10 décembre 2026 à partir des [mesures](../poc/sales-intelligence/advanced/README.md), traces privées et du profil installé. Ces conclusions portent sur les corpus et limites indiqués.

## Attribution des résultats

Les 22 fiches de l'inventaire élargi résultent d'une recherche et d'une qualification par Codex. Hermes a fourni des propositions sur un périmètre web distinct, puis Codex a relu les sources et corrigé les affirmations. Les six URL d'ancrage étaient fournies dans le prompt. Une extraction par Hermes ne démontre donc pas une découverte autonome.

| Essai | URL trouvées aussi par sa recherche web parmi ses résultats retenus | Fiches extraites et proposées par Hermes, validées après revue Codex | Réserve |
| --- | --- | --- | --- |
| DeepSeek mono | C02 | C02 Lille, C14 Iliad/Free, C17 Sopra Steria | ALTEN ancien proposé, disponibilité non confirmée. |
| Gemini mono | C03 | C01 Niort, C02 Lille, C03 Paris, C14 Iliad/Free, C17 Sopra Steria | Rôles d'intermédiaire et portage comportent des affirmations non étayées. ALTEN ancien proposé. |
| Gemini et deux enfants DeepSeek | Aucune de ces quatre URL dans les résultats de recherche conservés | C01, C02, C03 et C14 | Les enfants ont recherché et extrait, le manager a consolidé. Sopra manque à la consolidation. |

Les identifiants renvoient à l'inventaire privé. Les cinq fiches distinctes ci-dessus sont un recouvrement entre propositions Hermes et revue Codex. Les 17 autres fiches vérifiées ne sont pas attribuées à ces essais. Les traces ne permettent pas toujours de déterminer si une URL donnée à l'agent a influencé son choix après recherche. Le benchmark réel compare six ancres et deux circuits bornés. Il ne mesure pas la couverture du marché.

## Enseignements mesurés

| Observation | Preuve et portée |
| --- | --- |
| DeepSeek Flash économique sur le lot fermé | Deux passages à 25/25 en précision, 23/24 en couverture et 156/160 champs, pour 0,000452 et 0,000429 USD. Un même cas pertinent est omis. |
| Gemini manager et deux enfants DeepSeek | Deux passages à 24/24 opportunités et 160/160 champs, 73,97 et 71,24 secondes, 0,040602 et 0,034249 USD. |
| Gemini mono sur le même lot | 23/24 et 159/160, 150,41 secondes et 0,066014 USD. Un seul passage, avec 16 955 tokens de sortie dont du raisonnement. La comparaison de temps et de coût vaut pour ces essais. |
| Recherche web | Gemini mono couvre 5/5 fiches confirmables, la délégation 4/5 et DeepSeek mono 3/5 après revue Codex. Un passage par configuration, accès et troncatures variables. |
| Coût multi-agents web | Manager 0,030053 USD sur 0,031687 USD, environ 94,8 %. Les reçus sont disponibles par agent dans les métriques anonymisées. |
| Erreurs | Une fiche n'est pas remontée à la consolidation et des rôles d'intermédiaire ou du portage sont affirmés sans preuve suffisante. Les sorties finales nécessitent une revue. |
| Qwen3-4B local | 3/18 en précision, 3/24 en couverture et 73/160 champs dans la configuration testée. Cette mesure ne suffit pas pour qualifier d'autres configurations locales. |

## Profil Desktop et accès aux rapports

Le profil installé utilise `custom`, `qwen3-4b` sur `127.0.0.1:18644`, contexte 65 536, sans fournisseur de secours. Il expose `web` et `skills`, charge automatiquement `tech-mission-sourcing`, limite l'exécution à 12 tours et 240 secondes et utilise Firecrawl gratuit. Le gateway est partagé avec le profil par défaut via le multiplexer. Les profils expérimentaux utilisaient des répertoires isolés, des routes OpenRouter explicites et, pour la délégation, deux enfants DeepSeek et un manager Gemini. La configuration installée ne constitue pas le parcours multi-agents mesuré.

Le 10 décembre, le modèle local répondait, la CLI listait la skill activée et son empreinte correspondait à celle du dépôt. Cela vérifie le fichier installé. La lecture par une conversation Desktop existante et le rechargement de son contexte n'ont pas été observés. Démarrer une nouvelle conversation pour charger la version installée.

Les rapports sont accessibles au compte local sous `~/ai-factory-results/sales-intelligence-2026-12-10/`, notamment `rapport.md`, `opportunites.json`, `opportunites.csv` et `candidats.csv`. Le répertoire et les contacts sont privés. Les toolsets configurés n'exposent pas de terminal ou d'outil de lecture de fichiers. L'accès direct de Bot Chat à ces fichiers n'a pas été démontré. Il peut recevoir un extrait fourni par l'utilisateur dans la conversation, selon les permissions effectivement disponibles. La consultation directe est possible depuis le système de fichiers local.

## Expériences prioritaires

| Priorité | Hypothèse et vérification proposée |
| --- | --- |
| 1 | Tester Worker–Reviewer–Challenger indépendant avec accès contrôlé aux mêmes preuves, puis comparer erreurs, omissions, coût et temps à Gemini mono. L'indépendance du reviewer reste à démontrer. |
| 2 | Exiger de chaque enfant un inventaire d'identifiants, preuves et statuts, puis comparer cet inventaire à la sortie du manager. Mesurer pertes et doublons au transfert. |
| 3 | Conserver les extraits originaux autorisés, dates, URL demandées et finales, erreurs et troncatures. Évaluer les sessions et l'Artifact Store existant avant tout développement. Les traces locales actuelles constituent une preuve partielle et privée. |
| 4 | Comparer un modèle économique pour planification et consolidation simples avec une escalade explicite vers un modèle avancé pour les cas ambigus. Tester le routage natif et ses limites, sans supposer un routage dynamique déjà démontré. |
| 5 | Vérifier de façon déterministe dates, unités, formats et doublons avec des cas ambigus, fuseaux et données absentes. Une identité incertaine reste à revoir. |
| 6 | Tester le scoreur sur sorties malformées, identifiants inconnus ou répétés, doublons et absence de résultats. Mesurer précision, couverture, erreurs factuelles, preuves transmises et coûts par étape. Évaluer son traitement des lignes dupliquées et la définition des dénominateurs avant de comparer de nouveaux runs. |

La délégation hétérogène et les compteurs natifs sont démontrés sur les essais décrits. Un reviewer indépendant, un routage dynamique et la conservation durable et complète des preuves pour Bot Chat restent à expérimenter. L'historique commercial réimportable et un accès intégré vérifié aux rapports restent à qualifier. Les améliorations passent d'abord par les capacités et configurations natives, puis par les composants existants si leurs contrats conviennent.

## Déploiement reproductible à évaluer

La configuration actuelle reste installée. Pour reproduire la configuration expérimentale sans modifier le gateway partagé ou le profil personnel, utiliser un profil temporaire et la [procédure CLI bornée](../poc/sales-intelligence/advanced/README.md#protocole-reproductible), variante `delegated` pour le lot fermé ou `advanced` pour la recherche web. Elle fixe les modèles, routes, limites et absence de repli dans `config.json`, puis charge la skill versionnée. La clé doit être fournie hors dépôt. La procédure nécessite une nouvelle autorisation avant tout appel payant et une vérification des tarifs, des sources et des résultats. Une configuration Desktop quotidienne reste à choisir après ces essais. Pour mettre à jour uniquement la skill du profil dédié, suivre la [procédure d'installation](../../agents/sales-intelligence/README.md#installation-locale).
