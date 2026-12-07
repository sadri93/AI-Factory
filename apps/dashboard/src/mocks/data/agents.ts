import type { Agent } from '@/api'

const minutesAgo = (now: Date, minutes: number): string =>
  new Date(now.getTime() - minutes * 60_000).toISOString()

/**
 * Agent roster mirroring the MVP roles described in the architecture documentation.
 * Agents involved in an active mission are reported as busy on it.
 */
export function createAgents(now: Date, activeMissionId: string | null): Agent[] {
  const busyOn = (status: Agent['status']): Pick<Agent, 'status' | 'currentMissionId'> =>
    activeMissionId
      ? { status: 'busy', currentMissionId: activeMissionId }
      : { status, currentMissionId: null }

  return [
    {
      id: 'agent-manager',
      name: 'Mission manager',
      role: 'manager',
      description: 'Plans each mission, delegates work and tracks step completion.',
      ...busyOn('idle'),
      model: 'openrouter/auto',
      tools: ['delegate_task'],
      parentId: null,
      stats: {
        missionsHandled: 18,
        successRate: 0.61,
        averageDurationSeconds: 74,
        toolCalls: 41,
        lastActiveAt: minutesAgo(now, 1),
      },
    },
    {
      id: 'agent-discovery',
      name: 'Discovery agent',
      role: 'discovery',
      description: 'Finds candidate sources and explains why each one was selected.',
      status: 'idle',
      currentMissionId: null,
      model: 'openrouter/auto',
      tools: ['web_search', 'delegate_task'],
      parentId: 'agent-manager',
      stats: {
        missionsHandled: 16,
        successRate: 0.94,
        averageDurationSeconds: 18,
        toolCalls: 37,
        lastActiveAt: minutesAgo(now, 1),
      },
    },
    {
      id: 'agent-discovery-worker-1',
      name: 'Search worker A',
      role: 'discovery',
      description: 'Delegated sub-agent exploring primary and institutional sources.',
      status: 'idle',
      currentMissionId: null,
      model: 'openrouter/auto',
      tools: ['web_search'],
      parentId: 'agent-discovery',
      stats: {
        missionsHandled: 9,
        successRate: 0.89,
        averageDurationSeconds: 11,
        toolCalls: 19,
        lastActiveAt: minutesAgo(now, 95),
      },
    },
    {
      id: 'agent-discovery-worker-2',
      name: 'Search worker B',
      role: 'discovery',
      description: 'Delegated sub-agent exploring secondary and community sources.',
      status: 'degraded',
      currentMissionId: null,
      model: 'openrouter/auto',
      tools: ['web_search'],
      parentId: 'agent-discovery',
      stats: {
        missionsHandled: 9,
        successRate: 0.67,
        averageDurationSeconds: 15,
        toolCalls: 23,
        lastActiveAt: minutesAgo(now, 240),
      },
    },
    {
      id: 'agent-research',
      name: 'Research agent',
      role: 'research',
      description: 'Extracts passages from selected sources and records their provenance.',
      ...busyOn('idle'),
      model: 'openrouter/auto',
      tools: ['web_extract'],
      parentId: 'agent-manager',
      stats: {
        missionsHandled: 16,
        successRate: 0.82,
        averageDurationSeconds: 29,
        toolCalls: 44,
        lastActiveAt: minutesAgo(now, 0),
      },
    },
    {
      id: 'agent-analysis',
      name: 'Analysis agent',
      role: 'analysis',
      description: 'Writes sourced reports and makes gaps and divergences explicit.',
      status: 'idle',
      currentMissionId: null,
      model: 'openrouter/auto',
      tools: ['knowledge_search'],
      parentId: 'agent-manager',
      stats: {
        missionsHandled: 13,
        successRate: 1,
        averageDurationSeconds: 21,
        toolCalls: 13,
        lastActiveAt: minutesAgo(now, 180),
      },
    },
  ]
}
