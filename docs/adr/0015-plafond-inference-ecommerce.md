# ADR 0015 — Contrôle d’admission d’inférence du profil E-commerce

## Contexte

Les essais précédents réservent les coûts OpenRouter avant l’appel dans un lanceur instrumenté. Bot Chat et cron utilisent des processus et des appels auxiliaires propres à Hermes. Dans la version installée, les hooks d’observation des appels auxiliaires laissent l’appel se poursuivre en cas d’erreur du hook. Les quotas OpenRouter sont utiles pour arrêter une clé épuisée. Le budget des requêtes en cours est un contrôle distinct, dépendant de l’éligibilité du compte. Il faut une seule borne d’admission couvrant les deux chemins. [Hooks Hermes v0.23.6](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/features/hooks.md) · [Limites et budget en cours](https://openrouter.ai/docs/api/reference/limits)

## Décision

Utiliser le fournisseur OpenAI-compatible natif de Hermes, avec un endpoint de boucle locale réservé au seul profil e-commerce. Cette frontière reprend la réservation préalable des essais avec les deux routes OpenRouter mesurées et un registre commun. Les prix et l’endpoint sont épinglés. Le contrôle accepte uniquement des échanges texte et des outils de fonction locaux, limite la sortie, vérifie le token local et refuse l’appel avant sa transmission si la réservation dépasse le plafond.

La réservation inclut toute la fenêtre du fournisseur plus deux fois l’allocation de sortie pour couvrir la génération et le raisonnement. Un reçu final unique réduit l’engagé au coût constaté. Un timeout, un reçu absent ou un reçu déjà comptabilisé conserve la réserve. Le registre est requis au démarrage et chaque mise à jour est persistée sous verrou. Le contrôle transmet les événements de la réponse sans maintenir d’historique de chat. [Transport](../../agents/ecommerce-intelligence/openrouter_endpoint.py) · [Lanceur d’essai antérieur](../poc/shared-expertise/execution/budget.py)

## Conséquences

Hermes garde le choix du modèle, la gestion des sessions, MCP, les revues, la délégation et le scheduler. L’adaptateur couvre la facturation d’inférence sur les routes autorisées. Les outils en réseau doivent rester à coût nul dans le pilote. La borne est attachée au registre, à la configuration et aux prix épinglés. Un changement de prix, de route ou de capacité doit déclencher une requalification. Le relevé du fournisseur sert au rapprochement, avec conservation des requêtes incertaines.

Le service est installé dans la racine isolée sur la boucle locale avec un secret d’accès distinct. Le premier registre prolonge le périmètre et le plafond de qualification existants de 5 USD. L’approbation du pilote à 10 USD doit précéder la création de son registre et de sa période d’exécution dédiés. Ce mode refuse les nouvelles admissions dès 8 USD engagés, applique la borne totale de 10 USD lors de chaque réservation et requiert une date de fin explicite. Les routines restent en pause avant cette approbation.
