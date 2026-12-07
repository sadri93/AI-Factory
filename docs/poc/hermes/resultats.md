# Résultats du POC Hermes-first

Essais exécutés le 7 décembre 2026 sous Linux avec Hermes Agent v0.23.6, révision `a6d60eda2aa6`, Python 3.14.9 pour Hermes et Python 3.12.16 pour le lanceur du monorepo. Le catalogue et le point de terminaison OpenRouter annonçaient un tarif de 0 $ pour les tokens d’entrée et de sortie du modèle demandé, servi par Nvidia, et la prise en charge du raisonnement et des appels d’outils. Les appels authentifiés depuis Hermes ont abouti avec ce modèle pour le parent et les deux enfants. [Catalogue OpenRouter](https://openrouter.ai/nvidia/nemotron-3-ultra-550b-a55b:free)

## Mesures

La durée murale inclut la préparation à froid de chaque profil. La durée Hermes vient de l’événement final de la CLI. Les appels et tokens sont ceux de la base de sessions de Hermes, enfants compris pour la mission. Les tokens de raisonnement sont inclus dans la sortie. Hermes estime le coût LLM à 0,00 $ pour toutes les sessions mesurées. Le champ de coût effectivement facturé était vide.

| Essai | Durée murale | Durée Hermes | Appels LLM | Tokens entrée / sortie / raisonnement | Résultat |
| --- | ---: | ---: | ---: | ---: | --- |
| Raisonnement | 25,70 s | 14,52 s | 1 | 754 / 225 / 185 | `1.18`, justification correcte en français. |
| Recherche et appel d’outil | 28,36 s | 17,58 s | 2 | 4 676 / 199 / 135 | `web_search` a réussi en 2,99 s. Trois résultats, dont la page Astral attendue en deuxième position. |
| Extraction | 39,50 s | 26,71 s | 2 | 5 307 / 557 / 307 | `web_extract` a répondu en 1,76 s. Deux pages sur deux contenaient du texte utile et les deux étaient tronquées. |
| Mission avec délégation | 76,05 s | 64,74 s | 7 | 21 948 / 1 973 / 635 | Deux recherches déléguées, deux URL officielles confirmées et deux pages extraites. Rapport français avec une citation insuffisamment étayée. |
| MCP, catalogue différé et 2 tours | 38,75 s | 27,93 s | 2 | 3 881 / 160 / 64 | Une découverte et un appel MCP réussi en 0,55 s. La réponse contient une URL pertinente, mais la CLI sort avec le code 1 après épuisement des tours. |
| MCP, catalogue différé et 3 tours | 37,99 s | 27,45 s | 3 | 6 162 / 233 / 89 | Deux découvertes et un appel MCP réussi en 0,52 s. Même URL et même code de sortie. |
| MCP, outil exposé directement | 47,57 s | 37,23 s | 2 | 9 324 / 166 / 104 | Un appel en 0,61 s, dix résultats côté serveur, une URL pertinente en réponse et un code de sortie 0. [Article renvoyé](https://learn.microsoft.com/azure/developer/python/sdk/azure-sdk-library-usage-patterns) |

Le sondage initial a aussi confirmé que le gateway refuse le drapeau CLI `--run-budget` avant tout appel LLM. Le lanceur fixe le budget via `agent.run_budget_seconds` et applique une limite murale côté processus.

Le parcours retenu totalise 14 appels LLM et 45 129 tokens, dont 1 366 de raisonnement. Les deux essais MCP avec catalogue différé ajoutent 5 appels LLM. Pour le serveur à un seul outil, l’exposition directe économise des tours. Sa réponse contient dix extraits et l’essai direct a consommé plus de tokens d’entrée que les deux essais exploratoires pris séparément.

### Délégation native

Les deux enfants ont démarré à 22 ms d’intervalle d’après les horodatages des sessions. Leurs durées de 8,80 s et 14,02 s se chevauchent sur environ 8,83 s dans la base de sessions. Le parent a récupéré les deux résultats dans un seul appel `delegate_task` qui a duré 14,16 s, puis a appelé `web_extract` en 0,78 s.

| Session | Appels LLM | Tokens entrée | Tokens sortie | Tokens raisonnement | Observation |
| --- | ---: | ---: | ---: | ---: | --- |
| Parent | 3 | 11 723 | 1 647 | 446 | Délégation, extraction, synthèse. |
| Enfant uv | 2 | 5 341 | 147 | 84 | Un `web_search`, URL Astral classée troisième dans sa recherche. |
| Enfant pip | 2 | 4 884 | 179 | 105 | Un `web_search`, URL PyPA classée première dans sa recherche. |

Le parent attend la fin du lot en CLI one-shot. Le parallélisme concerne les enfants à l’intérieur de ce lot. Les deux URL passées à `web_extract` étaient fixées dans le scénario et ont correspondu aux URL proposées par les enfants. La sélection autonome des URL par le parent reste à valider.

## Sources et qualité du rapport

| Source | Provenance et extraction | Preuves utiles |
| --- | --- | --- |
| Astral, « Locking and syncing » | URL demandée `/uv/concepts/projects/sync/`, URL renvoyée avec le fragment `#malware-checks`. Extrait anglais tronqué avec 1 436 caractères de début et 444 de fin sur 9 854 caractères nettoyés. | Le début couvre le lockfile, la synchronisation et le comportement de `--locked`. [Page officielle](https://docs.astral.sh/uv/concepts/projects/sync/#automatic-lock-and-sync) |
| PyPA, « Repeatable Installs » | URL demandée et renvoyée `/en/stable/topics/repeatable-installs/`. Extrait anglais tronqué avec 1 415 caractères de début et 500 de fin sur 5 058 caractères nettoyés. | Le début couvre `==` et le rôle de `pip freeze` pour les dépendances transitives. [Page officielle](https://pip.pypa.io/en/stable/topics/repeatable-installs/#pinning-the-package-versions) |

Le relevé des neuf affirmations du rapport brut en rattache huit à l’extraction. L’affirmation sur `--require-hashes` va au-delà du texte reçu et le fragment `#hash-checking-mode` utilisé par le modèle diffère de l’ancre officielle. Cette affirmation est vérifiable dans la page complète. Le [rapport révisé](rapport.md) s’en tient aux passages collectés. [PyPA — Hash-checking](https://pip.pypa.io/en/stable/topics/repeatable-installs/#hash-checking)

## Limites et dépendances

- La réussite sur le modèle gratuit et Firecrawl sans clé établit la faisabilité de cette mission à deux sources. Le débit, les quotas, la variabilité de la latence et la disponibilité du modèle ou du backend restent à mesurer sur des répétitions. Les tarifs et limites du catalogue peuvent évoluer. [Limites OpenRouter](https://openrouter.ai/docs/api/reference/limits) · [Backends web Hermes](https://hermes-agent.nousresearch.com/docs/user-guide/features/web-search)
- Les essais web reposent sur le backend Firecrawl accessible sans clé au moment du test. Un accès Firecrawl provisionné avec des limites connues, ou un autre backend configuré et mesuré, reste une dépendance pour une exécution régulière. Aucun scénario de quota ou d’erreur partielle du backend n’a été reproduit.
- La troncature des pages réduit les preuves disponibles. `stream-json` peut aussi couper l’aperçu d’un outil à 5 000 caractères. Le relevé s’appuie sur le message d’outil persisté par Hermes pour contrôler les deux extraits. Il faut conserver l’URL demandée et l’URL renvoyée pour retrouver la source.
- Une réponse HTTPS valide, un résultat d’outil réussi ou une sortie CLI à 0 ne garantit pas la qualité du rapport. Les extraits et les ancres des liens doivent être contrôlés. L’installation elle-même, la persistance des preuves et leur récupération après redémarrage restent des étapes du MVP.
- Les tours limitent la boucle du modèle. La durée murale borne aussi l’amorçage du profil et les appels lents. Les mesures de tokens portent sur les réponses reportées par Hermes. Elles n’établissent ni le nombre de tentatives réseau internes à OpenRouter, ni un plafond global indépendant de tokens par suite.
