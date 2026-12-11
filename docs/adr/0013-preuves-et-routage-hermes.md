# ADR 0013 — Vérifier les preuves et sélectionner les routes dans Hermes

## Contexte

Les essais réels ont reproduit une perte de portée avec le plafond de quatre observations par Worker. Le schéma natif contrôle la réponse de chaque enfant. Il ne couvre pas la transmission jusqu’au rapport ni la vérification d’un extrait contre une source originale. Le même benchmark montre des différences mesurables entre qualification économique, recherche et revue indépendante. [Mesures](../poc/shared-expertise/execution/README.md)

## Décision

Utiliser des paquets bornés avec identifiant stable et conserver leur état de couverture. Les missions soumises à revue vérifient le plan, tous les paquets, les originaux disponibles et chaque verdict. Exposer le contrôle Pydantic existant à Hermes au moyen de l’adaptateur stdio MCP. Sa seule opération calcule un verdict à partir du bundle fourni. Les sessions, la délégation et les acquisitions continuent de relever de Hermes.

Épingler une route par modèle dans `provider_routing.models`. Dans le profil dédié, Gemini est la route de recherche. DeepSeek sert aux lots simples sélectionnés et aux Workers. `auxiliary.review` permet au bot économique de lancer une revue Gemini avec la commande native. Évaluer les routes par rôle supplémentaires de `advanced-delegation` si la revue native et le routage actuel révèlent un écart. `model_map` expose des routes configurées aux enfants et peut modifier la configuration du profil. La fonctionnalité `profile_routes` pourrait leur donner accès aux identifiants, skills et règles d’exécution d’autres profils. Le plugin officiel reste à qualifier à périmètre et coûts explicites avant installation.

Conserver l’expérience avec le rapport dans Bot Chat après les missions importantes. Les propositions documentent l’écart, les preuves, la route et un benchmark de rejeu. Les compétences, routes et changements de production suivent la validation humaine et le versionnement Git, avec un déploiement explicite. Curator et la mutation automatisée des skills restent désactivés dans le profil Sales.

## Conséquences

Le vérificateur peut refuser un rapport même lorsque le schéma Hermes a accepté les réponses des enfants. L’opérateur doit conserver les résultats d’outils, le plan initial et les captures ou textes autorisés pour rejouer la validation. Le contrôle strict vérifie le lien entre preuve et verdict fourni. L’indépendance du verdict et l’origine des paquets se vérifient dans les traces Hermes. Les budgets du benchmark s’appliquent aux essais instrumentés. Les sessions de chat utilisent les limites de tours, de temps, de recherches et de délégation du profil.

Le profil dédié peut hériter d’un identifiant OpenRouter partagé. La disponibilité du fournisseur et le statut du pool local s’apprécient séparément. Une temporisation peut empêcher un essai du profil courant alors que les mêmes routes répondent dans un profil d’expérimentation isolé.
