import type {
  CreateMissionInput,
  MissionDetail,
  MissionFilters,
  MissionStatus,
  MissionSummary,
} from '@/api'

import { buildMission, toMissionSummary } from './mission-builder'
import type { TopicSource } from './data/mission-topics'

export type Clock = () => Date

export interface SimulationTiming {
  queuedSeconds: number
  runSeconds: number
}

/** Lifecycle applied to missions created from the dashboard. */
export const DEFAULT_SIMULATION_TIMING: SimulationTiming = { queuedSeconds: 2, runSeconds: 8 }

interface SimulatedMission {
  id: string
  createdAt: Date
  seed: number
  input: CreateMissionInput
  timing: SimulationTiming
}

interface SimulationOptions {
  id: string
  input: CreateMissionInput
  timing?: SimulationTiming
  /** Backdates the start, e.g. to serve a mission that is already running. */
  startedSecondsAgo?: number
}

type StoredMission =
  { kind: 'snapshot'; mission: MissionDetail } | { kind: 'simulated'; mission: SimulatedMission }

/**
 * In-memory mission repository backing the MSW handlers.
 * Seeded missions are fixed snapshots; simulated missions move through
 * queued → running → succeeded based on the injected clock.
 */
export class MockMissionStore {
  private readonly missions = new Map<string, StoredMission>()
  private readonly clock: Clock
  private readonly createId: () => string

  constructor(
    seed: MissionDetail[],
    clock: Clock = () => new Date(),
    createId: () => string = () => `msn-${crypto.randomUUID().slice(0, 8)}`,
  ) {
    this.clock = clock
    this.createId = createId
    for (const mission of seed) {
      this.missions.set(mission.id, { kind: 'snapshot', mission })
    }
  }

  now(): Date {
    return this.clock()
  }

  listAll(): MissionDetail[] {
    return [...this.missions.values()]
      .map((stored) => this.materialize(stored))
      .sort((left, right) => right.createdAt.localeCompare(left.createdAt))
  }

  list(filters: MissionFilters = {}): MissionSummary[] {
    const search = filters.search?.trim().toLocaleLowerCase()
    return this.listAll()
      .filter((mission) => !filters.status || mission.status === filters.status)
      .filter(
        (mission) =>
          !search ||
          mission.name.toLocaleLowerCase().includes(search) ||
          mission.objective.toLocaleLowerCase().includes(search),
      )
      .map(toMissionSummary)
  }

  get(id: string): MissionDetail | undefined {
    const stored = this.missions.get(id)
    return stored ? this.materialize(stored) : undefined
  }

  create(input: CreateMissionInput): MissionDetail {
    return this.simulate({ id: this.createId(), input })
  }

  simulate({
    id,
    input,
    timing = DEFAULT_SIMULATION_TIMING,
    startedSecondsAgo = 0,
  }: SimulationOptions): MissionDetail {
    const mission: SimulatedMission = {
      id,
      createdAt: new Date(this.clock().getTime() - startedSecondsAgo * 1000),
      seed: this.missions.size + 1,
      input,
      timing,
    }
    this.missions.set(id, { kind: 'simulated', mission })
    return this.materialize({ kind: 'simulated', mission })
  }

  private materialize(stored: StoredMission): MissionDetail {
    if (stored.kind === 'snapshot') return stored.mission
    const { id, createdAt, seed, input, timing } = stored.mission
    return buildMission({
      id,
      createdAt,
      seed,
      status: simulatedStatus(createdAt, timing, this.clock()),
      brief: { ...input },
      sources: sourcesFor(input),
      findings: [
        `The collected sources outline the main aspects of "${input.name}".`,
        'Evidence is consistent across the usable sources.',
      ],
      timing: { queuedSeconds: timing.queuedSeconds, durationSeconds: timing.runSeconds },
    })
  }
}

function simulatedStatus(createdAt: Date, timing: SimulationTiming, now: Date): MissionStatus {
  const elapsedSeconds = (now.getTime() - createdAt.getTime()) / 1000
  if (elapsedSeconds < timing.queuedSeconds) return 'queued'
  if (elapsedSeconds < timing.queuedSeconds + timing.runSeconds) return 'running'
  return 'succeeded'
}

function sourcesFor(input: CreateMissionInput): TopicSource[] {
  const slug = input.name
    .toLocaleLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-|-$/g, '')
  const references = input.referenceUrls.map((url, index) => ({
    title: `Reference document ${index + 1}`,
    url,
    excerpt: 'Reference document supplied with the mission brief.',
    language: input.language,
  }))
  return [
    ...references,
    {
      title: `Overview: ${input.name}`,
      url: `https://knowledge.example.org/${slug || 'mission'}/overview`,
      excerpt: 'A general overview of the subject, used to frame the research questions.',
      language: input.language,
    },
    {
      title: `Recent analysis: ${input.name}`,
      url: `https://analysis.example.com/${slug || 'mission'}/latest`,
      excerpt: 'A recent analysis providing current evidence and open questions.',
      language: input.language,
    },
  ]
}
