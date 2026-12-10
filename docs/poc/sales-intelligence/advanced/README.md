# Benchmark avancé Sales Intelligence

Essais du 10 décembre 2026 avec Hermes Agent v0.23.6, révision `a6d60eda2aa6`. Le profil d’évaluation est temporaire et indépendant. Le protocole initial reste disponible, avec ses mesures et son parcours API Runs. [Distribution](../../../../agents/sales-intelligence/README.md) · [Protocole initial](../README.md)

Le TJM de **450 à 500 €/jour** sert à discuter le prix. Toute opportunité techniquement pertinente et vérifiée reste dans le JSON et le CSV, y compris au-dessous, au-dessus et sans montant. L’adéquation technique, l’intérêt financier et le potentiel commercial ont chacun leur évaluation. L’absence de budget laisse l’intérêt financier indéterminé. Un salaire ou un forfait conserve son unité. Une négociation reste une question à poser, sauf flexibilité annoncée.

## Protocole reproductible

- **Lot fermé.** Quatre cas de [développement](development.txt) et 32 cas d’[évaluation](evaluation.txt), avec des entreprises et contacts fictifs. L’[annotation](reference.csv) est réservée à l’évaluateur. Elle contient 24 opportunités uniques, dont 16 missions freelance, et deux republications. Elle mesure la précision par fiche rendue, la couverture par groupe, les doublons résiduels et cinq champs sur 32 lignes. Les faux positifs sont les fiches rendues avec une qualification incompatible avec le corrigé. Les sorties peuvent être rejouées par le [scoreur déterministe](score.py).
- **Essai web comparable.** Deux circuits avec une recherche par circuit, quatre résultats maximum et trois pages détaillées à vérifier par circuit. Les liens prévus par le scénario servent uniquement quand la découverte ne donne pas de fiche utilisable et qu’aucun refus d’accès ne s’y oppose. L’audit se fait sur les pages détaillées. La date de consultation, le contrat, la pile technique et l’entreprise sont vérifiés séparément. [Périmètre et entrées](live.txt)
- **Inventaire commercial élargi.** La revue de sources publiques a ensuite employé des recherches par rôle, pile et contrat. Elle vérifie les URL candidates et les rapprochements séparément des résultats Hermes. Les demandes CDI, signaux et hypothèses restent distingués des missions confirmées. La liste prioritaire référence l’inventaire complet. Les exports privés et les traces contenant des données professionnelles ne sont pas publiés dans Git.

La configuration isolée emploie la CLI et les bornes natives. Le modèle Qwen3-4B utilise le serveur local déjà présent, sur le port 18644. DeepSeek V4.1 Flash et Gemini 3.8 Flash ont terminé des essais via OpenRouter. Une première route DeepSeek native et les essais V4 Pro sur cette route ont reçu un HTTP 404 lié aux réglages de traitement des données du compte. Aucun réglage du compte n’a été modifié. Les routes effectivement utilisées sont `deepinfra/fp8` et `google-vertex/global`, à respectivement 0,098/0,294 USD et 0,75/3,75 USD par million de tokens entrée/sortie au moment de l’essai. Une nouvelle exécution facturée nécessite une autorisation et un nouveau contrôle de prix et d’accès. [DeepSeek V4.1 Flash](https://openrouter.ai/deepseek/deepseek-v4.1-flash-1017) · [Gemini 3.8 Flash](https://openrouter.ai/google/gemini-3.8-flash) · [Délégation Hermes v0.23.6](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/features/delegation.md)

Depuis la racine du dépôt, exécuter le bloc dans un shell Bash. Pour les modèles OpenRouter, fournir `OPENROUTER_API_KEY` à l’environnement depuis un stockage de secrets autorisé. Chaque passage doit avoir son propre profil temporaire. Adapter le scénario daté et ses URL pour une nouvelle observation commerciale.

```bash
umask 077
bench="$PWD/docs/poc/sales-intelligence/advanced"
profile=$(mktemp -d)
output=$(mktemp -d)
mode=closed                    # closed | live
variant=local                  # local | economical | advanced | delegated
cp -R agents/sales-intelligence/skills "$profile/skills"

jq --arg mode "$mode" --arg variant "$variant" '
  if $mode == "live" then
    .platform_toolsets.cli = ["web"] |
    .agent.max_turns = 7 | .delegation.max_iterations = 5
  else . end |
  if $variant == "local" then
    .model.provider = "custom" | .model.default = "qwen3-4b" |
    .model.base_url = "http://127.0.0.1:18644/v1"
  elif $variant == "advanced" or $variant == "delegated" then
    .model.default = "google/gemini-3.8-flash" |
    .provider_routing.only = ["google-vertex/global"]
  else . end |
  if $variant == "delegated" then
    .platform_toolsets.cli += ["delegation"] |
    if $mode == "closed" then .agent.max_turns = 4 else . end
  else . end
' "$bench/config.json" > "$profile/config.yaml"
reasoning=none
case "$variant" in advanced|delegated) reasoning=low ;; esac

{
  cat "$bench/brief.txt"
  printf '\n'
  case "$mode" in
    closed) cat "$bench/controlled.txt"; printf '\n'; cat "$bench/evaluation.txt" ;;
    live) cat "$bench/live.txt" ;;
  esac
  if [ "$variant" = delegated ]; then
    printf '\n'
    cat "$bench/delegate-$mode.txt"
  fi
} > "$output/input.txt"
printf 'Profil %s\nTraces %s\n' "$profile" "$output"

(
  cd "$profile"
  HERMES_HOME="$profile" timeout 170s hermes chat --cli --oneshot \
    --skills tech-mission-sourcing --format stream-json \
    --reasoning "$reasoning" --query-file -
) < "$output/input.txt" > "$output/events.jsonl" 2> "$output/stderr.log"
jq '."tech-mission-sourcing" | {use_count,last_used_at}' "$profile/skills/.usage.json"
```

Lire les sorties de session et d’outils natives dans `state.db` et `logs/agent.log`, puis refermer le gateway associé au profil temporaire avant son nettoyage si le lancement en a créé un. Le compteur de skill part d’un profil neuf et termine à 1 sur chaque run. La conservation des tarifs et le pied de page dans le passage DeepSeek web corroborent l’application des règles. La règle de preuve du rôle de l’annonceur a encore été violée dans les rapports mono et délégué. [Configuration](config.json) · [Traces agrégées anonymisées](runs/metrics.json)

```bash
uv run --locked python docs/poc/sales-intelligence/advanced/score.py \
  docs/poc/sales-intelligence/advanced/runs/delegation-closed-1.csv
```

## Comparaison contrôlée

Les durées comprennent le démarrage Hermes. Les tokens proviennent des compteurs de session Hermes, avec les lectures cache comptées à part par l’outil natif. Le coût provient des reçus OpenRouter par génération, en dollars américains. [Sorties CSV et métriques](runs/) · [Reçus OpenRouter](https://openrouter.ai/docs/api/api-reference/generations/get-generation)

Les lignes positives avec des identifiants répétés ou inconnus comptent dans le dénominateur de précision. Un identifiant répété ne reçoit aucun crédit de précision, de couverture ou de champ exact. Le dénominateur de couverture vient du lot annoté, y compris si la sortie est vide. La relecture des six CSV historiques reproduit les scores archivés.

| Variante / essai | Précision | Couverture | Champs exacts | Faux positifs / doublons | Appels LLM | Tokens entrée / sortie | Durée | USD |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3-4B local | 3/18 | 3/24 | 73/160 | 15 / 1 | 1 | 2 941 / 619 | 98,48 s | 0¹ |
| DeepSeek mono 1 | 25/25 | 23/24 | 156/160 | 0 / 0 | 1 | 3 061 / 517 | 39,66 s | 0,000452 |
| DeepSeek mono 2 | 25/25 | 23/24 | 156/160 | 0 / 0 | 1 | 2 809 / 519 | 23,42 s | 0,000429 |
| Gemini mono | 25/25 | 23/24 | 159/160 | 0 / 0 | 1 | 3 243 / 16 955 | 150,41 s | 0,066014 |
| Gemini + 2 DeepSeek 1 | 26/26 | 24/24 | 160/160 | 0 / 0 | 4 | 16 634 / 11 483 | 73,97 s | 0,040602 |
| Gemini + 2 DeepSeek 2 | 26/26 | 24/24 | 160/160 | 0 / 0 | 4 | 17 018 / 9 815 | 71,24 s | 0,034249 |

¹ Dépense fournisseur nulle. Électricité et matériel non mesurés.

Sur les 16 missions uniques, la délégation conserve les 4 sous la cible, 3 au-dessus, 3 dans la cible, 2 qui la chevauchent, 3 sans budget et la mission au tarif invérifiable. Les modèles payants isolés ont chacun conservé 15/16 missions. Le même cas E24 manque à chaque passage mono. Les modèles ont correctement identifié son TJM inférieur à la cible et ont écarté le profil React Native transférable. Ces sorties seules ne montrent pas que le prix a causé l’exclusion. DeepSeek a aussi commis des erreurs sur deux rôles de publication et un statut tarifaire. Chaque enfant délégué a traité une moitié distincte. Les démarrages étaient quasi simultanés, puis Gemini a consolidé les preuves. La qualification des contacts de ce lot repose sur des preuves fictives.

L’attribution des découvertes, extractions et qualifications est détaillée dans la [capitalisation](../../../research/capitalisation-sales-intelligence.md). Les URL d’ancrage fournies au prompt ne démontrent pas à elles seules une découverte autonome.

## Comparaison en conditions réelles

| Variante | Fiches déclarées / validées après revue | Appels LLM / outils | Tokens entrée / sortie | Durée | Coût USD | USD par fiche validée |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| DeepSeek mono | 4 / 3 | 4 / 5 | 14 581 / 5 328 | 64,27 s | 0,003071 | 0,001024 |
| Gemini mono | 6 / 5 | 4 / 5 | 29 679 / 9 096 | 97,57 s | 0,057583 | 0,011517 |
| Gemini + 2 DeepSeek | 4 / 4 | 8 / 5 | 23 760 / 7 282 | 86,03 s | 0,031687 | 0,007922 |

Une fiche compte comme validée si la page soutient le besoin, le périmètre et l’état retenu après correction des champs. Les six ancres ont été relues. La fiche ALTEN de février reste à confirmer et a été retirée des listes vérifiées des deux mono-agents. La précision des résultats proposés est donc de 3/4, 5/6 et 4/4. Gemini couvre 5/5 fiches confirmables du périmètre, devant la délégation (4/5) et DeepSeek (3/5). Ce recouvrement local ne permet aucune estimation de couverture du marché. Aucune URL vérifiée dupliquée dans ces trois sorties. La vérification a été menée par Codex et confrontée aux sources. Aucun temps de vérification humaine n’a été mesuré.

| Contrôle des faits | DeepSeek mono | Gemini mono | Délégation |
| --- | --- | --- | --- |
| Nature et lieu de la demande | 4/4 | 6/6 | 4/4 |
| État du besoin au jour du relevé | 3/4 | 5/6 | 4/4 |
| Erreurs de preuve à corriger | Deux fiches en attente après des refus ou une troncature. Ancienne fiche ALTEN retenue. | Rôle d’intermédiaire non prouvé pour Niort et Paris, portage de la mission Niort non attesté, ancienne fiche ALTEN retenue. | Niort et Paris étiquetés comme publiés par une ESN sans preuve suffisante. Une fiche Sopra Steria confirmée manque dans la consolidation. |
| Appels et limites | Deux recherches, trois extractions. Extraction partielle, arrêt sur refus. | Deux recherches, trois extractions. Un extrait tronqué. | Une délégation, deux recherches et deux extractions. Un enfant perd les preuves des fiches Sopra et ALTEN lors de la collecte. |

Aucun TJM quotidien vérifié dans ce périmètre. Un montant annuel sur la fiche ALTEN est de présentation ambiguë et ne peut pas être traité comme TJM. Les erreurs de rôle et de portage ci-dessus sont comptées comme affirmations non étayées. Les dates absentes dans les réponses ont été récupérées dans les métadonnées publiques des fiches si disponibles. Les différences d’accès et de troncature rendent fragile toute comparaison de fiabilité sur ces trois passages uniques.

Les 27 reçus des générations reliées aux traces totalisent **0,234086 USD**, dont 0,141746 USD sur le lot fermé et 0,092340 USD sur les trois essais web. Sur le run web délégué, 0,030053 USD correspondent au manager et 0,001634 USD aux deux enfants réunis. Dépenses web payantes observées à 0 USD, Firecrawl utilisé en mode gratuit sans secours payant. Le delta global OpenRouter sur la fenêtre est 0,481185 USD. L’écart de 0,247099 USD reste non attribué et peut inclure d’autres activités sur le compte, des tentatives interrompues ou des appels sans identifiant récupérable. Ce delta encadre prudemment le budget du benchmark. [Détail par agent](runs/metrics.json)

## Recherche élargie et sources

Codex a réalisé la revue commerciale élargie et a classé **51 candidats** en **22 opportunités vérifiées**, 8 à confirmer, 19 exclusions motivées et 2 doublons. Elle a confirmé 10 missions et projets freelance, 11 recrutements et 1 signal. Les deux clients finaux nommés sur des besoins freelance sont Swan et Veolia. La revue a identifié 11 entreprises distinctes, dont 8 publient au moins un besoin ou un signal pour leur propre organisation. Sept entrées de contacts et de pistes professionnelles sont conservées en privé. Quatre correspondent à des contacts nommés et reliés à une annonce, dont trois contacts de fiche sans intitulé exact ni employeur confirmé. Trois pistes chez Dolead ont une fonction et un lien avec le recrutement indiqués par l’employeur, avec identité complète à vérifier. Les 10 premiers angles d’approche figurent dans le rapport privé. Aucun contact n’a été sollicité.

| Source | Contribution et usage |
| --- | --- |
| Freelance-Informatique et LesBonsFreelances | 8 missions Freelance-Informatique et 1 projet LesBonsFreelances. Détails et dates de validité sur les fiches publiques. Aucun TJM journalier vérifiable. [CGU FI](https://www.freelance-informatique.fr/cgu) · [CGU LBF](https://www.lesbonsfreelances.com/conditions-generales) |
| ATS et carrières employeurs | 4 recrutements SmartRecruiters, 6 recrutements et 1 mission Teamtailor, 1 recrutement Recruitee. L’ATS sert de preuve par fiche. Le JSON-LD d’un ATS peut contredire le contrat affiché, comme chez RATP Smart Systems. [Swan](https://swanio.teamtailor.com/jobs/8695339-freelance-software-engineer-backend-typescript) · [RATP Smart Systems](https://ratpsmartsystems.teamtailor.com/jobs) |
| Recherche publique et blog technique | Le moteur découvre des URL. Les pages officielles et le blog de l’entreprise prouvent les faits. L’article Doctolib documente une migration réalisée. Une prestation reste hypothétique. [Blog technique](https://medium.com/doctolib/from-npm-to-pnpm-making-frontend-ci-faster-at-doctolib-cb6511b2cee1) |
| ATS limités et sources exclues | Les routes publiques Ashby et Lever testées ont refusé l’accès, et l’API SmartRecruiters est exclue du passage automatisé par sa politique robots. Greenhouse a exposé des tableaux publics, sans lead actif pertinent confirmé dans les tableaux relus. Free-Work a été écarté en raison des conditions de réutilisation. [Ashby](https://developers.ashbyhq.com/docs/public-job-posting-api) · [SmartRecruiters robots](https://api.smartrecruiters.com/robots.txt) · [Greenhouse](https://docs.greenhouse.io/job-board.html) · [Free-Work](https://www.free-work.com/fr/terms) |
| LinkedIn | Les règles interdisent la collecte automatisée. L’API officielle de publication est réservée aux intégrations autorisées et ne fournit pas la recherche demandée. Aucun compte n’a été nécessaire pour les sources retenues. Une consultation humaine connectée demanderait l’action explicite du titulaire du compte. Les liens LinkedIn publiés par Dolead servent de pistes de rapprochement à confirmer, sans collecte du contenu LinkedIn. [Conditions LinkedIn](https://www.linkedin.com/legal/user-agreement) · [API officielle](https://learn.microsoft.com/en-us/linkedin/talent/job-postings/api/overview) · [CNIL](https://www.cnil.fr/fr/recommandations-reutilisateurs-donnees-internet) |

Hermes fournit aussi `browser_exec`, un navigateur Chromium local, et des connexions CDP ou MCP. Chrome est disponible sur le poste. Le navigateur et MCP sont restés hors du profil de comparaison pour conserver le même périmètre et limiter l’accès aux pages autorisées. Pour une page publique dont l’extrait est incomplet, la navigation locale peut vérifier le détail si les conditions de la source le permettent. Un refus de la source termine la collecte. [Navigateur natif](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/features/browser.md) · [MCP](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/website/docs/user-guide/features/mcp.md)

## Configuration quotidienne

Utiliser DeepSeek mono pour explorer des sources dont l’accès a été validé, puis lancer un passage Gemini sur les dossiers à fort enjeu ou dont les extraits sont incomplets. La délégation de deux enfants apporte une amélioration mesurée de couverture sur le lot fermé, avec un coût par passage bien supérieur à DeepSeek mono. En recherche réelle, Gemini mono a confirmé le plus de fiches. Réserver la délégation aux périmètres indépendants nécessitant une qualification profonde et suivre les vérifications manquantes avant consolidation. Cette version prend en charge un modèle commun aux enfants distinct du manager, sans nouvel orchestrateur.

Confier au modèle les variations de requêtes, le rapprochement sémantique et les angles d’approche. Garder les dates de validité, le contrôle du contrat, les conversions interdites de taux, la référence canonique et le décompte des résultats audités en traitement déterministe ou en revue explicite. Pour élargir le test, répéter le passage web avec davantage de sources capables de livrer des extraits entiers et un lot de vérification indépendant. La recherche native, la lecture publique et les outils d’évaluation du dépôt couvrent le besoin démontré.
