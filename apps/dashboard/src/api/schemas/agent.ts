import { z } from 'zod'

import { agentRoleSchema } from './mission'

export const agentStatusSchema = z.enum(['idle', 'busy', 'degraded', 'offline'])

export const agentSchema = z.object({
  id: z.string().min(1),
  name: z.string().min(1),
  role: agentRoleSchema,
  description: z.string(),
  status: agentStatusSchema,
  model: z.string().nullable(),
  tools: z.array(z.string().min(1)),
  parentId: z.string().nullable(),
  currentMissionId: z.string().nullable(),
  stats: z.object({
    missionsHandled: z.number().int().nonnegative(),
    successRate: z.number().min(0).max(1).nullable(),
    averageDurationSeconds: z.number().nonnegative().nullable(),
    toolCalls: z.number().int().nonnegative(),
    lastActiveAt: z.iso.datetime({ offset: true }).nullable(),
  }),
})

export const agentListSchema = z.object({
  items: z.array(agentSchema),
})

export type AgentStatus = z.infer<typeof agentStatusSchema>
export type Agent = z.infer<typeof agentSchema>
export type AgentList = z.infer<typeof agentListSchema>
