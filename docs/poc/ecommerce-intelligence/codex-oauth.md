# Qualification de Codex OAuth pour Hermes E-commerce

Le fournisseur natif `openai-codex` de Hermes v0.23.6 (`a6d60eda2aa6`) utilise la connexion ChatGPT et le transport Responses vers `chatgpt.com`. L’essai part de la distribution E-commerce 0.4.0 installée dans une racine Hermes dédiée. La connexion OAuth place l’identifiant dans le magasin Hermes du profil. L’adoption de connexions externes est désactivée et `CODEX_HOME` pointe vers un répertoire vide, pour isoler la connexion du client Codex déjà installé. Le pilote et les autres profils restent en dehors de l’essai. [Fournisseurs Hermes](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/integrations/providers.md) · [Authentification OpenAI](https://learn.chatgpt.com/docs/auth)

## Routes et budgets

| Usage | Route | Contrôle d’admission |
| --- | --- | --- |
| Missions courantes, routines et Workers | DeepSeek via `custom:ecommerce-budget` et OpenRouter | Réservation préalable et registre partagé. |
| Revue Challenger | Gemini via le même fournisseur | Même registre et route épinglée. |
| Modèles gratuits existants | Profils et configurations qui les servent déjà | Limites du fournisseur et contrôles applicables à ces profils. Le catalogue du fournisseur E-commerce contient deux routes tarifées. |
| Synthèse complexe ou arbitrage ponctuel | `openai-codex` à la demande, après qualification | Contrôles d’usage du compte ChatGPT à vérifier sur la connexion effective. Les requêtes directes sortent du périmètre du registre OpenRouter. |

La voie à qualifier dans Bot Chat est `/model <modèle> --provider openai-codex --once`. La restauration après le tour est prévue par Hermes. Le sélecteur Desktop mémorise son choix sur l’appareil et peut le reporter aux chats suivants. Commencer l’essai dans une conversation neuve pour limiter le contexte transmis. Garder la délégation, la revue et les routines sur les routes actuelles. Vérifier également les appels auxiliaires, dont certaines routes automatiques peuvent suivre le modèle principal. [Configuration des modèles Hermes](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/configuring-models.md) · [Comportement du sélecteur Desktop](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/desktop.md) · [Contrôle d’inférence E-commerce](../../adr/0015-plafond-inference-ecommerce.md)

Le fallback Hermes répond aux erreurs d’une route. Une chaîne OpenRouter vers Codex pourrait donc utiliser le quota de l’abonnement pour une tâche courante. L’activation envisagée est manuelle, avec la chaîne vide actuelle. L’ajout d’un modèle gratuit au catalogue `ecommerce-budget` constituerait un changement distinct des routes autorisées. [Fallback natif](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/features/fallback-providers.md) · [Catalogue E-commerce](../../../agents/ecommerce-intelligence/openrouter_endpoint.py)

## Mesure et décision

1. Relever les fenêtres, leurs échéances et le solde exposés par `hermes -p ecommerce-intelligence usage --provider openai-codex --json` dans la racine d’essai. Rapprocher ces données de la page d’usage du compte choisi. La connexion directe de cette version utilise le flux OAuth Codex. L’application et les limites visibles dans ChatGPT doivent être vérifiées sur cette connexion avant de compter sur un plafond d’application.
2. Autoriser un seul tour de synthèse sur des données fictives, dans la racine d’essai, avec du quota inclus disponible et les crédits et achats automatiques désactivés pour l’essai. Désactiver les outils, la délégation et les tâches de fond pour ce tour. Relever la route, le modèle, la session, le nombre d’appels, les tokens et la durée. Comparer les classifications et les calculs à une référence établie indépendamment par Codex.
3. Relire les compteurs après le tour en vérifiant que les fenêtres ont les mêmes échéances. Une granularité trop grossière, une mise à jour différée ou une activité concurrente peuvent rendre le delta indéterminé. Les tokens et l’estimation de coût de Hermes décrivent l’appel. Le solde et l’activité du compte établissent le débit. Un solde stable lors d’un essai sur forfait laisse le débit sur crédits à qualifier.
4. Mesurer un débit sur crédits uniquement après autorisation explicite, si la bascule est observable sur le compte et si un plafond compatible est vérifiable. Attendre la situation de quota prévue pour ce test, sans consommer artificiellement le forfait. Si les conditions manquent, garder les crédits désactivés et consigner la limite.
5. Avant d’utiliser Codex comme route par défaut ou dans les routines, vérifier dans un Bot Chat isolé le retour à DeepSeek, la route des tâches auxiliaires et la conservation des réglages, skills, mémoire, sessions et routines. Garder DeepSeek comme route par défaut et réserver Codex à la sélection manuelle pendant cette qualification.

[Suivi d’usage dans Hermes](https://github.com/NousResearch/hermes-agent/blob/a6d60eda2aa6/hermes_cli/subcommands/usage.py) · [Usage et limites des applications ChatGPT](https://help.openai.com/en/articles/20001542-using-your-chatgpt-plan-in-other-apps-and-sites) · [Limites et usage Codex](https://chatgpt.com/codex/pricing/)

## Résultats du 14 décembre 2026

La CLI a installé la distribution isolée et listé neuf skills actives et quatre routines en pause. Le retour OAuth du navigateur a expiré. Le code appareil a ensuite enregistré l’identifiant dans le seul profil d’essai. Le relevé de quota authentifié a réussi. Le profil en service désignait toujours `custom:ecommerce-budget` après l’essai.

Hermes a produit un rapport Markdown en 19 secondes sur un lot fictif fourni par Codex. L’appel `gpt-6-sol` via `openai-codex` a consommé 1 089 tokens d’entrée et 372 de sortie, avec un seul appel enregistré et zéro appel auxiliaire. La revue Codex a retrouvé les quatre identifiants de preuve, les observations de volume et les trois contributions unitaires attendues avant et après acquisition. Le rapport, l’identifiant de session et les relevés restent dans la racine privée de qualification.

La part utilisée de la fenêtre de session a augmenté d’un point au premier relevé et de deux points au relevé différé. La fenêtre hebdomadaire est restée stable à la précision affichée et les deux échéances sont restées identiques. Les compteurs sont agrégés au niveau du compte, ce qui empêche d’attribuer un delta exact à ce seul tour. Le relevé différé du fournisseur indique `has_credits: false` et un solde nul pour cette connexion. Le statut `included` enregistré par Hermes décrit la route d’abonnement. La mesure d’un débit sur crédits reste bloquée pour ce compte.

La CLI est qualifiée pour un tour de synthèse sur quota inclus. Le retour à la route habituelle après un tour dans Bot Chat et les contrôles d’admission propres à Codex restent ouverts. Les contrôles Python du dépôt et le test facultatif du runtime Hermes avec un fournisseur de test ont réussi.

## Sélecteur de modèles dans Hermes Desktop

Dans **Bots → AI Factory**, **AI Factory** désigne aussi le bot du profil par défaut de la passerelle dédiée, configuré sur Qwen local. **Ecommerce Intelligence** est le profil métier. Avant la connexion, son catalogue en service renvoyait les deux modèles de `ecommerce-budget` et DeepSeek comme modèle par défaut. La passerelle **This Device** dispose d’un autre magasin d’authentification, ce qui explique la présence de Codex dans ses bots.

Dans la passerelle isolée de qualification, l’API du sélecteur a renvoyé le fournisseur `openai-codex` et `gpt-6-sol` après connexion du profil E-commerce. Elle a aussi conservé les deux modèles de `ecommerce-budget` et DeepSeek comme modèle par défaut. La lecture du catalogue a exercé la disponibilité du modèle sans lancer d’inférence. [Sélecteur et portée des comptes dans Desktop](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/desktop.md)

Après accord et validation du code appareil, le bot **Ecommerce Intelligence** en service a reçu une connexion distincte dans son magasin OAuth. L’adoption de connexions externes est désactivée sur ce profil. L’API du sélecteur a confirmé la présence de `gpt-6-sol` et des deux modèles `ecommerce-budget`, avec DeepSeek par défaut. La même API sur le bot **AI Factory** a conservé son catalogue Qwen. La commande `usage` a lu les fenêtres de quota du compte connecté. La vérification a utilisé le catalogue et les compteurs uniquement. Les appels Codex sélectionnés manuellement relèvent des limites OpenAI et les routes OpenRouter restent sous le contrôle d’admission existant.
