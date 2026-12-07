import type { MissionDetail, MissionLimits, MissionStatus } from '@/api'

import { buildMission } from '../mission-builder'
import { createRandom } from '../random'
import { missionTopics } from './mission-topics'

export const DEFAULT_MISSION_LIMITS: MissionLimits = {
  timeoutSeconds: 120,
  maxTurns: 6,
  maxOutputTokens: 2048,
}

/** Most recent first. Active missions are simulated separately so that they can complete. */
const seedStatuses: MissionStatus[] = [
  'succeeded',
  'succeeded',
  'succeeded',
  'partial',
  'succeeded',
  'failed',
  'succeeded',
  'timed_out',
  'succeeded',
  'partial',
  'succeeded',
  'succeeded',
  'failed',
  'succeeded',
  'partial',
  'succeeded',
  'succeeded',
  'succeeded',
]

const HOUR_MS = 3_600_000

export const SEED_MISSION_COUNT = seedStatuses.length

export function seedMissionId(index: number): string {
  return `msn-${String(index + 1).padStart(4, '0')}`
}

/** Builds a deterministic mission history spread over the two weeks preceding `now`. */
export function createSeedMissions(now: Date): MissionDetail[] {
  const random = createRandom(42)
  return seedStatuses.map((status, index) => {
    const topic = missionTopics[index % missionTopics.length]
    if (!topic) throw new Error('Mission topics must not be empty')
    const ageMs = (index * 18 + 1) * HOUR_MS + Math.floor(random() * 6 * HOUR_MS)
    return buildMission({
      id: seedMissionId(seedStatuses.length - 1 - index),
      createdAt: new Date(now.getTime() - ageMs),
      status,
      seed: index + 1,
      brief: {
        name: topic.name,
        objective: topic.objective,
        language: topic.language,
        referenceUrls: [],
        limits: DEFAULT_MISSION_LIMITS,
      },
      sources: topic.sources,
      findings: topic.findings,
    })
  })
}
