# Pilote Hermes E-commerce & Marketing Intelligence · 7 jours

**Proposition à approuver. Les quatre routines sont installées en pause.** Le périmètre initial couvre le cycle et les accessoires en France. J1 est le premier jour choisi après accord et qualification des accès et de la borne de coût. Horaires de Paris. Les missions se limitent à la recherche et aux simulations privées. Une commande, un contact fournisseur, une diffusion de contenu ou une dépense publicitaire requièrent un accord distinct.

## Routines dans Hermes Desktop

Dans l’instance dédiée, ouvrir **Bots → Ecommerce Intelligence → Bot Chat**, puis **Routines** pour consulter les quatre définitions. Chaque routine s’exécute dans le profil Hermes et livre son rapport en Markdown local avec la date, les décisions, les preuves, la couverture, les inconnues, les enseignements et les coûts mesurables. Conserver les reçus du fournisseur avec le rapport avant d’annoncer un coût consolidé.

| Heure, J1 à J7 | Routine | Résultat et conditions métier |
| --- | --- | --- |
| 08 h 40 | Veille de la demande | Distinguer ventes observées, intérêt, production et offre. Décrire le pays, la fenêtre et la série ou le témoin. Une nouvelle entrée RSS déclenche une piste, une répétition doit apporter une preuve ou être écartée. |
| 11 h 15 | Produits émergents et avis | Comparer des périodes et chercher une corroboration indépendante sur le même produit. Échantillonner des avis originaux, décrire les thèmes, les contre-exemples et le biais du corpus. Classer séparément les catégories déjà établies. |
| 14 h 15 | Publicités concurrentes | Vérifier les IDs d’origine, les annonceurs, la catégorie, les dates, le pays et la couverture de pagination. Comparer les angles, offres et appels à l’action accessibles. Distinguer métadonnées et visuels inspectés. |
| 17 h 30 | Expertise et apprentissage | Lire les rapports des routines précédentes. Acquérir une méthode sourcée, l’appliquer, chercher un contre-exemple et documenter le résultat. Soumettre une modification de skill ou une note avec un protocole de rejeu si l’écart le justifie. |

Chaque routine garde son rapport précédent via la continuité Hermes. Les suivantes reçoivent également le dernier rapport des routines amont, avec vérification de leur date. Les définitions prévoient sept exécutions au plus, sans rattrapage. En cas d’arrêt, une occurrence perdue reste une donnée manquante. À J7, mettre toutes les routines en pause après le dernier créneau et fermer la clé dédiée. Une interruption peut repousser l’épuisement du compteur au-delà de J7. [Routines Hermes](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/features/cron.md)

Le profil conserve ses sessions et ses observations dans une racine Hermes séparée. Dans Bot Chat, une session ultérieure peut retrouver les preuves par date, titre ou ID via l’historique. Une note vérifiée peut être soumise à la mémoire native, puis relue avec `/memory pending` et approuvée avec `/memory approve <id>`. Le profil garde cette approbation active. Les propositions de skills restent en brouillon. Une validation humaine sur le benchmark suit le Challenger avant leur intégration versionnée. [Mémoire Hermes](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/features/memory.md) · [Distributions Hermes](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/profile-distributions.md)

## J1 à J7 et validation de l’expertise

1. **J1 — Référence.** Figer au moins 12 observations originales et annotées couvrant la demande, les annonces et les avis. Inclure des contre-exemples, doublons et sources hors périmètre. Faire travailler le profil sans corrigé. Enregistrer durée, couverture, précision, corrections humaines et dépenses. Les annonces de running et les avis de textile du lot du 11 décembre constituent des exemples d’exclusion pour le cycle.
2. **J2 à J3 — Acquisition et application.** Faire rechercher à Hermes ses sources et tester les méthodes sur le périmètre. Documenter les premières preuves directes et les refus. Une hausse sans base de comparaison, une fiche fournisseur ou une simple popularité ne justifient pas un classement « émergent ».
3. **J4 — Critique.** Faire relire les originaux par un Challenger Hermes en session fraîche. Lui demander d’éprouver la pertinence, la temporalité, l’indépendance des sources et les rapprochements. Hermes propose une correction reliée à l’échec constaté. Faire approuver le brouillon avant toute mise à disposition dans le profil pilote.
4. **J5 à J6 — Rejeu.** Comparer la version actuelle et le brouillon approuvé sur le lot fixe puis sur un lot inédit réservé. Garder les références annotées hors des briefs. Ouvrir une nouvelle session, retrouver les faits et dates d’un rapport antérieur puis appliquer la méthode retenue à un cas neuf.
5. **J7 — Décision.** Exporter un bilan Markdown avec scores avant/après, erreurs, coût réel, verdict frais du Challenger et décision humaine approbation/rejet. Préparer un dossier de pré-lancement uniquement si une référence satisfait les seuils de demande et que fournisseur, coûts et prix du scénario sont documentés. Une piste sans éléments suffisants reste au stade de recherche.

| Indicateur | Mesure proposée |
| --- | --- |
| Qualité des preuves | Au moins 90 % de constats retenus exacts et 80 % des constats pertinents du lot retrouvés. Donner les dénominateurs. Une source inaccessible compte dans la couverture. Une conclusion grave de lancement non étayée ou une fausse attribution bloque la promotion. |
| Produit émergent | Au moins deux signaux datés issus de sources indépendantes sur le même produit ou sous-segment, dont une preuve directe ou un proxy d’intention explicitement qualifié. Exiger une comparaison temporelle et tester une explication concurrente. La preuve d’offre est enregistrée séparément. |
| Publicités et avis | Pour chaque annonce retenue, origine, ID, date et pertinence vérifiés. Pour chaque lot d’avis, marché, fenêtre, provenance et taille renseignés, ou indiqués inconnus. Une source hors catégorie peut servir de témoin, avec score de couverture métier nul. |
| Progression et persistance | Au moins une méthode transférée à un cas neuf et deux faits datés récupérés avec leur origine dans une nouvelle session. Viser +10 points sur l’indicateur de qualité le plus faible à J1 ou −25 % de corrections si les seuils étaient déjà atteints, sans recul de précision. |
| Livrables | Un Markdown ouvert et vérifié par exécution, y compris partielle. Lier les preuves et distinguer l’autocritique, le verdict du Challenger et la décision humaine. |

## Budget maximal proposé · 10 USD

| Poste | Plafond |
| --- | ---: |
| 28 exécutions courantes, cible de 0,20 USD en moyenne, route DeepSeek épinglée | 5,60 USD |
| Bot Chat, qualification et référence J1 | 1,20 USD |
| Rejeux et revues indépendantes J4/J7, route Gemini si qualifiée | 1,20 USD |
| Réserve pour écarts et requêtes déjà parties | 2,00 USD |
| Outils facturés, abonnements et actions externes | 0,00 USD |
| **Maximum du pilote** | **10,00 USD** |

Utiliser les sources publiques autorisées et uniquement une formule d’outil gratuite confirmée avant activation. Vérifier la disponibilité, les quotas et les tarifs de chaque route en début de pilote. Tenir un registre rapproché des reçus et réserver les appels en cours. Au seuil de 8 USD, suspendre toute nouvelle admission. La réserve de 2 USD couvre uniquement les requêtes déjà admises et doit être supérieure à leur coût maximal cumulé. La campagne antérieure est comptabilisée séparément. [Gestion d’une clé OpenRouter](https://learn.openrouter.ai/courses/first-request/create-an-api-key)

**Garde-fou avant activation.** Une limite OpenRouter contrôle les crédits de la clé, avec un risque de dépassement par les requêtes déjà admises. Les limites Hermes de tours, reprises et temps ne sont pas un plafond monétaire. Avant de reprendre les routines, vérifier l’application d’une clé dédiée sans renouvellement, d’un arrêt à 8 USD et d’une borne de 2 USD pour tous les appels simultanés (y compris les appels auxiliaires et manuels), ou réutiliser un contrôle d’admission exhaustif qui réserve le pire coût avant chaque appel. Tant que la borne n’est pas démontrée depuis Desktop et le scheduler natif, les quatre routines payantes restent en pause. [Limites OpenRouter](https://openrouter.ai/docs/api/reference/limits)

Les rapports de routine sont accessibles dans **Routines → historique d’exécution** et dans `cron/output/<id>/<horodatage>.md` du profil. Les missions manuelles suivent la [procédure d’archivage](../../../agents/ecommerce-intelligence/README.md#rapport-markdown). Une revue d’activation confirme aussi des lectures originales de demande et d’avis actuels depuis le profil. Snap fournit des métadonnées publiques, et l’observation des visuels dépend de l’accès autorisé au support.

## Préparation de l’activation

La qualification a exécuté les quatre routines manuellement dans un profil distinct et a relu les résultats dans Hermes. Les fiches marchandes et les avis ont fourni des pistes sur les sacoches de vélo avec des dates de publication difficiles à établir. Le sous-lot publicitaire reste sans original de la catégorie après une limitation de débit et une relance à résultat vide. À J1, relever la couverture réelle de ces deux canaux. Suspendre la routine concernée si le refus d’accès persiste et garder son rapport partiel. [Protocole des sources](competences-et-sources.md)

Après accord, initialiser un registre séparé pour le pilote et protéger le même endpoint local avec la clé et le plafond approuvés. Le paramètre `--ends-at` du service à 10 USD fixe la fin explicite de la fenêtre, au début de J8 en heure de Paris. Vérifier la connexion et les routes dans Bot Chat. Reprendre ensuite les routines explicitement, dans la fenêtre validée. La date de fin du garde-fou borne aussi un retard du compteur natif. [Contrôle d’admission](../../adr/0015-plafond-inference-ecommerce.md)

**Validation demandée.** Accord sur sept jours consécutifs, le périmètre France cycle et accessoires, le plafond cumulé de 10 USD et ces critères d’arrêt. La qualification de la borne et des accès reste une condition d’activation.
