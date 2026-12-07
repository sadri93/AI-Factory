import { createDemoStore } from '@/mocks/demo-store'
import { createHandlers } from '@/mocks/handlers'
import type { Clock, MockMissionStore } from '@/mocks/mission-store'

import { server } from './msw-server'

export const FIXED_NOW = new Date('2026-12-07T12:00:00.000Z')
export const CREATED_MISSION_ID = 'msn-created'

/** Serves the mock API from a fresh, deterministic store for the current test. */
export function installMockApi(clock: Clock = () => FIXED_NOW): MockMissionStore {
  const store = createDemoStore(clock, () => CREATED_MISSION_ID)
  server.use(...createHandlers({ store }))
  return store
}
