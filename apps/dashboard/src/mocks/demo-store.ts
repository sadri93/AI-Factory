import type { CreateMissionInput } from '@/api'

import {
  createSeedMissions,
  DEFAULT_MISSION_LIMITS,
  SEED_MISSION_COUNT,
  seedMissionId,
} from './data/seed-missions'
import { type Clock, MockMissionStore } from './mission-store'

export const ACTIVE_DEMO_MISSION_ID = seedMissionId(SEED_MISSION_COUNT)

const activeDemoMission: CreateMissionInput = {
  name: 'Open data portal practices',
  objective:
    'Survey how public open data portals document dataset provenance, licences and update frequency.',
  language: 'en',
  referenceUrls: [],
  limits: DEFAULT_MISSION_LIMITS,
}

/** Mission history plus one in-flight mission that completes about a minute after start-up. */
export function createDemoStore(clock: Clock, createId?: () => string): MockMissionStore {
  const store = new MockMissionStore(createSeedMissions(clock()), clock, createId)
  store.simulate({
    id: ACTIVE_DEMO_MISSION_ID,
    input: activeDemoMission,
    timing: { queuedSeconds: 3, runSeconds: 75 },
    startedSecondsAgo: 5,
  })
  return store
}
