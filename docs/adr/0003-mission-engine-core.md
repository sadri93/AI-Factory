# ADR 0003 — Noyau local avec l’interface Python de Hermes

> La CLI conserve cette décision. Le parcours interactif relève de l’[ADR 0009](0009-hermes-runtime.md).

## Contexte

Le POC a vérifié la recherche, l’extraction et la délégation à partir de la CLI Hermes. Il imposait les URL à extraire et relisait les traces de session pour mesurer le résultat. Le premier incrément du moteur doit observer les URL choisies par le runtime et conserver les preuves déjà recueillies lorsqu’une extraction échoue. [Résultats du POC](../poc/hermes/resultats.md)

## Décision

Définir les contrats Pydantic dans `mission-engine`. Le runner reçoit une fonction asynchrone qui renvoie un `Outcome` typé. L’adaptateur Hermes utilise l’interface officielle `AIAgent.run_conversation()` et le callback de fin d’outil pour récupérer les preuves et le bilan d’un seul tour utilisateur. Le scénario fournit la consigne. L’adaptateur tourne dans le Python de Hermes avec le lanceur de sa copie source. Le workspace AI Factory conserve Python 3.12 et uv. [Interface Python de Hermes](https://hermes-agent.nousresearch.com/docs/guides/python-library) · [ADR 0007](0007-registre-scenarios.md)

Chaque exécution dispose d’un profil Hermes temporaire et expose les outils web. Le callback écrit les résultats achevés dans un journal JSONL borné à 1 Mio. Au dépassement de la durée murale, l’adaptateur arrête le groupe de processus et relit les événements déjà écrits. Il archive le journal masqué disponible et les extraits avant de fermer le profil. Le runner suit l’exécution technique et le scénario qualifie la suffisance des résultats. La CLI conserve le rapport JSON versionné et publie à côté les artefacts correspondants. [ADR 0006](0006-artefacts-acquisition.md)

## Conséquences

Une exécution locale nécessite le lanceur d’environnement de la copie source Hermes et un système POSIX. La version vérifiée est Hermes Agent v0.23.6. Une montée de version doit rejouer les exemples et vérifier le format des callbacks et des résultats web. Le montage préserve le budget de tours, le plafond de tokens par réponse et la limite murale. Les tentatives réseau et le coût réel dépendent des prestataires.

Les contrats restent dans le composant qui les utilise. Leur partage avec le pipeline, la délégation multi-agent et l’indexation du corpus suivront les étapes prévues dans l’architecture. [Architecture du MVP](../architecture/README.md#mvp-hermes-first)
