# ADR 0009 — Hermes comme runtime des missions interactives

## Contexte

Le POC a vérifié la recherche, l'extraction, la délégation et MCP. La CLI AI Factory a ensuite livré son propre suivi et des captures reproductibles. Le tableau de bord était alimenté par MSW. Hermes v0.23.6 expose un cycle d'exécution pilotable par HTTP, une délégation native, un Kanban durable et un ordonnanceur de tâches récurrentes. [Audit de la version et des composants](../research/audit-hermes-first.md)

## Décision

Adopter Hermes comme runtime des missions interactives. Pour chaque besoin, examiner dans l'ordre la fonction native, sa configuration, une skill, un plugin/outil/MCP compatible, une solution open source existante et le code propriétaire. Un écart observé avec critères de validation motive le dernier choix.

Réutiliser le tableau de bord et lancer la demande dans l'API native Runs. Garder la clé dans le serveur Vite local, derrière un transport limité aux chemins Runs consommés par le navigateur local. Hermes possède les exécutions, les statuts, le suivi des outils, l'annulation, le choix du modèle et la persistance de la session. Le dashboard présente la réponse et les événements. Le mode de démonstration MSW reste disponible pour la vérification de l'interface.

Dans ce profil de recherche, exposer la recherche web, la délégation en ligne et les listes de travail. Utiliser un modèle gratuit ou local, limiter le nombre de tours et la concurrence, et garder le contenu collecté dans la langue source. Examiner Kanban et cron natifs pour des tâches qui doivent survivre au tour initial ou se répéter. Les accès et opérations commerciales avec effets externes nécessitent un périmètre d'autorisation explicite et une validation humaine.

Conserver l'Artifact Store v1 pour les preuves du parcours déterministe. Réutiliser cet outil si les mesures confirment un besoin de relecture durable des captures Hermes. La CLI, les scénarios, le registre et le graphe propriétaire servent au benchmark et à la relecture. Le passage à la cible se fait par retrait des responsabilités déjà couvertes, au rythme de la qualification de la collecte et des preuves.

## Conséquences

Le lancement interactif ne demande plus de nouveau contrat Mission Engine, Task Engine ou API Gateway. Le résultat reste soumis aux quotas, aux sources disponibles et à la qualité du modèle. La comparaison et la vérification factuelle conditionnent le retrait des parcours qui produisent aujourd'hui des captures vérifiables. [Résultats et protocole](../legacy/ecommerce/chaussures-tunisie.md)

Le mode livré est une exécution locale mono-opérateur. Une installation partagée devra définir les droits et l'isolation du profil ainsi que la rétention des résultats et l'accès aux preuves. La relance et l'état visibles dans le dashboard viennent de Runs. Un historique commercial durable exige des preuves persistées et datées.

Cette décision remplace le chemin du MVP de l'ADR 0002. Elle remplace partiellement le runtime interactif projeté dans les ADR 0003, 0004, 0007 et 0008. Les comportements de la CLI historique et la conservation des captures des ADR 0005 et 0006 restent applicables à la référence comparative.
