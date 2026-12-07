import { describe, expect, it } from 'vitest'

import { type CreateMissionInput, missionDetailSchema, overviewSchema } from '@/api'
import { createSeedMissions } from '@/mocks/data/seed-missions'
import { ACTIVE_DEMO_MISSION_ID, createDemoStore } from '@/mocks/demo-store'
import { DEFAULT_SIMULATION_TIMING, MockMissionStore } from '@/mocks/mission-store'
import { buildOverview } from '@/mocks/overview'

const NOW = new Date('2026-12-07T12:00:00.000Z')

const input: CreateMissionInput = {
  name: 'Coastal erosion monitoring',
  objective: 'Compare satellite and drone based monitoring methods.',
  language: 'en',
  referenceUrls: ['https://coast.example.org/report'],
  limits: { timeoutSeconds: 120, maxTurns: 6, maxOutputTokens: 2048 },
}

describe('MockMissionStore', () => {
  it('moves a created mission through queued, running and succeeded', () => {
    let now = NOW
    const store = new MockMissionStore(
      [],
      () => now,
      () => 'msn-new',
    )

    expect(store.create(input).status).toBe('queued')

    const { queuedSeconds, runSeconds } = DEFAULT_SIMULATION_TIMING
    now = new Date(NOW.getTime() + (queuedSeconds + 1) * 1000)
    const running = store.get('msn-new')
    expect(running?.status).toBe('running')
    expect(running?.report).toBeNull()

    now = new Date(NOW.getTime() + (queuedSeconds + runSeconds + 1) * 1000)
    const finished = store.get('msn-new')
    expect(finished?.status).toBe('succeeded')
    expect(finished?.report).toContain('Coastal erosion monitoring')
    expect(finished?.sources[0]?.requestedUrl).toBe('https://coast.example.org/report')
  })

  it('filters missions by status and by text in the name or objective', () => {
    const store = new MockMissionStore(createSeedMissions(NOW), () => NOW)

    const failed = store.list({ status: 'failed' })
    expect(failed.length).toBeGreaterThan(0)
    expect(failed.every((mission) => mission.status === 'failed')).toBe(true)

    const matches = store.list({ search: 'LITHIUM' })
    expect(matches.length).toBeGreaterThan(0)
    expect(matches.every((mission) => mission.objective.toLowerCase().includes('lithium'))).toBe(
      true,
    )
  })
})

describe('demo store', () => {
  it('serves missions and an overview that satisfy the dashboard schemas', () => {
    const store = createDemoStore(() => NOW)
    const missions = store.listAll()

    for (const mission of missions) {
      expect(missionDetailSchema.safeParse(mission).success).toBe(true)
    }
    const overview = overviewSchema.parse(buildOverview(missions, NOW))
    expect(overview.kpis.totalMissions).toBe(missions.length)
    expect(overview.kpis.activeMissions).toBe(1)
    expect(overview.dailyActivity).toHaveLength(14)
  })

  it('lets the in-flight demo mission finish so that polling can stop', () => {
    let now = NOW
    const store = createDemoStore(() => now)
    expect(store.get(ACTIVE_DEMO_MISSION_ID)?.status).toBe('running')

    now = new Date(NOW.getTime() + 10 * 60_000)

    expect(store.get(ACTIVE_DEMO_MISSION_ID)?.status).toBe('succeeded')
    expect(buildOverview(store.listAll(), now).kpis.activeMissions).toBe(0)
  })
})
