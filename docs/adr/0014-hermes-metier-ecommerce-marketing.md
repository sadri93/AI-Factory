# ADR 0014 — Confier les missions E-commerce & Marketing Intelligence à Hermes

## Contexte

Sales Intelligence a servi à éprouver la recherche, la délégation, la vérification des preuves et le routage via OpenRouter. La PR 20 a exercé ces mécanismes sur des lots contrôlés et a testé le parcours Desktop avec le profil Sales. Les premiers essais e-commerce comportent un lot annoté et une qualification à partir de données présélectionnées. Le lot e-commerce a mis en évidence une enveloppe JSON incompatible avec la validation stricte. [Mesures et protocole](../poc/shared-expertise/execution/README.md) · [PR 20](https://github.com/sadri93/AI-Factory/pull/20)

## Décision

E-commerce & Marketing Intelligence devient la priorité. Installer une distribution native dédiée sur le socle Shared Expertise 1.1.0. Conserver les spécialisations e-commerce et marketing sous forme de skills invocables et déléguer des périmètres indépendants à des Workers temporaires. Reprendre le schéma natif des paquets et le contrôle MCP des preuves avant de publier une conclusion importante comme vérifiée. Le choix du modèle, l’exécution et les sessions restent gérés dans Hermes.

| Acteur | Responsabilité | Trace |
| --- | --- | --- |
| Hermes | Acquérir les connaissances, découvrir et analyser les preuves, préparer les stratégies et dossiers, évaluer les expériences et proposer les enrichissements métier. | Session ou run, outils réellement utilisés, sources, paquets et revue, rapport et proposition issus de Hermes. |
| Codex | Développer les profils, les intégrations et les contrôles, corriger les défauts, auditer les outils, établir des références indépendantes et vérifier les résultats. Intégrer les évolutions validées. | Diff, tests, références de benchmark et corrections attribuées à Codex. |
| Opérateur | Autoriser les sources, les routes et les budgets, valider la promotion des skills et chaque action commerciale externe. | Périmètre du brief, validation humaine et version déployée. |

La preuve d’autonomie porte sur les étapes que le run a réellement effectuées. Une mission guidée conserve l’attribution de ses sources ou données préfiltrées. Une correction indépendante ne devient pas un résultat produit par Hermes. Les améliorations suivent le cycle expérience, proposition par Hermes, contestation, benchmark, validation humaine, versionnement et déploiement réversible.

## Conséquences

Chaque skill métier doit pouvoir être lancée dans Hermes sans intervention régulière de Codex. La promotion d’un profil dépend de la validation des contrats, de la mesure de qualité et de coût et de la reprise du chat. L’historique de session sert aux premiers rapports. Une conservation métier entre conversations et un nouveau stockage seront évalués à partir des besoins observés. Sales Intelligence reste une référence de non-régression. [Feuille de route](../ROADMAP.md)
