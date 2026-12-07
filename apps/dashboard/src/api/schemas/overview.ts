import { z } from 'zod'

import { missionStatusSchema, missionSummarySchema } from './mission'

const count = z.number().int().nonnegative()
const ratio = z.number().min(0).max(1)

export const overviewSchema = z.object({
  kpis: z.object({
    totalMissions: count,
    activeMissions: count,
    successRate: ratio.nullable(),
    averageDurationSeconds: z.number().nonnegative().nullable(),
    usableSourceRate: ratio.nullable(),
    totalCostUsd: z.number().nonnegative(),
  }),
  dailyActivity: z.array(
    z.object({
      date: z.iso.date(),
      succeeded: count,
      partial: count,
      failed: count,
    }),
  ),
  statusBreakdown: z.array(z.object({ status: missionStatusSchema, count })),
  recentMissions: z.array(missionSummarySchema),
})

export type Overview = z.infer<typeof overviewSchema>
export type DailyActivity = Overview['dailyActivity'][number]
