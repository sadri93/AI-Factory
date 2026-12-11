# Profil E-commerce & Marketing Intelligence

Le profil `ecommerce-intelligence` exécute les missions métier dans Hermes. Il utilise les sessions, la délégation native et Shared Expertise 1.1.0. Les skills versionnées fixent le périmètre, la forme des preuves et les contrôles. Les méthodes, études, stratégies et propositions d’amélioration proviennent des missions du profil. [Décision](../../docs/adr/0014-hermes-metier-ecommerce-marketing.md)

| Skill | Usage dans Hermes |
| --- | --- |
| `/ecommerce-mission` | Lancer une étude ou un dossier de lancement avec recherche, revue et proposition d’amélioration. |
| `/product-signal-qualification` | Étudier des tendances, qualifier les produits et distinguer ventes, estimations et popularité. |
| `/advertising-intelligence` | Examiner des publicités concurrentes, leurs messages, leurs performances documentées et leurs limites. |
| `/marketing-intelligence` | Acquérir des méthodes sourcées, préparer une stratégie originale ou analyser une expérience. |
| `/supplier-profit-intelligence` | Comparer les fournisseurs et construire des scénarios économiques documentés. |

## Installation dédiée

Utiliser Hermes v0.23.6 et un checkout du commit AI Factory choisi. Publier Shared Expertise 1.1.0 conformément à la procédure du socle. Le script MCP de cette version doit être présent dans le répertoire publié. Depuis la racine du dépôt, après synchronisation, installer le profil natif. [Bibliothèque](../shared-expertise/README.md) · [Distributions Hermes](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/profile-distributions.md)

```sh
uv sync --locked
hermes profile install ./agents/ecommerce-intelligence --yes
hermes -p ecommerce-intelligence skills list --enabled-only
hermes -p ecommerce-intelligence gateway status
```

Configurer `AI_FACTORY_WORKSPACE` dans le fichier `.env` du profil dédié avec le chemin absolu du checkout synchronisé. Le processus Hermes doit pouvoir lancer `uv`. Le serveur MCP `evidence` lance le vérificateur de la bibliothèque versionnée avec `uv run --locked --offline` et expose uniquement `validate_evidence`. Contrôler sa présence dans une nouvelle conversation avant de lancer une mission importante. [Configuration MCP](config.yaml) · [Découverte et filtrage MCP](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/features/mcp.md)

Le profil référence Gemini pour la recherche et la revue explicite, et DeepSeek pour les Workers. Une revue déléguée utilise un contexte frais et la route enfant configurée. Les routes ont été mesurées sur les lots de la PR 20. Avant tout appel payant, vérifier la disponibilité et les tarifs, autoriser l’identifiant OpenRouter du profil et établir une borne de dépense couvrant le Manager, les Workers, les revues et les outils. Comptabiliser l’engagé historique dans la cible de 5 USD et le plafond de 10 USD de l’étape. Une limite de crédit OpenRouter peut laisser terminer des requêtes déjà parties et les plafonds de tours et de temps de Hermes sont des limites d’exécution. Suspendre les appels payants si leur borne ne peut pas être garantie. [Mesures PR 20](../../docs/poc/shared-expertise/execution/README.md#modèles-et-coût) · [Limite de clé OpenRouter](https://learn.openrouter.ai/courses/first-request/create-an-api-key)

## Utilisation dans Bot Chat

Dans Hermes Desktop, ouvrir **Bots → Ecommerce Intelligence → Bot Chat** après le rescan du gateway. Pour ce test sur un lot fermé fictif, désactiver le toolset Web dans la conversation d’essai. [Gateways multi-profils](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/multi-profile-gateways.md)

> /product-signal-qualification Qualifie au 11 décembre 2026 les observations fictives sur P01. Le registre de la boutique indique 140 unités effectivement vendues en novembre. Un outil de marché estime 200 à 350 ventes sur douze mois sans méthode publiée. La plateforme affiche 2 300 vues et 21 avis. Utilise uniquement ces observations. Indique les inconnues sur les ventes et la rentabilité.

Pour un essai strict ou une première mission réelle, utiliser le [protocole de validation](../../docs/poc/ecommerce-intelligence/README.md). Rechercher la date ou le titre de la mission dans l’historique pour demander une comparaison datée ou une rétrospective. Le profil garde les propositions dans le chat. La publication d’une compétence suit la validation humaine et le versionnement Git.

### Rapport Markdown

Chaque mission importante, y compris partielle ou bloquée, se clôt par un rapport Markdown lisible de Hermes. Le rapport indique les décisions, les preuves, le verdict du Challenger, les enseignements et les coûts constatés. Les observations et le verdict structuré restent accessibles par leurs références.

Archiver la réponse finale de Hermes dans `rapport.md` dans le dossier privé de la mission et vérifier son ouverture. Pour conserver également le fil, utiliser `/save md transcription.md redact` dans Bot Chat. Hermes Desktop ouvre un dialogue de sauvegarde. Pour une session existante en CLI, utiliser l’export Markdown natif avec l’identifiant de session. [Commande `/save`](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/reference/slash-commands.md) · [Export de sessions](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/sessions.md#export-sessions)

Les exécutions automatisées enregistrent le contenu de la réponse finale dans le fichier de mission et renvoient le chemin après vérification. Pour une exécution interactive en lecture seule, l’opérateur archive la réponse finale. L’export du fil constitue une transcription des échanges et peut accompagner le rapport autonome.

Pour une mise à jour ou un retour arrière, sélectionner le commit et la version du socle validés. Appliquer les changements au seul profil dédié, conserver ses sessions et ses paramètres locaux d’accès, puis vérifier les skills et le serveur MCP dans une nouvelle conversation. Le verrouillage d’une publication se vérifie par la révision Git de la distribution et les versions dans les en-têtes des skills.
