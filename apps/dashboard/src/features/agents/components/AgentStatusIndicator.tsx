import type { AgentStatus } from '@/api'
import { cn } from '@/lib/utils'

import { agentStatusMeta } from '../lib/agent-status'

export function AgentStatusIndicator({ status }: { status: AgentStatus }) {
  const meta = agentStatusMeta[status]
  return (
    <span
      className={cn('inline-flex items-center gap-1.5 text-xs font-medium', meta.textClassName)}
    >
      <span className={cn('size-2 rounded-full', meta.dotClassName)} aria-hidden />
      {meta.label}
    </span>
  )
}
