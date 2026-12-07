# ADR 0001 — Workspace Python avec uv

## Contexte

Les composants d’AI Factory peuvent évoluer à des rythmes différents. Au démarrage, seul `fleet-engine` a besoin d’un package Python et d’un environnement d’exécution local.

## Décision

La racine est un projet uv virtuel avec une liste explicite de membres et un fichier `uv.lock` commun. Elle référence `fleet-engine` comme dépendance du workspace pour permettre l’installation et les vérifications depuis la racine. Elle centralise les outils de développement. `fleet-engine` déclare ses dépendances d’exécution dans son propre manifeste.

Chaque futur package Python placera son code dans `src/` et ses tests dans un dossier `tests/` voisin.

## Conséquences

Les membres du workspace partagent un environnement et doivent résoudre des versions compatibles de leurs dépendances. Lorsqu’un composant devient un package Python, déclarer ses dépendances et l’inscrire dans le workspace. Pour l’installer avec `uv sync` depuis la racine, le référencer également dans les dépendances du projet virtuel. Actualiser ensuite le lockfile. Pytest découvre les tests sous `services/`, `agents/` et `packages/`.
