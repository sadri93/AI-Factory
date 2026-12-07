# Feuille de route

La priorité est un MVP de recherche multi-agent qui s’appuie sur Hermes Agent pour la recherche web et l’extraction. Le POC vérifie ces capacités avant leur intégration au parcours complet, de la mission au rapport sourcé. [Architecture du MVP](architecture/README.md#mvp-hermes-first) · [Avancement](PROGRESS.md)

| Chantier | Résultat visé |
| --- | --- |
| **Premier jalon — POC Hermes Agent** | Tester la recherche, l’extraction, la délégation et les appels d’outils avec un modèle OpenRouter. Produire un rapport sourcé et vérifier séparément la connexion à un serveur MCP existant. |
| **MVP 1 — Orchestration et recherche** | Lancer une mission locale dans `mission-engine`, suivre ses étapes et coordonner les rôles de planification, de découverte et de recherche. Utiliser `web_search`, `web_extract` et la délégation native de Hermes. |
| **MVP 2 — Traitement et stockage persistant** | Valider, normaliser et dédupliquer les extraits avec `data-pipeline`. Les conserver avec leur provenance dans `knowledge-base` et les retrouver après redémarrage. |
| **MVP 3 — RAG et rapport sourcé** | Indexer les passages persistés, les retrouver par question et les transmettre à l’agent d’analyse. Générer un rapport Markdown dont les citations renvoient à des passages et à leurs sources. |
| **Après le MVP — Accès utilisateur et exploitation** | Préparer le tableau de bord, l’API publique, la conteneurisation et l’observabilité opérationnelle. Relever dès le MVP les métriques nécessaires à son évaluation. |
| **Chantier conditionnel — Fleet Engine** | Ouvrir ce chantier lorsqu’une limite reproductible de passage à l’échelle, de coût ou de performance de la collecte par Hermes persiste après ajustement du backend et de l’usage des outils. [Critères de décision](architecture/README.md#conditions-de-réexamen-de-fleet-engine) |

Le MVP est validé lorsqu’une mission produit un rapport dont les citations peuvent être vérifiées dans la base de connaissances après redémarrage, avec un relevé des échecs de collecte, de la durée et des coûts disponibles. [Scénario de validation](architecture/README.md#mission-de-recherche-de-bout-en-bout) · [ADR 0002](adr/0002-mvp-hermes-first.md)
