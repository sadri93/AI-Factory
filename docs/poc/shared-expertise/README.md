# Validation de l’expertise mutualisée

Essais du 10 décembre 2026 sur Hermes v0.23.6, révision `a6d60eda2aa6`. Les données du lot sont fictives. Les résultats du benchmark PR 18 sont les mesures de référence pour une comparaison de modèles. [Comparaison historique](../sales-intelligence/advanced/README.md) · [Catalogue](modeles.md)

| Essai | Résultat et portée |
| --- | --- |
| Chaîne native avec fournisseur de test local | Hermes installe le profil, charge le schéma par `skill_view`, lance deux Workers dont les requêtes se recouvrent, corrige une réponse de schéma invalide une fois, lance un reviewer à contexte frais et retourne le rapport. Le double fournit le contenu et l’erreur sémantique. Hermes fournit l’exécution, la validation de forme et la transmission. |
| Réconciliation déterministe | Deux observations attendues et conservées, aucune perte dans ce scénario. Le contrôle échoue si une observation disparaît, est altérée ou cite un extrait absent du document fourni. Il vérifie qu’un rôle final inventé reste en attente, faute de verdict favorable. Le test fait aussi échouer une décision vérifiée modifiée après revue. |
| CLI Hermes et modèle réel local | Qwen3-4B répond correctement en texte libre à une mission React freelance dont le client et le tarif sont inconnus. Le nouveau profil expose quatre skills externes et la skill métier locale. |
| Transport Hermes Desktop | Le service isolé répond aux RPC WebSocket utilisés par Desktop. Le profil est listé et le message transmis à une session intitulée `Bot Chat`. Une nouvelle connexion ouvre le chat par son titre et relit le rapport à l’identique. Qwen renvoie à tort un contrat nul et un client textuel « confidentiel » malgré la consigne de renseigner la valeur inconnue par `null`. Le rendu Electron et un cycle de revue dynamique avec un modèle qualifié restent à valider. |
| Réutilisation E-commerce | Un deuxième profil temporaire monte la même racine et ajoute `product-signal-qualification`. Qwen identifie correctement les ventes observées, l’estimation sans méthode publiée et les deux signaux de popularité du lot fictif. La définition des catégories est vérifiée sur ce cas unique. |
| Modèles gratuits distants | HTTP 429 avec chacune des deux routes explicites zéro coût. Aucun nouveau résultat sémantique ni gain de qualité, de coût ou de durée n’en est déduit. |
| Sources et collecte web | Les mécanismes de recherche et de provenance sont repris du benchmark. La validation de la nouvelle supervision porte sur un lot fermé. Aucun nouveau résultat commercial n’est attribué à Hermes. |

## Rejouer les tests

```shell
uv sync --locked
uv run --locked pytest
AI_FACTORY_TEST_HERMES=1 uv run --locked pytest -q agents/shared-expertise/tests/test_hermes_runtime.py
```

Le test natif demande la CLI Hermes installée séparément. Il installe la distribution dans un `HERMES_HOME` temporaire, utilise un fournisseur de test en boucle locale et des alias Manager/Worker distincts, sans importer d’identifiants. Le test en CI par défaut couvre la validation et la non-régression sans dépendre de Hermes. La durée du test complet dépend de la préparation du runtime externe.

## Proposition d’amélioration issue du benchmark

| Observation d’origine | Proposition et contrôle |
| --- | --- |
| Périmètre web PR 18, fiche Sopra proposée en mono et absente de la synthèse multi-agents. Manager à 94,8 % du coût de ce run. | Transmettre des identifiants et extraits bornés, réconcilier la sortie puis dédier un cas de test à une observation omise. Contrôle déterministe validé sur lot synthétique. Le gain de couverture et le surcoût d’une revue restent à mesurer sur le même lot web. |
| Rôle de l’intermédiaire ou portage affirmés sans preuve. | Vérifier indépendamment les affirmations et lier le verdict au texte et aux preuves exactes. Le double local simule un rejet pour rôle final inventé. Prochaine mesure avec des modèles autorisés, sur les mêmes cas ambigus avec verdict aveugle à l’annotation. |
| Les 22 fiches de l’inventaire élargi viennent de Codex. Cinq fiches au plus des essais Hermes sont confirmées après revue Codex, sur un périmètre distinct avec des ancres fournies. | Mesurer séparément découverte autonome, extraction à partir d’ancres, vérification Hermes et corrections externes. Utiliser uniquement des cas comparables pour décider d’un changement de stratégie. |

La proposition d’évolution reste distincte des captures et de l’historique des conversations. Les changements de skills et des routes passent par une revue, un repro comparable et une release Git. [Expérience initiale et attribution](../../research/capitalisation-sales-intelligence.md) · [Format de réflexion](../../../agents/shared-expertise/skills/ai-factory-learning/references/experience.md)
