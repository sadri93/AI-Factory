import type {
  AgentActivity,
  AgentRole,
  MissionDetail,
  MissionIssue,
  MissionLimits,
  MissionSource,
  MissionStatus,
  MissionSummary,
} from '@/api'

import type { TopicSource } from './data/mission-topics'
import { createRandom, randomInt } from './random'

export interface MissionBrief {
  name: string
  objective: string
  language: string
  referenceUrls: string[]
  limits: MissionLimits
}

export interface MissionBlueprint {
  id: string
  createdAt: Date
  status: MissionStatus
  seed: number
  brief: MissionBrief
  sources: TopicSource[]
  findings: string[]
  /** Fixed timings for simulated missions; random timings are used otherwise. */
  timing?: { queuedSeconds: number; durationSeconds: number }
}

export const MOCK_RUNTIME = 'hermes-agent'
export const MOCK_MODEL = 'openrouter/auto'

const INPUT_TOKEN_PRICE_USD = 0.0000006
const OUTPUT_TOKEN_PRICE_USD = 0.0000024

const agentsByRole: Record<AgentRole, { id: string; name: string }> = {
  manager: { id: 'agent-manager', name: 'Mission manager' },
  discovery: { id: 'agent-discovery', name: 'Discovery agent' },
  research: { id: 'agent-research', name: 'Research agent' },
  analysis: { id: 'agent-analysis', name: 'Analysis agent' },
}

type SourceOutcome = 'usable' | 'truncated' | 'failed'

const isTerminal = (status: MissionStatus): boolean => status !== 'queued' && status !== 'running'

const addSeconds = (date: Date, seconds: number): Date => new Date(date.getTime() + seconds * 1000)

export function buildMission(blueprint: MissionBlueprint): MissionDetail {
  const { id, createdAt, status, brief } = blueprint
  const random = createRandom(blueprint.seed)
  const queuedSeconds = blueprint.timing?.queuedSeconds ?? randomInt(random, 2, 20)
  const durationSeconds =
    status === 'timed_out'
      ? brief.limits.timeoutSeconds
      : (blueprint.timing?.durationSeconds ?? randomInt(random, 35, 110))

  const startedAt = status === 'queued' ? null : addSeconds(createdAt, queuedSeconds)
  const finishedAt = startedAt && isTerminal(status) ? addSeconds(startedAt, durationSeconds) : null

  const outcomes = planSourceOutcomes(status, blueprint.sources.length, random)
  const sources = blueprint.sources
    .slice(0, outcomes.length)
    .map((source, index) =>
      buildSource(id, index, source, outcomes[index] ?? 'usable', startedAt, durationSeconds),
    )
  const issues = buildIssues(id, status, sources, startedAt, finishedAt, brief.limits)
  const activity = startedAt ? buildActivity(id, status, sources, startedAt, durationSeconds) : []
  const report =
    status === 'succeeded' || status === 'partial'
      ? buildReport(brief.name, blueprint.findings, sources)
      : null

  const llmCalls = startedAt ? randomInt(random, 3, brief.limits.maxTurns + 2) : null
  const inputTokens = llmCalls ? llmCalls * randomInt(random, 2_400, 6_200) : null
  const outputTokens = llmCalls ? llmCalls * randomInt(random, 180, 520) : null
  const estimatedCostUsd =
    inputTokens !== null && outputTokens !== null && isTerminal(status)
      ? roundCurrency(inputTokens * INPUT_TOKEN_PRICE_USD + outputTokens * OUTPUT_TOKEN_PRICE_USD)
      : null

  const sourcesUsable = sources.filter((source) => source.error === null).length
  const searchCalls = startedAt ? randomInt(random, 1, 3) : 0

  return {
    id,
    name: brief.name,
    objective: brief.objective,
    language: brief.language,
    status,
    createdAt: createdAt.toISOString(),
    startedAt: startedAt?.toISOString() ?? null,
    finishedAt: finishedAt?.toISOString() ?? null,
    sourcesRequested: sources.length,
    sourcesUsable,
    issueCount: issues.length,
    estimatedCostUsd,
    runtime: MOCK_RUNTIME,
    referenceUrls: brief.referenceUrls,
    limits: brief.limits,
    report,
    sources,
    issues,
    activity,
    metrics: {
      durationSeconds: finishedAt ? durationSeconds : null,
      searchCalls,
      extractionCalls: sources.length,
      candidates: startedAt ? sources.length + randomInt(random, 1, 4) : 0,
      sourcesRequested: sources.length,
      sourcesUsable,
      sourcesFailed: sources.length - sourcesUsable,
      sourcesTruncated: sources.filter((source) => source.truncated).length,
      usage: {
        model: startedAt ? MOCK_MODEL : null,
        llmCalls,
        inputTokens,
        outputTokens,
        reasoningTokens: outputTokens ? Math.round(outputTokens * 0.4) : null,
        estimatedCostUsd,
      },
    },
  }
}

export function toMissionSummary(mission: MissionDetail): MissionSummary {
  return {
    id: mission.id,
    name: mission.name,
    objective: mission.objective,
    language: mission.language,
    status: mission.status,
    createdAt: mission.createdAt,
    startedAt: mission.startedAt,
    finishedAt: mission.finishedAt,
    sourcesRequested: mission.sourcesRequested,
    sourcesUsable: mission.sourcesUsable,
    issueCount: mission.issueCount,
    estimatedCostUsd: mission.estimatedCostUsd,
  }
}

function planSourceOutcomes(
  status: MissionStatus,
  available: number,
  random: () => number,
): SourceOutcome[] {
  switch (status) {
    case 'queued':
    case 'failed':
      return []
    case 'running':
    case 'timed_out':
      return Array.from({ length: Math.min(1, available) }, () => 'usable')
    case 'partial':
      return Array.from({ length: available }, (_, index) =>
        index === available - 1 ? 'failed' : 'usable',
      )
    case 'succeeded': {
      const truncatedIndex = random() < 0.4 ? randomInt(random, 0, available - 1) : -1
      return Array.from({ length: available }, (_, index) =>
        index === truncatedIndex ? 'truncated' : 'usable',
      )
    }
  }
}

function buildSource(
  missionId: string,
  index: number,
  source: TopicSource,
  outcome: SourceOutcome,
  startedAt: Date | null,
  durationSeconds: number,
): MissionSource {
  const failed = outcome === 'failed'
  const retrievedAt = startedAt
    ? addSeconds(startedAt, Math.round(durationSeconds * (0.35 + index * 0.1)))
    : null
  return {
    id: `${missionId}-src-${index + 1}`,
    requestedUrl: source.url,
    resolvedUrl: failed ? null : source.url,
    title: failed ? '' : source.title,
    excerpt: failed ? '' : source.excerpt,
    language: failed ? null : source.language,
    truncated: outcome === 'truncated',
    error: failed ? 'Extraction failed: the server responded with HTTP 403.' : null,
    retrievedAt: retrievedAt?.toISOString() ?? null,
  }
}

function buildIssues(
  missionId: string,
  status: MissionStatus,
  sources: MissionSource[],
  startedAt: Date | null,
  finishedAt: Date | null,
  limits: MissionLimits,
): MissionIssue[] {
  const issues: MissionIssue[] = sources
    .filter((source) => source.error !== null || source.truncated)
    .map((source) => ({
      id: `${source.id}-issue`,
      stage: 'extraction' as const,
      severity: source.error ? ('error' as const) : ('warning' as const),
      message: source.error ?? 'Extracted text was truncated; later passages are unavailable.',
      occurredAt: source.retrievedAt ?? new Date(0).toISOString(),
      sourceId: source.id,
    }))

  const occurredAt = (finishedAt ?? startedAt)?.toISOString()
  if (status === 'failed' && occurredAt) {
    issues.push({
      id: `${missionId}-runtime-issue`,
      stage: 'runtime',
      severity: 'error',
      message: 'Model provider returned HTTP 429 (rate limited) after 3 attempts.',
      occurredAt,
      sourceId: null,
    })
  }
  if (status === 'timed_out' && occurredAt) {
    issues.push({
      id: `${missionId}-timeout-issue`,
      stage: 'runtime',
      severity: 'error',
      message: `Wall-clock limit of ${limits.timeoutSeconds} s reached before the report was written.`,
      occurredAt,
      sourceId: null,
    })
  }
  if (status === 'partial' && occurredAt) {
    issues.push({
      id: `${missionId}-report-issue`,
      stage: 'report',
      severity: 'warning',
      message: 'Report written with fewer usable sources than requested.',
      occurredAt,
      sourceId: null,
    })
  }
  return issues
}

function buildActivity(
  missionId: string,
  status: MissionStatus,
  sources: MissionSource[],
  startedAt: Date,
  durationSeconds: number,
): AgentActivity[] {
  const events: AgentActivity[] = []
  let offsetSeconds = 0
  const push = (
    role: AgentRole,
    kind: AgentActivity['kind'],
    summary: string,
    seconds: number,
    options: { status?: AgentActivity['status']; toolName?: string } = {},
  ): void => {
    const agent = agentsByRole[role]
    const eventStatus = options.status ?? 'completed'
    events.push({
      id: `${missionId}-evt-${events.length + 1}`,
      agentId: agent.id,
      agentName: agent.name,
      agentRole: role,
      kind,
      summary,
      status: eventStatus,
      toolName: options.toolName ?? null,
      startedAt: addSeconds(startedAt, offsetSeconds).toISOString(),
      durationMs: eventStatus === 'running' ? null : seconds * 1000,
    })
    offsetSeconds += seconds
  }

  const step = Math.max(1, Math.round(durationSeconds / 10))
  push('manager', 'planning', 'Drafted the research plan and success criteria.', step)
  if (status === 'failed') {
    push('manager', 'delegation', 'Delegation aborted: the model provider is unavailable.', step, {
      status: 'failed',
    })
    return events
  }
  push('manager', 'delegation', 'Delegated source discovery to the discovery agent.', step, {
    toolName: 'delegate_task',
  })
  push('discovery', 'search', 'Searched the web for candidate sources.', step * 2, {
    toolName: 'web_search',
  })
  for (const source of sources) {
    push(
      'research',
      'extraction',
      source.error ? `Could not extract ${source.requestedUrl}.` : `Extracted "${source.title}".`,
      step,
      { status: source.error ? 'failed' : 'completed', toolName: 'web_extract' },
    )
  }

  if (status === 'running') {
    push('research', 'extraction', 'Extracting the next selected source…', step, {
      status: 'running',
      toolName: 'web_extract',
    })
  } else if (status === 'timed_out') {
    push('research', 'extraction', 'Extraction interrupted by the wall-clock limit.', step, {
      status: 'failed',
      toolName: 'web_extract',
    })
  } else {
    push('analysis', 'analysis', 'Cross-checked findings against the extracted passages.', step * 2)
    push('analysis', 'report', 'Wrote the sourced Markdown report.', step)
  }
  return events
}

function buildReport(name: string, findings: string[], sources: MissionSource[]): string {
  const usable = sources.filter((source) => source.error === null)
  const lines = [`# ${name}`, '', '## Key findings', '']
  findings.forEach((finding, index) => {
    const citation = usable.length > 0 ? ` [${(index % usable.length) + 1}]` : ''
    lines.push(`- ${finding}${citation}`)
  })
  if (usable.length < sources.length) {
    lines.push('', '## Limitations', '', '- Some selected sources could not be extracted.')
  }
  lines.push('', '## Sources', '')
  usable.forEach((source, index) => {
    lines.push(`[${index + 1}] ${source.title} — ${source.resolvedUrl ?? source.requestedUrl}`)
  })
  return lines.join('\n')
}

function roundCurrency(value: number): number {
  return Math.round(value * 10_000) / 10_000
}
