# Catalogue et politique de sélection

Observation du 10 décembre 2026 avec Hermes v0.23.6. Les prix et résultats historiques s’appliquent aux routes, lots, accès et limites indiqués dans le benchmark. Vérifier la disponibilité, les règles de traitement, les paramètres d’outils et le coût complet avant de déployer une route. [Conditions de mesure et reçus](../sales-intelligence/advanced/README.md)

| Stratégie | Observation | Décision initiale |
| --- | --- | --- |
| Déterministe | Vérification locale des formats, dates, identifiants, extraits et liaisons de preuve. | Premier choix pour les invariants. Les champs métiers ambigus vont en revue. |
| DeepSeek V4.1 Flash via `deepinfra/fp8` | Lot fermé, 25/25 en précision sur deux passages, 23/24 en couverture, 156/160 champs, 23,42–39,66 s et 0,000429–0,000452 USD. Web borné, 3/5 après revue Codex. | Route économique candidate pour une qualification bornée. Évaluer les cas ambigus et l’usage des outils avant élargissement. |
| Gemini 3.8 Flash via `google-vertex/global` | Lot fermé, 23/24 et 159/160 champs en 150,41 s pour 0,066014 USD. Web borné, 5/5 après revue Codex, avec erreurs de portée des preuves. | Route candidate pour une recherche web complexe, avec revue des affirmations importantes. |
| Gemini manager et deux enfants DeepSeek | Lot fermé, 24/24 et 160/160 deux fois, 71,24–73,97 s pour 0,034249–0,040602 USD. Web borné, 4/5, avec une perte en consolidation. Le Manager représentait 94,8 % de 0,031687 USD. | Variante candidate quand les portions sont indépendantes et la couverture fermée prime. Mesurer le coût du Manager et la déperdition avant usage web courant. |
| Qwen3-4B local sur llama.cpp | Lot fermé historique, 3/18 en précision, 3/24 en couverture et 73/160 champs. Le nouveau test en chat Desktop sur une source fictive reproduit une mauvaise qualification structurée. | Route locale d’essai, sans qualification commerciale de production. |
| Nemotron 3 Ultra et Gemma 4 31B gratuits sur OpenRouter | Deux essais fermés, routes explicites `:free`, catalogue à 0 USD, repli désactivé. HTTP 429 sur les deux, sans réponse exploitable. | Aucune mesure de qualité. |

## Application

Les [variantes de configuration](routes.json) reprennent des clés natives de Hermes. Elles servent à la préparation d’un profil isolé après autorisation de la route. Le profil de dépôt utilise Qwen en local. L’activation des variantes OpenRouter requiert l’autorisation des dépenses et des transferts correspondants, y compris pour le reviewer et les éventuels enfants.

Pour une nouvelle mesure, partir du `config.json` du benchmark avancé et de sa [procédure](../sales-intelligence/advanced/README.md#protocole-reproductible). Choisir `economical`, `advanced` ou `parallel`. Le patch décrit seulement la route et le niveau de raisonnement. Les outils, fenêtres, limites et périmètres relèvent du scénario. Dans le protocole, remplacer le bloc de sélection de la variante par une fusion du patch dans le JSON du profil d’essai.

```bash
route=parallel
patch=$(jq -e --arg route "$route" '.[$route]' docs/poc/shared-expertise/routes.json)
jq --argjson patch "$patch" '. * $patch' docs/poc/sales-intelligence/advanced/config.json
```

Le benchmark mono conserve la délégation hors de son périmètre d’outils. Pour le protocole CLI, aligner son argument `--reasoning` sur `.agent.reasoning_effort` après application du patch.

La policy s’appuie sur la complexité, le risque et les mesures de qualité, coût et latence. Pour un périmètre simple, commencer en mono. Pour les enjeux élevés, réserver un contrôle indépendant et vérifier ses sources et permissions. Pour deux périmètres autonomes, accepter une délégation si la couverture ou le délai le justifie. Avec le backend natif, les enfants partagent la route de délégation. Un besoin de route distincte pour le reviewer relève d’un essai séparé avec `auxiliary.review` ou `model_map`, selon le niveau d’accès validé. [Skill de sélection](../../../agents/shared-expertise/skills/ai-factory-model-routing/SKILL.md)

## Proposition d’évolution

La responsabilité Model Intelligence est une tâche ponctuelle. À partir d’une erreur ou d’une nouvelle route, elle choisit un lot figé, définit le benchmark avant l’essai et propose un patch de configuration. Mesurer au minimum le taux de sorties valides, la précision, la couverture, les pertes de preuves, les appels d’outils, le temps de bout en bout et le coût par rôle. Conserver les échecs et les données de coût manquantes. La revue examine l’écart de périmètre de la mesure et le gain par rapport à la stratégie actuelle. [Format d’expérience](../../../agents/shared-expertise/skills/ai-factory-learning/references/experience.md)


## Exécution après la PR 19

Le profil Sales Intelligence 0.4.0 épingle les routes par modèle au moyen de `provider_routing.models`. La comparaison réelle du même lot PR 18 donne une couverture de 23/24 en mono pour chaque modèle et 24/24 pour Gemini avec deux Workers DeepSeek. Le test d’un reviewer Gemini depuis un Manager économique relève cinq verdicts corrects sur des affirmations préalablement défiées. Dans Desktop, le bouton de choix de modèle sélectionne la route du chat, et `/review` a réellement exécuté la route Gemini avec un parent DeepSeek dans le profil isolé. [Résultats et reçus](execution/README.md) · [Usage Desktop](../../../agents/sales-intelligence/README.md)
