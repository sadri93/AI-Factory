# POC Hermes-first

Le POC exécute cinq essais avec la CLI native de Hermes Agent. La mission compare la documentation d’uv et de pip sur la reproductibilité sous Python 3.12 pour évaluer la recherche et les citations. Le serveur MCP Microsoft Learn est testé dans un essai indépendant. [Résultats du 7 décembre 2026](resultats.md) · [Rapport sourcé](rapport.md)

## Rejouer les essais

Installer les dépendances du lanceur avec `uv sync --locked` depuis la racine du dépôt. Utiliser Python 3.12 sous Linux ou WSL avec `/proc` et les pidfds. Installer Hermes Agent selon sa procédure officielle, qui gère son runtime Python. Le lanceur a été vérifié avec Hermes Agent v0.23.6, révision `a6d60eda2aa6`. Le premier lancement dans chaque profil peut préparer les dépendances de Hermes. [Installation d’AI Factory](../../../README.md#installation-locale) · [Installation de Hermes Agent](https://github.com/NousResearch/hermes-agent)

Fournir `OPENROUTER_API_KEY` dans l’environnement de la commande via le gestionnaire de secrets utilisé localement. Le lanceur crée un profil temporaire par essai et n’a besoin d’aucune clé Firecrawl ou Microsoft Learn. L’accès réseau est requis vers OpenRouter, Firecrawl et, pour l’essai MCP, Microsoft Learn. [Modèle OpenRouter](https://openrouter.ai/nvidia/nemotron-3-ultra-550b-a55b:free) · [Serveur Microsoft Learn MCP](https://github.com/MicrosoftDocs/mcp)

```sh
hermes --version
uv sync --locked
uv run --locked python docs/poc/hermes/run.py
uv run --locked python docs/poc/hermes/run.py search extract
```

Sans argument, le lanceur exécute une fois chaque scénario. Les noms `reasoning`, `search`, `extract`, `mission` et `mcp` permettent de rejouer une sélection.

| Essai | Tours parent | Limite CLI | Vérification |
| --- | ---: | ---: | --- |
| `reasoning` | 1 | 45 s | Réponse `1.18` en français et justification correcte. |
| `search` | 2 | 60 s | Un appel natif `web_search`, trois résultats au plus et sélection de la page Astral sur le verrouillage. |
| `extract` | 2 | 60 s | Un appel natif `web_extract` sur deux URL, avec contrôle du contenu, de la provenance et de la troncature. |
| `mission` | 4 | 105 s | Une délégation à deux enfants, une recherche par enfant, puis une extraction de deux URL par le parent. Vérifier le chevauchement des sessions et chaque affirmation du rapport. |
| `mcp` | 3 | 60 s | Un appel en lecture seule à `microsoft_docs_search` et une URL pertinente tirée de sa réponse. |

Le lanceur traite les scénarios en série. La mission ouvre au plus deux sous-agents, sur un niveau et deux itérations par enfant. Le parent impose le modèle OpenRouter `nvidia/nemotron-3-ultra-550b-a55b:free`, hérité par les enfants, avec le fournisseur Nvidia et des chaînes de repli vides. Les reprises automatiques, la compression, la génération de titres et le cache web sont désactivés dans le profil. Pour la recherche et l’extraction, le lanceur utilise Firecrawl sans clé et fixe la taille des extraits à 2 000 caractères via les consignes des essais. [Routage OpenRouter](https://openrouter.ai/docs/guides/routing/provider-selection) · [Outils web Hermes](https://hermes-agent.nousresearch.com/docs/user-guide/features/web-search) · [Délégation Hermes](https://hermes-agent.nousresearch.com/docs/user-guide/features/delegation)

## Lire les traces

Le lanceur affiche l’emplacement du répertoire privé des résultats. `run.json` mesure la durée de la CLI, préparation du profil comprise. `events.jsonl` contient les appels du parent, la durée de ses outils et la réponse finale. `sessions.json` relève les appels LLM, les tokens, les coûts signalés et les horodatages du parent et des enfants. `tools.json` conserve le contenu donné au modèle par les outils, y compris les résultats des enfants. La durée d’un appel LLM individuel et la durée réseau de chaque URL d’un lot ne sont pas isolées par ces relevés.

Hermes peut mettre la clé en cache dans le profil. Le lanceur arrête la passerelle du profil après chaque essai, exporte les traces et supprime le profil temporaire. Les traces restent locales. Les chemins cités par Hermes vers le cache des pages complètes sont propres au profil temporaire. Le code de sortie décrit l’exécution CLI, tandis que la qualité du résultat se vérifie dans les traces selon le tableau ci-dessus.
