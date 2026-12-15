# ADR 0015 — Contrôle d’admission d’inférence du profil E-commerce

## Contexte

Les essais précédents réservent les coûts OpenRouter avant l’appel dans un lanceur instrumenté. Bot Chat et cron utilisent des processus et des appels auxiliaires propres à Hermes. Dans la version installée, les hooks d’observation des appels auxiliaires laissent l’appel se poursuivre en cas d’erreur du hook. Les quotas OpenRouter sont utiles pour arrêter une clé épuisée. Le budget des requêtes en cours est un contrôle distinct, dépendant de l’éligibilité du compte. Il faut une seule borne d’admission couvrant les deux chemins. [Hooks Hermes v0.23.6](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/features/hooks.md) · [Limites et budget en cours](https://openrouter.ai/docs/api/reference/limits)

## Décision

Utiliser le fournisseur OpenAI-compatible natif de Hermes, avec un endpoint de boucle locale réservé au seul profil e-commerce. Cette frontière reprend la réservation préalable des essais avec les deux routes OpenRouter mesurées et un registre commun. Les prix et l’endpoint sont épinglés. Le contrôle accepte uniquement des échanges texte et des outils de fonction locaux, limite la sortie, vérifie le token local et refuse l’appel avant sa transmission si la réservation dépasse le plafond.

La réservation inclut toute la fenêtre du fournisseur plus deux fois l’allocation de sortie pour couvrir la génération et le raisonnement. Un reçu final unique réduit l’engagé au coût constaté. Un timeout, un reçu absent ou un reçu déjà comptabilisé conserve la réserve. Le registre est requis au démarrage et chaque mise à jour est persistée sous verrou. Le contrôle transmet les événements de la réponse sans maintenir d’historique de chat. [Transport](../../agents/ecommerce-intelligence/openrouter_endpoint.py) · [Lanceur d’essai antérieur](../poc/shared-expertise/execution/budget.py)

## Conséquences

Hermes garde le choix du modèle, la gestion des sessions, MCP, les revues, la délégation et le scheduler. L’adaptateur couvre la facturation d’inférence sur les routes autorisées. Les outils en réseau doivent rester à coût nul dans le pilote. La borne est attachée au registre, à la configuration et aux prix épinglés. Un changement de prix, de route ou de capacité doit déclencher une requalification. Le relevé du fournisseur sert au rapprochement, avec conservation des requêtes incertaines.

Le service est installé dans la racine isolée sur la boucle locale avec un secret d’accès distinct. Le premier registre prolonge le périmètre et le plafond de qualification existants de 5 USD. L’approbation du pilote à 10 USD doit précéder la création de son registre et de sa période d’exécution dédiés. Ce mode refuse les nouvelles admissions dès 8 USD engagés, applique la borne totale de 10 USD lors de chaque réservation et requiert une date de fin explicite. Les routines restent en pause avant cette approbation.

## Basculement Codex vers OpenRouter

Le 14 décembre 2026, la session Desktop principale a atteint le quota de GPT-6.2 Sol via Codex (HTTP 429, réinitialisation à 19:17). Le mécanisme natif `fallback_providers` de Hermes v0.23.6 remplace une réponse perdue. Le choix s’appuie sur les mesures de [modeles.md](../poc/shared-expertise/modeles.md). Gemini 3.8 Flash obtient 5/5 sur le web borné après revue contre 3/5 pour DeepSeek V4.1 Flash. Il couvre aussi un contexte de 1 048 576 jetons, alors que les conversations Codex dépassent 390 000 jetons. Son surcoût reste de l’ordre de quelques centièmes de dollar par tâche. DeepSeek reste la route des sous-agents et des tâches courantes. Aucun modèle gratuit n’est retenu, car leurs essais ont renvoyé HTTP 429.

Le repli utilise le même fournisseur nommé que les autres routes, donc le même registre et le même plafond. Le plafond de 3 USD s’applique à un registre de continuation copié du registre scellé de la qualification du 14 décembre, pour conserver son empreinte SHA-256. Le contrôle OpenRouter ajoutait des espaces de maintien devant les réponses non streamées. `settle` ignorait alors le reçu et conservait la réservation complète, soit 0,82 USD pour Gemini. Le correctif accepte ce remplissage.

La distribution 0.4.2 fait de GPT-6.2 Sol la route par défaut du profil et retire les épinglages des quatre routines. Les Workers et le Challenger héritent de la route active et du repli du Manager. Le paramètre `auxiliary.review.provider: auto` laisse la commande native `/review` utiliser cette délégation. L’effort `low` est commun aux deux routes. Hermes v0.23.6 résout l’effort du secours à la bascule, mais son instantané initial omet l’effort à restaurer après le retour. Le contrôle d’admission conserve le registre de continuation et la borne commune de 3 USD sur les appels OpenRouter. [Configuration du profil](../../agents/ecommerce-intelligence/config.yaml)

