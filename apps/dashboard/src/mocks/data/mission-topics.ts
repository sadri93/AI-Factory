export interface TopicSource {
  title: string
  url: string
  excerpt: string
  language: string
}

export interface MissionTopic {
  name: string
  objective: string
  language: string
  sources: TopicSource[]
  findings: string[]
}

/**
 * Deliberately varied subjects: the dashboard is domain-agnostic and must render
 * any research mission regardless of its field or language.
 */
export const missionTopics: MissionTopic[] = [
  {
    name: 'Reproducible Python dependency installs',
    objective:
      'Compare how uv and pip contribute to reproducible dependency installation for a Python 3.12 project.',
    language: 'en',
    sources: [
      {
        title: 'Locking and syncing project dependencies',
        url: 'https://docs.example.org/packaging/locking',
        excerpt:
          'A lockfile records the exact resolution of every dependency so that subsequent installs reproduce the same environment.',
        language: 'en',
      },
      {
        title: 'Requirements files and hash-checking mode',
        url: 'https://guides.example.org/python/requirements',
        excerpt:
          'Hash-checking mode rejects any downloaded artifact whose digest does not match the pinned value.',
        language: 'en',
      },
      {
        title: 'Reproducible builds in continuous integration',
        url: 'https://blog.example.com/ci/reproducible-builds',
        excerpt:
          'Pinning the interpreter version alongside the lockfile removes a frequent source of drift between machines.',
        language: 'en',
      },
    ],
    findings: [
      'Lockfiles capture the full resolution, including transitive dependencies.',
      'Hash pinning protects against tampered or substituted artifacts.',
      'Pinning the interpreter version is required for byte-identical environments.',
    ],
  },
  {
    name: 'Urban heat island mitigation',
    objective:
      'Synthétiser les stratégies documentées de réduction des îlots de chaleur urbains et leur efficacité mesurée.',
    language: 'fr',
    sources: [
      {
        title: 'Végétalisation et température de surface',
        url: 'https://climat.example.fr/etudes/vegetalisation',
        excerpt:
          'Les toitures végétalisées réduisent la température de surface de plusieurs degrés lors des épisodes caniculaires.',
        language: 'fr',
      },
      {
        title: 'Cool pavements field measurements',
        url: 'https://research.example.org/cool-pavements',
        excerpt:
          'Reflective pavement coatings lowered measured surface temperatures, with smaller effects on air temperature.',
        language: 'en',
      },
      {
        title: "Retour d'expérience sur les cours d'école",
        url: 'https://ville.example.fr/oasis/bilan',
        excerpt:
          "La désimperméabilisation des cours d'école améliore le confort thermique et la gestion des eaux pluviales.",
        language: 'fr',
      },
    ],
    findings: [
      'La végétalisation a l’effet le plus documenté sur la température de surface.',
      'Les revêtements réfléchissants agissent surtout sur la surface, moins sur l’air ambiant.',
      'Les projets combinant ombrage et désimperméabilisation produisent des bénéfices multiples.',
    ],
  },
  {
    name: 'Open-source vector database landscape',
    objective:
      'Map the main open-source vector databases, their indexing strategies and their operational trade-offs.',
    language: 'en',
    sources: [
      {
        title: 'Approximate nearest neighbour index families',
        url: 'https://kb.example.com/ann/index-families',
        excerpt:
          'Graph-based indexes favour recall and latency, while quantisation-based indexes reduce memory footprint.',
        language: 'en',
      },
      {
        title: 'Operating a vector store in production',
        url: 'https://engineering.example.net/vector-store-ops',
        excerpt:
          'Index rebuild time and filtered search performance dominated our operational costs.',
        language: 'en',
      },
    ],
    findings: [
      'Index choice is a trade-off between recall, latency and memory.',
      'Filtered search and rebuild time are the main operational concerns.',
    ],
  },
  {
    name: 'Battery recycling processes',
    objective:
      'Compare hydrometallurgical and pyrometallurgical lithium-ion battery recycling in terms of recovery rate and energy use.',
    language: 'en',
    sources: [
      {
        title: 'Hydrometallurgical recovery of critical metals',
        url: 'https://materials.example.org/hydrometallurgy',
        excerpt:
          'Leaching-based processes achieve high lithium recovery at the cost of reagent consumption.',
        language: 'en',
      },
      {
        title: 'Energy balance of smelting routes',
        url: 'https://energy.example.com/smelting-balance',
        excerpt:
          'Smelting tolerates mixed feedstock but loses lithium to the slag without additional processing.',
        language: 'en',
      },
      {
        title: 'Direct recycling pilot results',
        url: 'https://pilot.example.net/direct-recycling',
        excerpt: 'Cathode-to-cathode recycling preserved material structure in pilot conditions.',
        language: 'en',
      },
    ],
    findings: [
      'Hydrometallurgy offers higher lithium recovery.',
      'Pyrometallurgy accepts heterogeneous inputs but loses lithium without post-treatment.',
      'Direct recycling is promising but still at pilot scale.',
    ],
  },
  {
    name: 'Accessibilité des services publics en ligne',
    objective:
      'Identifier les principales exigences d’accessibilité numérique applicables aux services publics en ligne.',
    language: 'fr',
    sources: [
      {
        title: 'Référentiel d’accessibilité : critères essentiels',
        url: 'https://accessibilite.example.fr/referentiel',
        excerpt:
          'Chaque service doit publier une déclaration d’accessibilité indiquant son niveau de conformité.',
        language: 'fr',
      },
      {
        title: 'Web content accessibility success criteria overview',
        url: 'https://standards.example.org/wcag-overview',
        excerpt:
          'Success criteria are organised around perceivable, operable, understandable and robust content.',
        language: 'en',
      },
    ],
    findings: [
      'La déclaration d’accessibilité est une obligation de transparence.',
      'Les critères reposent sur quatre principes : perceptible, utilisable, compréhensible, robuste.',
    ],
  },
  {
    name: 'Remote work productivity evidence',
    objective:
      'Summarise peer-reviewed evidence on the productivity effects of hybrid and fully remote work.',
    language: 'en',
    sources: [
      {
        title: 'Randomised trial of hybrid schedules',
        url: 'https://journal.example.org/hybrid-trial',
        excerpt:
          'Hybrid schedules reduced attrition with no measurable change in performance reviews.',
        language: 'en',
      },
      {
        title: 'Collaboration networks under remote work',
        url: 'https://science.example.com/collaboration-networks',
        excerpt: 'Fully remote work made collaboration networks more static and siloed.',
        language: 'en',
      },
      {
        title: 'Survey of managerial perceptions',
        url: 'https://survey.example.net/managers',
        excerpt: 'Managers perceived lower productivity than measured outcomes indicated.',
        language: 'en',
      },
    ],
    findings: [
      'Hybrid work reduces attrition without harming measured performance.',
      'Fully remote setups can reduce cross-team collaboration.',
      'Perceived and measured productivity often diverge.',
    ],
  },
  {
    name: 'Regenerative agriculture soil indicators',
    objective:
      'Identify soil health indicators commonly used to evaluate regenerative agriculture practices.',
    language: 'en',
    sources: [
      {
        title: 'Soil organic carbon monitoring protocols',
        url: 'https://agro.example.org/soc-monitoring',
        excerpt:
          'Repeated sampling at fixed depths is required to detect changes in soil organic carbon.',
        language: 'en',
      },
      {
        title: 'Biological indicators of soil health',
        url: 'https://soil.example.com/biological-indicators',
        excerpt: 'Microbial respiration and aggregate stability respond faster than carbon stocks.',
        language: 'en',
      },
    ],
    findings: [
      'Soil organic carbon is the reference indicator but changes slowly.',
      'Biological indicators provide earlier signals of change.',
    ],
  },
  {
    name: 'Estrategias de economía circular textil',
    objective:
      'Analizar las estrategias de economía circular aplicadas a la industria textil y sus límites.',
    language: 'es',
    sources: [
      {
        title: 'Reciclaje de fibras textiles',
        url: 'https://textil.example.es/reciclaje-fibras',
        excerpt:
          'El reciclaje mecánico reduce la longitud de las fibras y limita la calidad del material reciclado.',
        language: 'es',
      },
      {
        title: 'Extended producer responsibility for textiles',
        url: 'https://policy.example.org/textile-epr',
        excerpt: 'Producer responsibility schemes fund collection and sorting infrastructure.',
        language: 'en',
      },
    ],
    findings: [
      'El reciclaje mecánico degrada la calidad de la fibra.',
      'Los esquemas de responsabilidad del productor financian la recogida y la clasificación.',
    ],
  },
]
