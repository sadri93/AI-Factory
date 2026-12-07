# Installer des dépendances Python 3.12 de manière reproductible

Pour un projet géré avec uv, le verrouillage résout les dépendances et enregistre la résolution dans `uv.lock`. La synchronisation installe dans l’environnement du projet les paquets sélectionnés par ce fichier. Le mode `--locked` échoue si le fichier doit être mis à jour. Pour rejouer une installation, versionner le lockfile avec le projet et sélectionner Python 3.12 avant de lancer `uv sync --locked`. [Astral — Locking and syncing](https://docs.astral.sh/uv/concepts/projects/sync/#automatic-lock-and-sync)

Avec pip, un fichier de dépendances qui fixe les versions avec `==` permet de réinstaller les versions choisies. Dans un environnement de référence, `pip freeze` peut recenser aussi les dépendances transitives afin de les fixer à leur tour. [PyPA — Pinning the package versions](https://pip.pypa.io/en/stable/topics/repeatable-installs/#pinning-the-package-versions)

Ce rapport relie les conclusions aux passages effectivement extraits pendant la mission. Les deux pages ont été tronquées. La section sur les hachages de pip se trouvait dans la partie coupée et sa référence a été vérifiée séparément lors de l’évaluation du rapport généré. L’essai a porté sur la recherche et la lecture de la documentation. [Relevé de la mission](resultats.md#sources-et-qualité-du-rapport)
