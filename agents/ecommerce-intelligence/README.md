# Préparation E-commerce Intelligence

La skill `product-signal-qualification` ajoute les règles métier au même socle commun que Sales Intelligence. Elle applique trois catégories de preuve aux signaux produits : ventes observées, estimation documentée et indicateur de popularité. Elle prévoit des périmètres séparables pour la demande et les fournisseurs. Les rapports suivent le contrat partagé.

Exemple de lot fermé pour un profil d’essai, à fournir depuis le chat.

> Observe au 10 décembre 2026 le produit fictif P01. Le registre de la boutique indique 140 unités effectivement vendues en novembre. Un outil de marché estime 200 à 350 ventes sur douze mois avec un intervalle sans méthode publiée. La plateforme affiche 2 300 vues et 21 avis. Qualifie la nature et les limites de chaque chiffre. Aucune source externe. Utilise `product-signal-qualification` et le contrat du socle.

Monter la même édition de `skills.external_dirs` que Sales Intelligence dans un profil Hermes isolé et y installer la seule skill métier de ce dossier. Associer chaque résultat à son observation, avec sa période. Le lot produit 140 ventes observées selon le registre de la boutique, un intervalle d’estimation au fondement incertain, et deux signaux de popularité. Aucun calcul de marge n’est possible sur ces entrées. [Déploiement du socle](../shared-expertise/README.md)


La version 1.1 a été utilisée avec DeepSeek sur un lot indépendant de huit cas annotés. Un second essai guide Hermes avec quelques champs publics de Wikimedia et d’Open Prices pour distinguer intérêt, prix observés, ventes et rentabilité. Le modèle a classé les huit cas et a calculé correctement le total des vues. La version stricte du contrat expose une erreur d’enveloppe sur le lot E-commerce, à corriger avant promotion. [Mesures](../../docs/poc/shared-expertise/execution/README.md)
