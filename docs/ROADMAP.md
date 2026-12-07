# Feuille de route

Le premier parcours part du tableau de bord et utilise Hermes jusqu'au rapport. Chaque extension s'appuie sur une mesure de ce que fournit le runtime ou une intégration existante. [Audit et décisions par composant](research/audit-hermes-first.md) · [Avancement](PROGRESS.md)

| Étape | Résultat et critère de passage |
| --- | --- |
| **1. Parcours interactif local** | Lancer un brief libre depuis React avec un profil Hermes gratuit ou local. Observer l'état, les outils, le rapport ou le diagnostic, et vérifier l'arrêt. Évaluer les vendeurs de chaussures de sport tunisiens sur des pages accessibles. [Profil](../infrastructure/hermes/) · [Protocole](poc/hermes/chaussures-tunisie.md) |
| **2. Comparaison et provenance** | Comparer les sources, prix, promotions, erreurs, délais et tokens avec la CLI existante. Vérifier les citations, la réutilisation de la cache et la relecture après redémarrage. Réutiliser l'Artifact Store pour une preuve durable lorsqu'un résultat de session est insuffisant. |
| **3. Historique et veille** | Consommer les sessions natives quand leur rétention et leur identité conviennent. Tester cron pour la veille et Kanban pour les dépendances entre missions reprises sur plusieurs sessions. Évaluer une solution existante de recherche documentaire ou de stockage structuré avec le premier corpus réel. |
| **4. Spécialisation métier** | Introduire les skills d'analyse, pricing, marketing et reporting qui améliorent des scénarios mesurés. Pour la collecte dynamique ou les grands volumes, qualifier l'outil existant le plus simple sur des pages autorisées avant d'ajouter un collecteur. |
| **5. Exploitation partagée** | Définir authentification, autorisation par profil, réseau, budgets, rétention, coût et observabilité. Les actions de publication, de dépenses et de modification des prix s'appuient sur une validation humaine explicite. |

Le retrait des moteurs et scénarios historiques du dépôt suit le retrait de leurs consommateurs et la vérification des preuves existantes. [ADR Hermes First](adr/0009-hermes-runtime.md)
