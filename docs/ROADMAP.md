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

La bibliothèque 1.1 qualifie les transmissions Hermes avec des LLM réels, un contrôle strict et un essai complet avec le client Desktop isolé. Un passage autonome borné lit deux flux publics. Le prochain passage compare recherche autonome, extraction à partir d’ancres et qualification guidée sur un lot web annoté incluant les pages de détail. Mesurer les omissions, les erreurs, le coût et la latence par rôle. L’activation d’une nouvelle route et la promotion des propositions automatisées passent par la validation humaine. [Exécution réelle](poc/shared-expertise/execution/README.md) · [Catalogue](poc/shared-expertise/modeles.md)

Les nouveaux rapports de chat réutilisent l’historique de session. Qualifier ensuite un historique métier réimportable et la consultation des rapports antérieurs, en commençant par une preuve de reprise, d’identité et de rétention. Évaluer l’usage de l’Artifact Store pour relire les preuves attachées. [ADR 0012](adr/0012-expertise-mutualisee.md) · [Contrat artefacts](adr/0006-artefacts-acquisition.md)

E-commerce Intelligence constitue le deuxième consommateur. Après l’essai sur les ventes et les signaux, ajouter des lots annotés pour les annonces, prix, fournisseurs et marges avant d’élargir aux sources autorisées. [Première skill métier](../agents/ecommerce-intelligence/README.md)
