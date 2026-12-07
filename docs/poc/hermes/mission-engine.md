# Validation du noyau par une recherche de concurrents tunisiens

Essais du 7 décembre 2026 sous Linux. AI Factory tourne sous Python 3.12.16 et le processus Hermes sous Python 3.14.9. Hermes Agent v0.23.6, révision `a6d60eda2aa6`, utilise le modèle OpenRouter `nvidia/nemotron-3-ultra-550b-a55b:free` servi par Nvidia et le backend Firecrawl sans clé. Le coût LLM estimé par Hermes est de 0,00 USD pour les essais ci-dessous. [Commandes de reproduction](../../../services/mission-engine/README.md#exécution)

## URL découvertes par Hermes

Le scénario standard ne fournit aucune URL. Le résultat JSON contient dix candidats issus de deux recherches, puis trois extractions dans un lot. Les trois URL demandées figurent dans les candidats.

| Page extraite | Ce que confirme l’extrait |
| --- | --- |
| Spring Next-Gen, page de services ERP | Offre d’intégration ERPNext et Odoo avec reprise des données et accompagnement. Le site indique Tunis. [Source](https://spring-next-gen.com/fr/services/erpnext) |
| Odoo, références clients en Tunisie | Liste de références clients. L’extrait a été tronqué. [Source](https://www.odoo.com/fr_FR/customers/country/tunisie-212) |
| Odoo, cas Your Team In Tunisia | Usage d’Odoo par une entreprise d’externalisation tunisienne. [Source](https://www.odoo.com/fr_FR/customers/your-team-in-tunisia-9736991) |

Le rapport conclut qu’un seul prestataire a pu être confirmé. Le statut `succeeded` qualifie la collecte et la production du rapport. La pertinence des sites sélectionnés a limité la comparaison.

## Référence indisponible

Le scénario d’échec ajoute `https://example.invalid/`. Lors d’un essai exploratoire, Hermes a omis la référence. Le moteur a signalé l’omission dans `issues`, conservé les trois extraits et enregistré le statut `partial`.

Avec une consigne explicite, Hermes a demandé quatre URL dans un même appel `web_extract`. Son contrôle d’accès réseau a refusé la référence de test. Le résultat `partial` contient l’erreur de cette URL, les trois extraits réussis issus de la recherche et le rapport. Le processus a retourné le code 3.

Les extraits permettent de comparer l’offre d’Expert IT 370, de Fogits International et de Shazler IT. Le rapport utilise des références numérotées générées par le modèle, tandis que le fichier JSON conserve les URL exactes des extraits. Les données disponibles restent trop limitées pour comparer les tarifs et les délais. [Expert IT 370](https://expertit370.com/marques/odoo/) · [Fogits International](https://www.odoo.com/fr_FR/partners/fogits-international-sarl-971499) · [Shazler IT](https://www.odoo.com/partners/shazler-it-5967421)

## Mesures

| Scénario | Statut | Durée | Appels LLM | Tokens entrée / sortie / raisonnement | Sources exploitables / échouées / tronquées |
| --- | --- | ---: | ---: | ---: | ---: |
| Découverte autonome | `succeeded` | 94,55 s | 4 | 14 403 / 1 792 / 600 | 3 / 0 / 2 |
| Référence omise par le modèle | `partial` | 97,42 s | 4 | 14 819 / 1 417 / 446 | 3 / 0 / 3 |
| Référence refusée dans un lot mixte | `partial` | 70,69 s | 3 | 11 140 / 1 142 / 350 | 3 / 1 / 3 |

La suite hors réseau reproduit un lot avec deux extractions réussies et une erreur d’outil, ainsi qu’un délai mural dépassé après la collecte. La tenue dans la durée et les pannes côté fournisseur restent à mesurer. Les fichiers d’exécution réels se trouvent dans `mission-results/validation/` sur le poste de validation. [Tests du moteur](../../../services/mission-engine/tests/)
