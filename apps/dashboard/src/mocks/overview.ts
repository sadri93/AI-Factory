import type { DailyActivity, MissionDetail, MissionStatus, Overview } from '@/api'

import { toMissionSummary } from './mission-builder'

const ACTIVITY_WINDOW_DAYS = 14
const RECENT_MISSIONS = 5
const DAY_MS = 86_400_000

const statusOrder: MissionStatus[] = [
  'queued',
  'running',
  'succeeded',
  'partial',
  'failed',
  'timed_out',
]

const isActive = (status: MissionStatus): boolean => status === 'queued' || status === 'running'

/** Aggregates the dashboard overview from missions ordered most recent first. */
export function buildOverview(missions: MissionDetail[], now: Date): Overview {
  const finished = missions.filter((mission) => !isActive(mission.status))
  const durations = finished.flatMap((mission) => mission.metrics.durationSeconds ?? [])
  const requested = sum(finished.map((mission) => mission.sourcesRequested))
  const usable = sum(finished.map((mission) => mission.sourcesUsable))

  return {
    kpis: {
      totalMissions: missions.length,
      activeMissions: missions.length - finished.length,
      successRate:
        finished.length > 0
          ? finished.filter((mission) => mission.status === 'succeeded').length / finished.length
          : null,
      averageDurationSeconds: durations.length > 0 ? sum(durations) / durations.length : null,
      usableSourceRate: requested > 0 ? usable / requested : null,
      totalCostUsd: sum(missions.map((mission) => mission.estimatedCostUsd ?? 0)),
    },
    dailyActivity: buildDailyActivity(finished, now),
    statusBreakdown: statusOrder
      .map((status) => ({
        status,
        count: missions.filter((mission) => mission.status === status).length,
      }))
      .filter((entry) => entry.count > 0),
    recentMissions: missions.slice(0, RECENT_MISSIONS).map(toMissionSummary),
  }
}

function buildDailyActivity(finished: MissionDetail[], now: Date): DailyActivity[] {
  const days = Array.from({ length: ACTIVITY_WINDOW_DAYS }, (_, index) => {
    const date = new Date(now.getTime() - (ACTIVITY_WINDOW_DAYS - 1 - index) * DAY_MS)
    return { date: toDateKey(date), succeeded: 0, partial: 0, failed: 0 }
  })
  const byDate = new Map(days.map((day) => [day.date, day]))
  for (const mission of finished) {
    const day = mission.finishedAt ? byDate.get(mission.finishedAt.slice(0, 10)) : undefined
    if (!day) continue
    if (mission.status === 'succeeded') day.succeeded += 1
    else if (mission.status === 'partial') day.partial += 1
    else day.failed += 1
  }
  return days
}

const toDateKey = (date: Date): string => date.toISOString().slice(0, 10)

const sum = (values: number[]): number => values.reduce((total, value) => total + value, 0)
