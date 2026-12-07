# Collecte de prix en Tunisie

Essai du 7 décembre 2026 avec AI Factory sous Python 3.12.16 et Hermes Agent v0.23.6, révision `a6d60eda2aa6`. Le scénario cherche des offres publiques de smartphones et d’accessoires en Tunisie. Il fournit des termes de recherche et laisse Hermes découvrir les URL. [Commande et paramètres](../../../services/mission-engine/README.md#mission-e-commerce-tunisienne)

Le premier essai via le modèle OpenRouter gratuit a reçu un HTTP 429 sur le quota journalier. Le scénario reproductible utilise quatre recherches natives Hermes via Firecrawl sans clé. La CLI a découvert 45 URL et 25 domaines candidats, tenté 12 sites et recueilli des produits sur six d’entre eux.

| Site | Produits | Promotions | Latence |
| --- | ---: | ---: | ---: |
| samsungtunisie.tn | 12 | 2 | 1,53 s |
| samsungshop.tn | 12 | 0 | 0,78 s |
| tunisianet.com.tn | 8 | 0 | 0,35 s |
| spacenet.tn | 12 | 1 | 1,29 s |
| graiet.tn | 10 | 0 | 0,81 s |
| ooredoo.tn | 12 | 5 | 1,60 s |
| **Total** | **66** | **8** | |

SpaceNet affichait par exemple 399,000 TND pour un Samsung Galaxy A07 4 Go / 64 Go, avec un ancien prix de 499,000 TND. Les deux valeurs sont présentes dans les preuves du rapport. Les résultats retenus portent surtout sur Samsung, en fonction de l’ordre des candidats et de la taille de l’échantillon. Les prix et promotions représentent l’affichage observé pendant cette exécution.

Mytek a refusé l’exploration de l’URL candidate contenant des paramètres. Cinq autres pages ont répondu sans données produit exploitables par les extracteurs actuels. La CLI a retourné le statut `partial` et le code 3. La suite hors réseau vérifie en plus la conservation des preuves JSON-LD d’une réponse tronquée, l’absence de prix quand une valeur est ambiguë et la conservation des sites terminés quand le délai global expire. [Règles Mytek](https://www.mytek.tn/robots.txt)

| Mesure | Valeur |
| --- | ---: |
| Durée totale | 20,33 s |
| Recherche Hermes | 17,44 s |
| Collecte HTTP et extraction | 2,89 s |
| Pic de collecte parallèle | 5 sites |
| Prix observés | 66 |
| Appels et tokens LLM | 0 |
| Coût LLM | 0,00 USD |
| Coût Firecrawl | Inconnu |

Le JSON et le HTML de cet essai portent l’identifiant `43a8a149-e279-4521-ac14-1db0d485d808` dans `mission-results/ecommerce-validation/` sur le poste de validation. Les 66 lignes du rapport HTML correspondent aux 66 produits du JSON. Le HTML s’ouvre localement avec les preuves intégrées.

## Vérification après séparation de l’acquisition

L’exécution de la mission avec le stockage d’artefacts a conservé 12 tentatives, dont 11 captures HTML et un refus `robots.txt`. Elle a produit 66 produits, 66 prix et huit promotions sur six sites. La durée était de 7,75 s et le résultat est resté `partial`. Les rapports et les captures sont dans `mission-results/artifact-validation/` sous l’identifiant `f52563e9-339a-4185-acd0-dda6a6f22504`.

La relecture a ouvert ce stockage avec les connexions réseau désactivées. Un consommateur a lu les titres des pages et l’extracteur e-commerce a reproduit les 66 lignes du JSON, avec le même prix, la même promotion et un lien de preuve vers chaque artefact. Un essai réel du scénario de recherche a reçu un HTTP 429 sur le quota quotidien OpenRouter. Les sorties de recherche avec sources partielles et dépassement du délai ont été vérifiées avec un double du runtime. [Contrat Artifact](../../../services/mission-engine/README.md#artefacts-et-retraitement)
