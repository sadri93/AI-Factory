# ADR 0001 — Workspace Python avec uv

## Contexte

Les composants d’AI Factory peuvent évoluer à des rythmes différents. Au démarrage, seul `fleet-engine` a besoin d’un package Python et d’un environnement d’exécution local.

## Décision

uv est l’unique gestionnaire de packages et de dépendances Python d’AI Factory. La racine est un projet uv virtuel avec une liste explicite de membres et un fichier `uv.lock` commun. Elle référence `fleet-engine` comme dépendance du workspace pour permettre l’installation et les vérifications depuis la racine. Elle centralise les outils de développement. Chaque package déclare ses dépendances d’exécution dans son `pyproject.toml`.

Chaque futur package Python placera son code dans `src/` et ses tests dans un dossier `tests/` voisin.

## Conséquences

Les membres du workspace partagent un environnement et doivent résoudre des versions compatibles de leurs dépendances. Lorsqu’un composant devient un package Python, déclarer ses dépendances et l’inscrire dans le workspace. Pour l’installer avec `uv sync --locked` depuis la racine, le référencer également dans les dépendances du projet virtuel. Versionner le lockfile actualisé avec les changements de résolution. Pytest découvre les tests sous `services/`, `agents/` et `packages/`.

L’usage de pip, de `pip freeze` ou de `requirements.txt` pour un package du workspace est réservé aux besoins justifiés d’une intégration externe. Documenter le motif et le périmètre de l’exception dans cette intégration. Les outils externes, dont Hermes Agent, conservent leur procédure officielle d’installation.
