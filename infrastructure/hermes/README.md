# Profil Hermes pour le tableau de bord

Le parcours interactif utilise Hermes Agent v0.23.6 installé séparément. Le fichier [config.yaml](config.yaml) active Runs sur `127.0.0.1:8642` et expose les toolsets web, délégation et listes de travail. Il fixe un modèle OpenRouter gratuit, un seul run simultané, deux enfants au plus et un backend web Firecrawl sans clé. Le coût et les quotas des services web dépendent du fournisseur. [Installation officielle](https://github.com/NousResearch/hermes-agent/tree/v0.23.6) · [API native](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/features/api-server.md)

## Démarrage local

Depuis la racine d'AI Factory, créer un répertoire Hermes dédié hors du dépôt. La première commande `gateway run` peut préparer le runtime du nouveau profil. Fournir `OPENROUTER_API_KEY` depuis le gestionnaire de secrets local.

```sh
profile_dir="$(mktemp -d)"
install -m 600 infrastructure/hermes/config.yaml "$profile_dir/config.yaml"
hermes_key="$(openssl rand -hex 32)"
(
  umask 077
  printf 'API_SERVER_KEY=%s\nOPENROUTER_API_KEY=%s\n' "$hermes_key" "${OPENROUTER_API_KEY:?}" > "$profile_dir/.env"
)
printf "Profil Hermes : %s\n" "$profile_dir"
HERMES_HOME="$profile_dir" hermes gateway run
```

Dans un second terminal, depuis la racine du dépôt, utiliser le chemin affiché par la première commande.

```sh
profile_dir=/chemin/affiche
cd apps/dashboard
pnpm install --frozen-lockfile
HERMES_API_KEY="$(sed -n 's/^API_SERVER_KEY=//p' "$profile_dir/.env")" VITE_ENABLE_HERMES=true pnpm dev
```

Ouvrir ensuite le [dashboard en mode Hermes](../../apps/dashboard/README.md#mode-hermes). Si le port 8642 est occupé, fixer `API_SERVER_PORT` pour Hermes et `HERMES_API_PORT` côté Vite à un port local disponible. Le serveur Hermes de ce profil et le proxy sont prévus pour un opérateur local. Le navigateur n'a pas besoin de connaître la clé et la configuration CORS Hermes reste fermée. Écarter toute clé ou configuration de canaux héritée qui ouvrirait un autre backend.

### Modèle local

Hermes peut utiliser un serveur local OpenAI-compatible à la place du modèle OpenRouter. Installer le serveur hors du workspace Python. Le modèle doit gérer les appels d'outils et le serveur doit exposer au moins 64 000 tokens de contexte pour cette version de Hermes. Remplacer le bloc `model` du profil par le modèle et la fenêtre réellement servis. Supprimer le bloc `provider_routing` et la clé OpenRouter du profil local.

```yaml
model:
  provider: custom
  default: qwen3-4b
  base_url: http://127.0.0.1:18641/v1
  context_length: 65536
```

Le benchmark utilise le serveur officiel llama.cpp et le modèle GGUF Qwen3-4B. Sur CPU, la prélecture des résultats d'outils et la génération peuvent dépasser le budget par défaut. Les paramètres et observations du benchmark figurent dans le [relevé](../../docs/poc/hermes/chaussures-tunisie.md). [Intégration locale llama.cpp](https://huggingface.co/docs/hub/en/agents-local) · [Modèle](https://huggingface.co/ggml-org/Qwen3-4B-GGUF)

## Périmètre du profil

Le modèle peut rechercher, extraire et déléguer dans les mêmes limites. Le profil expose directement ses quatre outils et désactive la recherche dynamique d'outils après un appel de pont erroné pendant l'essai avec un petit modèle. Les outils de navigateur, terminal, exécution de code, écriture de fichiers, Kanban et cron sont réservés aux profils qui les exigent. L'accès aux URL privées est désactivé. Les briefings rappellent de respecter les restrictions des sites, de traiter les contenus collectés comme des preuves et de signaler les refus. La conformité d'un backend web à la politique d'un site doit être établie avant d'élargir la collecte. Toute opération commerciale avec effet externe requiert un parcours d'autorisation humaine explicite.

Le profil conserve ses sessions et ses journaux dans son répertoire. La durée de vie d'un run et de son flux d'événements varie selon le mécanisme de rétention de Hermes. Le chemin interactif ne publie pas encore les extraits dans l'Artifact Store v1. [Audit des preuves](../../docs/research/audit-hermes-first.md#cache-et-observations-commerciales)
