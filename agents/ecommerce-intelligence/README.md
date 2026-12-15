# Profil E-commerce & Marketing Intelligence

Le profil `ecommerce-intelligence` exécute les missions métier dans Hermes. Il utilise les sessions, la délégation native et Shared Expertise 1.1.0. Les skills versionnées fixent le périmètre, la forme des preuves et les contrôles. Les méthodes, études, stratégies et propositions d’amélioration proviennent des missions du profil. [Décision](../../docs/adr/0014-hermes-metier-ecommerce-marketing.md)

| Skill | Usage dans Hermes |
| --- | --- |
| `/ecommerce-mission` | Lancer une étude ou un dossier de lancement avec recherche, revue et proposition d’amélioration. |
| `/product-signal-qualification` | Étudier des tendances, qualifier les produits et distinguer ventes, estimations et popularité. |
| `/advertising-intelligence` | Examiner des publicités concurrentes, leurs messages, leurs performances documentées et leurs limites. |
| `/marketing-intelligence` | Acquérir des méthodes sourcées, préparer une stratégie originale ou analyser une expérience. |
| `/supplier-profit-intelligence` | Comparer les fournisseurs et construire des scénarios économiques documentés. |
| `/market-evidence-methods` | Comparer des offres, échantillonner des avis et formuler une expérience réfutable. Candidate réservée à la qualification jusqu’à validation. |

## Installation dédiée

Utiliser Hermes v0.23.6 et un checkout du commit AI Factory choisi. Publier Shared Expertise 1.1.0 conformément à la procédure du socle. Le script MCP de cette version doit être présent dans le répertoire publié. Installer le profil dans une racine Hermes dédiée au pilote pour limiter la recherche d’historique à ses sessions. Depuis la racine du dépôt, après synchronisation, installer le profil natif. [Bibliothèque](../shared-expertise/README.md) · [Distributions Hermes](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/profile-distributions.md)

```sh
uv sync --locked
(
  export HERMES_HOME="$HOME/.local/share/ai-factory/hermes-ecommerce-pilote"
  hermes profile install ./agents/ecommerce-intelligence --yes
  hermes -p ecommerce-intelligence skills list --enabled-only
  hermes -p ecommerce-intelligence cron list
)
```

Configurer `AI_FACTORY_WORKSPACE` dans le fichier `.env` du profil dédié avec le chemin absolu du checkout synchronisé. Le processus Hermes doit pouvoir lancer `uv`. Le serveur MCP `evidence` expose `validate_evidence` avec la bibliothèque versionnée. Le serveur `snap_ads` expose la recherche POST par marque et la vérification d’un identifiant dans la bibliothèque publique Snap, fonctions que l’extraction Web par URL ne couvre pas. La recherche retourne une page complète et son curseur. Elle est limitée à la France et transmet à Snap le nom de la marque et les dates. Les résultats restent des métadonnées à qualifier sur les originaux. [Configuration MCP](config.yaml) · [API Snap Ads Gallery](https://developers.snap.com/marketing-api/Ads-Gallery-Api/using-the-api)

Connecter le compte Codex dans le profil E-commerce. Fournir `AI_FACTORY_INFERENCE_TOKEN` au seul profil et servir le contrôle local d’inférence sur `127.0.0.1:19125`. Le contrôle détient la clé OpenRouter autorisée dans sa mémoire de processus. Il réserve le coût majoré avant de transmettre une requête et conserve la réservation en l’absence de reçu. Les appels au fournisseur nommé `ecommerce-budget` utilisent le même registre avec un plafond cumulé de 3 USD, y compris les appels simultanés. Réutiliser le registre existant lors d’un redémarrage. [Décision et contraintes](../../docs/adr/0015-plafond-inference-ecommerce.md)

## Basculement Codex vers OpenRouter

Le Manager démarre sur GPT-6.2 Sol via Codex. Les Workers et le Challenger héritent de la route active et de la chaîne `fallback_providers` du Manager, y compris quand il est déjà sur le secours. Le Challenger métier utilise une délégation dans un contexte frais. La commande `/review` emprunte la même délégation avec `auxiliary.review.provider: auto`. Un fournisseur ou un modèle épinglé dans cette section ferait perdre la chaîne à `/review` dans Hermes v0.23.6.

Quand Codex renvoie une erreur éligible, Hermes utilise Gemini 3.8 Flash via `custom:ecommerce-budget`. Il conserve le contexte et retente Codex lors d’un tour suivant, une fois le délai de reprise écoulé. Les nouveaux enfants suivent alors Codex. Les routines suivent la route du profil et restent en pause jusqu’à la décision de les lancer. Le backend de délégation choisit la route de secours selon la disponibilité du fournisseur.

Le profil demande un effort `low` sur les deux routes. Hermes ajuste les valeurs proposées à la capacité de chaque modèle et permet une sélection par session. Sur la révision installée, un agent créé avec `medium` a conservé l’effort `low` du secours quand il est revenu à Codex. Le défaut commun évite cette dérive lors de la reprise automatique. [Fallback natif](https://hermesagent.com/docs/user-guide/features/fallback-providers) · [Sélection des modèles](https://hermesagent.com/docs/user-guide/configuring-models)

Depuis la racine Hermes dédiée, vérifier la chaîne avec `hermes -p ecommerce-intelligence fallback check`. L’option `--live` envoie une requête OpenRouter réelle. Ouvrir un nouveau chat pour vérifier la route par défaut si une session a déjà mémorisé une sélection explicite. [Décision et mesures](../../docs/adr/0015-plafond-inference-ecommerce.md#basculement-codex-vers-openrouter)

Le serveur MCP `market_signals` expose deux lectures publiques bornées, le flux Trends France et les vues Wikimedia de l’édition en français. La skill candidate décrit comment comparer dates, catégories et périmètres, et comment documenter les avis et les refus. [Audit des catalogues et sources](../../docs/poc/ecommerce-intelligence/competences-et-sources.md)

## Utilisation dans Bot Chat

Utiliser un gateway lancé depuis la racine dédiée et y connecter Hermes Desktop. Dans **Bots → Ecommerce Intelligence → Bot Chat**, ouvrir le volet **Routines** pour retrouver les quatre routines et l’historique de leurs exécutions. À l’installation initiale, elles sont en pause et n’ont aucune prochaine exécution. Avant une réinstallation sur un profil existant, vérifier leur état car Hermes le préserve. Les rapports restent dans le stockage natif du profil. [Gateways multi-profils](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/multi-profile-gateways.md) · [Connexion Desktop](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/desktop.md) · [Pilote soumis à approbation](../../docs/poc/ecommerce-intelligence/pilote-7-jours.md)

### Basculer entre les environnements Desktop

Ouvrir Desktop avec la racine personnelle habituelle. Le gateway local sert le profil par défaut et `sales-intelligence`. Le profil E-commerce est servi depuis la racine dédiée du pilote. Ajouter son dashboard Hermes dans **Settings → Gateways → Saved connections → Add connection → Remote gateway**, avec le nom **AI Factory**, une adresse stable sur `127.0.0.1` et le jeton de session propre à ce dashboard. Garder la connexion locale comme primaire. Vérifier la connexion enregistrée avec **Test**. [Registre multi-gateways](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/multi-connection-desktop.md)

Le dashboard E-commerce peut utiliser un service utilisateur qui lance `hermes serve --host 127.0.0.1 --port 19123 --skip-build` avec le `HERMES_HOME` dédié et `HERMES_DASHBOARD_SESSION_TOKEN` pointant vers un fichier privé via `file:<chemin>`. Le dashboard ouvre l’accès Desktop. Le processus scheduler du gateway reste responsable des routines dans sa propre racine. Avant de fixer le port, vérifier qu’aucun dashboard de cette racine n’est déjà actif sur un autre port. [Authentification par jeton](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/features/web-dashboard.md#deployment-session-token-provider-token-only-deployments)

Dans **Sessions**, sélectionner le gateway puis le profil. Le gateway local donne accès au profil par défaut et à Sales Intelligence. **AI Factory → Ecommerce Intelligence** ouvre le profil métier. **Bots** présente aussi les profils des deux gateways. Avant la bascule, sauvegarder les bases de sessions, le registre et les états de routines. Vérifier la présence des sessions existantes, le maintien des schedulers et l’état des routines de chaque racine après la bascule.

### Développer AI Factory depuis Desktop

Dans **Bots → AI Factory → Ecommerce Intelligence**, ouvrir une nouvelle conversation pour obtenir les outils du profil. Le terminal, les fichiers et `execute_code` utilisent le même bac à sable Docker persistant. Le checkout de travail est sous `/workspace/ai-factory`. Hermes peut y préparer un outil, modifier la configuration versionnée, lancer les vérifications et créer des commits locaux. Le navigateur Chromium du conteneur sert aux pages de test locales. Pour les sources publiques, le profil conserve la recherche Web et les MCP de lecture existants. [Terminal Hermes](https://hermesagent.com/docs/user-guide/configuration#terminal-backend-configuration) · [Outils Hermes](https://hermesagent.com/docs/user-guide/features/tools)

L’opérateur prépare l’image et le bundle depuis le checkout approuvé. La construction récupère les dépendances publiques verrouillées. Le conteneur Hermes lancé ensuite travaille hors ligne avec Python 3.12, uv, Node 24, pnpm et Chromium.

```sh
git archive HEAD agents/ecommerce-intelligence/Dockerfile pyproject.toml uv.lock \
  services/mission-engine/pyproject.toml services/task-engine/pyproject.toml \
  apps/dashboard/package.json apps/dashboard/pnpm-lock.yaml |
  docker build -t ai-factory-hermes-dev:py312 -f agents/ecommerce-intelligence/Dockerfile -
git bundle create /chemin/absolu/seed/ai-factory.bundle refs/heads/main
```

Préparer un répertoire `seed` et un répertoire dédié aux livrables dans le cache de documents du profil. Dans la configuration du profil, renseigner les chemins absolus pour les montages et la livraison de fichiers. Hermes v0.23.6 transmet les chaînes du tableau `docker_volumes` telles quelles à Docker.

```yaml
terminal:
  docker_volumes:
    - "/chemin/absolu/seed:/mnt/ai-factory:ro"
    - "/chemin/absolu/documents/ai-factory:/output:rw"
gateway:
  media_delivery_allow_dirs: ["/chemin/absolu/documents/ai-factory"]
```

Dans le conteneur, cloner le bundle avec `git clone --branch main /mnt/ai-factory/ai-factory.bundle /workspace/ai-factory`. À la racine du checkout, `uv run --locked --offline pytest` lance les tests Python. Dans `apps/dashboard`, installer les dépendances avec `pnpm install --offline --frozen-lockfile --store-dir /opt/ai-factory/pnpm-store`. Les fichiers écrits dans `/output` peuvent être joints à la conversation avec `MEDIA:/output/nom-du-fichier`, y compris un patch ou un bundle Git à examiner avant publication.

Le montage en lecture seule permet de cloner le dépôt de référence. Le checkout qui exécute le service OpenRouter, les secrets du profil, le registre budgétaire et le socket Docker restent hors des montages du conteneur. Le mode d’approbation manuel s’applique aux commandes que Hermes détecte comme dangereuses. Le code lancé dans le conteneur s’exécute avec les permissions du checkout de travail et du dossier de livrables. Appliquer la configuration en service, activer les routines et publier les changements depuis les commandes opérateur de Desktop, après revue. Les écritures dans les skills et la mémoire passent par `/skills pending` et `/memory pending`. [Sécurité Hermes](https://hermesagent.com/docs/user-guide/security) · [Artifacts Desktop](https://hermesagent.com/docs/user-guide/desktop#artifacts)

### Essai sur données fictives

Pour le test ci-dessous sur un lot fermé fictif, désactiver le toolset Web dans la conversation d’essai.

> /product-signal-qualification Qualifie au 11 décembre 2026 les observations fictives sur P01. Le registre de la boutique indique 140 unités effectivement vendues en novembre. Un outil de marché estime 200 à 350 ventes sur douze mois sans méthode publiée. La plateforme affiche 2 300 vues et 21 avis. Utilise uniquement ces observations. Indique les inconnues sur les ventes et la rentabilité.

Pour un essai strict ou une première mission réelle, utiliser le [protocole de validation](../../docs/poc/ecommerce-intelligence/README.md). Rechercher la date ou le titre de la mission dans l’historique pour demander une comparaison datée ou une rétrospective. Le profil garde les propositions dans le chat. La publication d’une compétence suit la validation humaine et le versionnement Git.

### Rapport Markdown

Chaque mission importante, y compris partielle ou bloquée, se clôt par un rapport Markdown lisible de Hermes. Le rapport indique les décisions, les preuves, le verdict du Challenger, les enseignements et les coûts constatés. Les observations et le verdict structuré restent accessibles par leurs références.

Archiver la réponse finale de Hermes dans `rapport.md` dans le dossier privé de la mission et vérifier son ouverture. Pour conserver également le fil, utiliser `/save md transcription.md redact` dans Bot Chat. Hermes Desktop ouvre un dialogue de sauvegarde. Pour une session existante en CLI, utiliser l’export Markdown natif avec l’identifiant de session. [Commande `/save`](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/reference/slash-commands.md) · [Export de sessions](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/sessions.md#export-sessions)

Les exécutions automatisées enregistrent le contenu de la réponse finale dans le fichier de mission et renvoient le chemin après vérification. Pour une exécution interactive en lecture seule, l’opérateur archive la réponse finale. L’export du fil constitue une transcription des échanges et peut accompagner le rapport autonome.

Pour une mise à jour ou un retour arrière, sélectionner le commit et la version du socle validés. Appliquer les changements au seul profil dédié, conserver ses sessions et ses paramètres locaux d’accès, puis vérifier les skills et le serveur MCP dans une nouvelle conversation. Le verrouillage d’une publication se vérifie par la révision Git de la distribution et les versions dans les en-têtes des skills.
