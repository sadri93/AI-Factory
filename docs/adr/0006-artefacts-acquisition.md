# ADR 0006 — Artefacts d’acquisition et retraitement local

## Contexte

Le rapport e-commerce conserve les valeurs observées et leurs localisateurs. La réponse HTML était traitée en mémoire, ce qui imposait une nouvelle collecte pour appliquer un autre extracteur. Hermes fournit de son côté des extraits et un journal borné dans un profil temporaire. [ADR 0003](0003-mission-engine-core.md) · [ADR 0005](0005-collecte-ecommerce.md)

## Décision

Définir un contrat `Artifact` versionné et immuable dans `mission-engine`. Chaque acquisition a son propre identifiant et conserve la provenance, la date d’observation, le statut technique, le type de contenu et les limites observées. Lorsqu’un contenu est disponible, un fichier contient les octets capturés après masquage et le manifeste référence leur taille et leur SHA-256. Le lecteur vérifie l’empreinte avant de remettre ces octets au consommateur. Deux captures identiques gardent deux identifiants distincts.

Persister le résultat de la collecte avant l’exploitation e-commerce. Les permissions réseau, les contrôles d’URL, `robots.txt` et les délais restent du côté de l’acquisition. Le filtre des boutiques et la qualification « sans produit reconnu » restent dans le scénario marchand. Un résultat dérivé référence l’identifiant d’artefact et un localisateur dans le contenu capturé. Les captures Hermes conservent le texte restitué par l’outil et le rattachent au journal masqué, dans la limite de ce qui a été reçu.

Le runner observe le délai, les erreurs techniques et la durée. Les scénarios de démonstration qualifient leurs résultats métier et projettent les formats de sortie existants. Un index séparé rattache les lignes des rapports à leurs artefacts. Les consommateurs utilisent l’interface locale `ArtifactStore` et peuvent être composés sans dépendance au runner ou au collecteur.

## Conséquences

Les fichiers locaux permettent de retraiter la même acquisition après redémarrage. La persistance publie le manifeste après le contenu et conserve les captures déjà publiées lors d’un échec ou d’un délai dépassé. La vérification d’intégrité porte sur les octets réellement stockés. Le stockage est un point d’entrée pour le futur pipeline et conserve la distinction entre HTML public, texte restitué et trace d’outil. [Contrat et exécution](../../services/mission-engine/README.md#artefacts-et-retraitement)
