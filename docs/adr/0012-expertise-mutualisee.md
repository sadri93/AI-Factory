# ADR 0012 — Mutualiser les skills et valider les transmissions Hermes

## Contexte

La PR 18 a établi des résultats de qualification fermée et d’exploration web par configuration. Une fiche a disparu pendant la consolidation, et la revue Codex a identifié des affirmations insuffisamment étayées. Hermes sait déléguer, charger des skills externes, reprendre une réponse enfant malformée et conserver les réponses dans les sessions. [Capitalisation PR 18](../research/capitalisation-sales-intelligence.md) · [Audit](../research/audit-expertise-hermes.md)

## Décision

Versionner les méthodes communes dans une bibliothèque montée par `skills.external_dirs`. Chaque distribution sélectionne ses skills et définit l’expertise métier. Les profils dédiés utilisent une version explicite de la bibliothèque. Continuer à gérer les sessions, l’exécution et le choix effectif des routes dans Hermes.

Utiliser le modèle seul par défaut, puis déléguer un lot de deux Workers au plus quand les périmètres sont indépendants. Déléguer la revue des conclusions importantes dans un contexte frais, avec les preuves originales et des verdicts par décision. Le superviseur compare les périmètres, conserve les observations reçues et borne la correction. La profondeur reste à un niveau. Le schéma natif contrôle les paquets enfants et un contrôle local réconcilie les identités, les références et les affirmations revues. Les chemins de production passent par les permissions du profil et les choix de modèles de l’opérateur.

Publier les rapports dans la conversation. Démarrer la capitalisation par des propositions explicites en chat et un catalogue Git daté. Les changements de production suivent la revue humaine et un benchmark comparatif. Évaluer une activation de Curator, de `/refine`, de Kanban et du routage par rôle seulement sur des périmètres isolés quand le besoin mesuré le justifie.

## Conséquences

Un agent supplémentaire peut joindre le socle par configuration et ajouter seulement ses critères métier. La vérification locale détecte une observation perdue ou altérée parmi les paquets transmis. La qualité des acquisitions, la lecture indépendante des originaux et l’exhaustivité avant émission d’un paquet reposent sur les traces, le benchmark et la revue. Les citations, rapports et recommandations conservent leur niveau de vérification. La disponibilité, le coût et la qualité d’une route pour un profil Desktop se mesurent avant un usage commercial régulier.
