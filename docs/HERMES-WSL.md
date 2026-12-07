# Hermes Agent sous WSL2

Hermes Agent s’installe dans le dossier personnel de l’utilisateur WSL. Le code se trouve sous `~/.hermes/hermes-agent/`, l’environnement Python sous `~/.hermes/installs/` et le lanceur sous `~/.local/bin/hermes`. Le projet AI Factory conserve son propre environnement Python 3.12. [Guide officiel d’installation](https://hermes-agent.nousresearch.com/docs/getting-started/installation)

## Vérifier et installer

Depuis un terminal WSL2, vérifier la présence de Bash, Git, curl, tar et sha256sum. Sous Debian ou Ubuntu, le Node.js fourni par Hermes nécessite aussi `libatomic1`. Les commandes suivantes téléchargent le script officiel et le comparent à celui du dépôt Nous Research avant exécution. Si `cmp` échoue, vérifier l’écart avant de poursuivre. [Script amont](https://github.com/NousResearch/hermes-agent/blob/main/scripts/install.sh)

```bash
cd "$HOME" &&
hermes_review_dir=$(mktemp -d) &&
curl -fsSL --proto '=https' --proto-redir '=https' \
  https://hermes-agent.nousresearch.com/install.sh -o "$hermes_review_dir/install.sh" &&
curl -fsSL --proto '=https' --proto-redir '=https' \
  https://raw.githubusercontent.com/NousResearch/hermes-agent/main/scripts/install.sh \
  -o "$hermes_review_dir/upstream.sh" &&
cmp "$hermes_review_dir/install.sh" "$hermes_review_dir/upstream.sh" &&
bash -n "$hermes_review_dir/install.sh" &&
sha256sum "$hermes_review_dir/install.sh" &&
less "$hermes_review_dir/install.sh"
```

Le 7 décembre 2026, les deux copies du script avaient pour empreinte SHA-256 `8d965a522cc93defb2690c3928591fb0a2a8b85e8ed727efe385cf868a89068a`. Cette empreinte identifie le script examiné ce jour-là.

Le script sélectionne la version stable et vérifie l’empreinte de l’archive uv qu’il télécharge. Le gestionnaire de paquets de Hermes installe ensuite les dépendances et les outils épinglés. Après vérification du script, le lancer en mode non interactif avec Chromium et le pilote de contrôle de l’ordinateur désactivés pour le CLI du POC.

```bash
bash "$hermes_review_dir/install.sh" \
  --hermes-home "$HOME/.hermes" --dir "$HOME/.hermes/hermes-agent" \
  --non-interactive --skip-browser --skip-computer-use
```

Ouvrir un nouveau terminal WSL ou ajouter `~/.local/bin` au `PATH` de la session en cours. Afficher la version, la provenance et l’état des dépendances.

```bash
export PATH="$HOME/.local/bin:$PATH"
command -v hermes
hermes --version
hermes pm status
hermes pm doctor
hermes doctor
```

Lors d’une installation en terminal, le détail des étapes peut être consulté dans `~/.hermes/logs/install.log`. En sortie redirigée, le script affiche ces détails sur sa sortie standard. Le diagnostic général peut signaler une clé manquante tant que l’authentification n’est pas terminée. [Référence du CLI](https://hermes-agent.nousresearch.com/docs/reference/cli-commands)

Le 7 décembre 2026, `hermes pm doctor` a validé les outils requis de la version stable 0.23.6. `hermes doctor` a signalé des vulnérabilités npm, dont des entrées critiques dans les dépendances racine et web. Leur correction dépend d’une mise à jour amont des dépendances verrouillées. Le contrôle complémentaire `uv pip check` a signalé l’écart entre le pin Pillow de `browser-harness` et la version fournie. Hermes impose Pillow 13.0.0 dans son manifeste pour intégrer des correctifs de sécurité. [Version 0.23.6](https://github.com/NousResearch/hermes-agent/releases/tag/v0.23.6) · [Justification dans le manifeste amont](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/pyproject.toml#L686-L696)

## Configurer OpenRouter

Les réglages du modèle sont dans `~/.hermes/config.yaml`. Pour reproduire la configuration initiale du POC, définir le fournisseur OpenRouter et le modèle `google/gemini-3.1-flash-lite`. Le catalogue OpenRouter indique que ce modèle prend en charge les appels d’outils. [Fournisseurs Hermes](https://hermes-agent.nousresearch.com/docs/integrations/providers) · [Catalogue OpenRouter](https://openrouter.ai/api/v1/models)

```bash
hermes config set model.provider openrouter
hermes config set model.default google/gemini-3.1-flash-lite
hermes config get model.provider
hermes config get model.default
```

Créer une clé dédiée au POC dans OpenRouter. Dans WSL, ouvrir `~/.hermes/.env` avec un éditeur local et renseigner `OPENROUTER_API_KEY` avec la clé obtenue. Conserver ce fichier dans le dossier personnel et vérifier qu’il est accessible en lecture et écriture uniquement par son propriétaire. Garder la clé hors du dépôt, des arguments des commandes et des journaux. [Créer une clé OpenRouter](https://openrouter.ai/keys) · [Authentification OpenRouter](https://openrouter.ai/docs/api/reference/authentication)

```bash
chmod 600 "$HOME/.hermes/.env"
nano "$HOME/.hermes/.env"
stat -c '%a %n' "$HOME/.hermes/.env"
```

Relancer le diagnostic, puis envoyer une requête courte depuis le dossier personnel. Une réponse confirme que la clé, le fournisseur et le modèle fonctionnent ensemble. Cette requête peut consommer des crédits OpenRouter.

```bash
cd "$HOME"
hermes doctor
hermes chat --oneshot --provider openrouter \
  --query 'Réponds uniquement par OK, sans appeler d’outil.'
```

Le backend de recherche web et la connexion MCP seront configurés pour les essais du POC. [Scénario et critères de vérification](architecture/README.md#mission-de-recherche-de-bout-en-bout)
