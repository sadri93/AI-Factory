import type { AgentStatus } from '@/api'

interface AgentStatusMeta {
  label: string
  dotClassName: string
  textClassName: string
}

export const agentStatusMeta: Record<AgentStatus, AgentStatusMeta> = {
  busy: { label: 'Busy', dotClassName: 'bg-info animate-pulse', textClassName: 'text-info' },
  idle: { label: 'Idle', dotClassName: 'bg-success', textClassName: 'text-success' },
  degraded: { label: 'Degraded', dotClassName: 'bg-warning', textClassName: 'text-warning' },
  offline: {
    label: 'Offline',
    dotClassName: 'bg-muted-foreground',
    textClassName: 'text-muted-foreground',
  },
}
