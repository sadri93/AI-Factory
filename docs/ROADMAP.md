# Feuille de route

Les étapes partent d'un usage local par un freelance senior React, TypeScript et Node.js. Chaque passage dépend des résultats observés sur les sources autorisées. [Vision](VISION.md) · [Architecture](architecture/README.md)

| Étape | Incrément | Critère de passage |
| --- | --- | --- |
| **0. Cadrage du dépôt** | Retirer les squelettes sans consommateur actif, isoler la référence e-commerce, geler Mission Engine et Task Engine et identifier les capacités natives. | CI, dashboard et relecture historique vérifiés. [ADR 0010](adr/0010-premier-cas-usage-commercial.md) |
| **1. POC mono-agent** | Rechercher manuellement des missions et des signaux sur un petit ensemble de sources publiques autorisées. Vérifier les preuves et les doublons, distinguer client final et intermédiaire et qualifier selon le profil et le TJM. | Un rapport local vérifiable, un lot annoté et des mesures de qualité, coût et délai. Les quotas, refus et données inconnues sont visibles. [Protocole](poc/sales-intelligence/README.md) |
| **2. Historique d'opportunités** | Partir des résultats du POC pour définir l'identité d'une opportunité, ses sources, ses observations datées et son état. Évaluer un stockage existant et la réutilisation du contrat d'artefacts. | Réimporter un même rapport sans doublon et enregistrer une mise à jour sans perdre la preuve précédente. Consulter et supprimer une observation au besoin. |
| **3. Stratégie et brouillons** | Identifier les rôles professionnels pertinents avec des sources autorisées. Préparer un angle de prise de contact et des brouillons fondés sur des faits validés. | L'utilisateur peut vérifier puis accepter ou rejeter chaque proposition localement. Le traitement des données professionnelles a un périmètre et une rétention définis. |
| **4. Veille planifiée** | Essayer le cron Hermes avec sortie locale, budgets explicites et historique des passages. Observer les nouvelles opportunités, les changements et les retraits. | Démontrer la reprise après interruption, les effets d'une relance, le respect des quotas et l'absence de livraison externe. Mesurer la qualité, les tokens, les coûts disponibles et les délais par passage. |
| **5. Comparaison multi-agents** | Comparer le mono-agent avec la délégation native sur un même lot de preuves annotées, à périmètre de sources et budgets comparables. Évaluer Kanban uniquement si des tâches doivent être reprises entre sessions. | Comparer précision, couverture du lot, doublons, preuves valides, latence, coût et temps de revue. Adopter la délégation seulement si le bénéfice mesuré justifie la complexité. |
| **6. Réutilisation métier** | Configurer un deuxième secteur en changeant les critères, les sources et les skills métier. | Vérifier les mêmes invariants de provenance, qualité, coût et validation humaine sur le nouveau secteur. |

Le suivi des jalons livrés et des limites observées est tenu dans le [journal d'avancement](PROGRESS.md).

## Capitalisation de l’expertise

La comparaison avancée a été réalisée sur un lot fermé et un périmètre web borné. Avant adoption quotidienne, expérimenter un reviewer indépendant, le contrôle des transmissions des enfants, la conservation des preuves, le routage économique avec escalade et la validation déterministe. Renforcer les métriques et les tests du scoreur, puis comparer les résultats et les coûts avec des sources autorisées. Les capacités démontrées, hypothèses et manques sont détaillés dans la [capitalisation du benchmark](research/capitalisation-sales-intelligence.md).
