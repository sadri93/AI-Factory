import { z } from 'zod'

const timestamp = z.iso.datetime({ offset: true })
const count = z.number().int().nonnegative()

export const missionStatusSchema = z.enum([
  'queued',
  'running',
  'succeeded',
  'partial',
  'failed',
  'timed_out',
])

export const missionLimitsSchema = z.object({
  timeoutSeconds: z.number().int().min(1).max(600),
  maxTurns: z.number().int().min(1).max(12),
  maxOutputTokens: z.number().int().min(256).max(4096),
})

export const missionSummarySchema = z.object({
  id: z.string().min(1),
  name: z.string().min(1),
  objective: z.string().min(1),
  language: z.string().min(1),
  status: missionStatusSchema,
  createdAt: timestamp,
  startedAt: timestamp.nullable(),
  finishedAt: timestamp.nullable(),
  sourcesRequested: count,
  sourcesUsable: count,
  issueCount: count,
  estimatedCostUsd: z.number().nonnegative().nullable(),
})

export const missionListSchema = z.object({
  items: z.array(missionSummarySchema),
  total: count,
})

export const missionSourceSchema = z.object({
  id: z.string().min(1),
  requestedUrl: z.string().min(1),
  resolvedUrl: z.url().nullable(),
  title: z.string(),
  excerpt: z.string(),
  language: z.string().nullable(),
  truncated: z.boolean(),
  error: z.string().nullable(),
  retrievedAt: timestamp.nullable(),
})

export const missionIssueSchema = z.object({
  id: z.string().min(1),
  stage: z.enum(['runtime', 'search', 'extraction', 'report']),
  severity: z.enum(['warning', 'error']),
  message: z.string().min(1),
  occurredAt: timestamp,
  sourceId: z.string().nullable(),
})

export const agentRoleSchema = z.enum(['manager', 'discovery', 'research', 'analysis'])

export const agentActivitySchema = z.object({
  id: z.string().min(1),
  agentId: z.string().min(1),
  agentName: z.string().min(1),
  agentRole: agentRoleSchema,
  kind: z.enum(['planning', 'delegation', 'search', 'extraction', 'analysis', 'report']),
  summary: z.string().min(1),
  status: z.enum(['running', 'completed', 'failed']),
  toolName: z.string().nullable(),
  startedAt: timestamp,
  durationMs: count.nullable(),
})

export const usageSchema = z.object({
  model: z.string().nullable(),
  llmCalls: count.nullable(),
  inputTokens: count.nullable(),
  outputTokens: count.nullable(),
  reasoningTokens: count.nullable(),
  estimatedCostUsd: z.number().nonnegative().nullable(),
})

export const missionMetricsSchema = z.object({
  durationSeconds: z.number().nonnegative().nullable(),
  searchCalls: count,
  extractionCalls: count,
  candidates: count,
  sourcesRequested: count,
  sourcesUsable: count,
  sourcesFailed: count,
  sourcesTruncated: count,
  usage: usageSchema,
})

export const missionDetailSchema = missionSummarySchema.extend({
  runtime: z.string().min(1),
  referenceUrls: z.array(z.url()),
  limits: missionLimitsSchema,
  report: z.string().nullable(),
  sources: z.array(missionSourceSchema),
  issues: z.array(missionIssueSchema),
  activity: z.array(agentActivitySchema),
  metrics: missionMetricsSchema,
})

export const createMissionInputSchema = z.object({
  name: z.string().trim().min(1).max(120),
  objective: z.string().trim().min(1).max(10_000),
  language: z.string().trim().min(1).max(40),
  referenceUrls: z.array(z.url()).max(2),
  limits: missionLimitsSchema,
})

export const missionFiltersSchema = z.object({
  status: missionStatusSchema.optional(),
  search: z.string().optional(),
})

export type MissionStatus = z.infer<typeof missionStatusSchema>
export type MissionLimits = z.infer<typeof missionLimitsSchema>
export type MissionSummary = z.infer<typeof missionSummarySchema>
export type MissionList = z.infer<typeof missionListSchema>
export type MissionSource = z.infer<typeof missionSourceSchema>
export type MissionIssue = z.infer<typeof missionIssueSchema>
export type AgentRole = z.infer<typeof agentRoleSchema>
export type AgentActivity = z.infer<typeof agentActivitySchema>
export type Usage = z.infer<typeof usageSchema>
export type MissionMetrics = z.infer<typeof missionMetricsSchema>
export type MissionDetail = z.infer<typeof missionDetailSchema>
export type CreateMissionInput = z.infer<typeof createMissionInputSchema>
export type MissionFilters = z.infer<typeof missionFiltersSchema>
