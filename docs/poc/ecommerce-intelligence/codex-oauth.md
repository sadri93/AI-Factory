# Qualification de Codex OAuth pour Hermes E-commerce

Le fournisseur natif `openai-codex` de Hermes v0.23.6 (`a6d60eda2aa6`) utilise la connexion ChatGPT et le transport Responses vers `chatgpt.com`. L’essai part de la distribution E-commerce 0.4.0 installée dans une racine Hermes dédiée. La connexion OAuth par navigateur place l’identifiant dans le magasin Hermes du profil. L’adoption de connexions externes est désactivée et `CODEX_HOME` pointe vers un répertoire vide, pour isoler la connexion du client Codex déjà installé. Le pilote et les autres profils restent en dehors de l’essai. [Fournisseurs Hermes](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/integrations/providers.md) · [Authentification OpenAI](https://learn.chatgpt.com/docs/auth)

## Routes et budgets

| Usage | Route | Contrôle d’admission |
| --- | --- | --- |
| Missions courantes, routines et Workers | DeepSeek via `custom:ecommerce-budget` et OpenRouter | Réservation préalable et registre partagé. |
| Revue Challenger | Gemini via le même fournisseur | Même registre et route épinglée. |
| Modèles gratuits existants | Profils et configurations qui les servent déjà | Limites du fournisseur et contrôles applicables à ces profils. Le catalogue du fournisseur E-commerce contient deux routes tarifées. |
| Synthèse complexe ou arbitrage ponctuel | `openai-codex` à la demande, après qualification | Contrôles d’usage du compte ChatGPT à vérifier sur la connexion effective. Les requêtes directes sortent du périmètre du registre OpenRouter. |

La voie à qualifier dans une conversation neuve est `/model <modèle> --provider openai-codex --once`. La restauration après le tour est prévue par Hermes. Le sélecteur Desktop mémorise son choix sur l’appareil et peut le reporter aux chats suivants. Une bascule explicite à un tour évite cet effet ainsi que l’envoi de l’historique d’une mission précédente lors de l’essai. Garder la délégation, la revue et les routines sur les routes actuelles. Vérifier également les appels auxiliaires, dont certaines routes automatiques peuvent suivre le modèle principal. [Configuration des modèles Hermes](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/configuring-models.md) · [Comportement du sélecteur Desktop](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/desktop.md) · [Contrôle d’inférence E-commerce](../../adr/0015-plafond-inference-ecommerce.md)

Le fallback Hermes répond aux erreurs d’une route. Une chaîne OpenRouter vers Codex pourrait donc utiliser le quota de l’abonnement pour une tâche courante. L’activation envisagée est manuelle, avec la chaîne vide actuelle. L’ajout d’un modèle gratuit au catalogue `ecommerce-budget` constituerait un changement distinct des routes autorisées. [Fallback natif](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/features/fallback-providers.md) · [Catalogue E-commerce](../../../agents/ecommerce-intelligence/openrouter_endpoint.py)

## Mesure et décision

1. Relever les fenêtres, leurs échéances et le solde exposés par `hermes -p ecommerce-intelligence usage --provider openai-codex --json` dans la racine d’essai. Rapprocher ces données de la page d’usage du compte choisi. La connexion directe de cette version utilise le flux OAuth Codex. L’application et les limites visibles dans ChatGPT doivent être vérifiées sur cette connexion avant de compter sur un plafond d’application.
2. Autoriser un seul tour de synthèse sur des données fictives, dans la racine d’essai, avec du quota inclus disponible et les crédits et achats automatiques désactivés pour l’essai. Désactiver les outils, la délégation et les tâches de fond pour ce tour. Relever la route, le modèle, la session, le nombre d’appels, les tokens et la durée. Comparer les classifications et les calculs à une référence établie indépendamment par Codex.
3. Relire les compteurs après le tour en vérifiant que les fenêtres ont les mêmes échéances. Une granularité trop grossière, une mise à jour différée ou une activité concurrente peuvent rendre le delta indéterminé. Les tokens et l’estimation de coût de Hermes décrivent l’appel. Le solde et l’activité du compte établissent le débit. Un solde stable lors d’un essai sur forfait laisse le débit sur crédits à qualifier.
4. Mesurer un débit sur crédits uniquement après autorisation explicite, si la bascule est observable sur le compte et si un plafond compatible est vérifiable. Attendre la situation de quota prévue pour ce test, sans consommer artificiellement le forfait. Si les conditions manquent, garder les crédits désactivés et consigner la limite.
5. Avant une activation permanente, vérifier dans un Bot Chat isolé le retour à DeepSeek, la route des tâches auxiliaires et la conservation des réglages, skills, mémoire, sessions et routines. Laisser la production sur le fournisseur actuel tant que les contrôles du compte et cette vérification restent ouverts.

[Suivi d’usage dans Hermes](https://github.com/NousResearch/hermes-agent/blob/a6d60eda2aa6/hermes_cli/subcommands/usage.py) · [Usage et limites des applications ChatGPT](https://help.openai.com/en/articles/20001542-using-your-chatgpt-plan-in-other-apps-and-sites) · [Limites et usage Codex](https://chatgpt.com/codex/pricing/)

## Vérifications initiales

La CLI a installé la distribution isolée et listé neuf skills actives et quatre routines en pause. Le relevé `usage` avant connexion a renvoyé un refus explicite faute d’identifiant pour `openai-codex`. La configuration E-commerce en service désigne `custom:ecommerce-budget`. Les contrôles Python du dépôt et le test facultatif du runtime Hermes avec un fournisseur de test ont réussi. L’essai réseau et la mesure de consommation sont consignés séparément dès qu’un compte est connecté à la racine d’essai.
