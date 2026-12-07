import { CheckCircle2, CircleX, Loader2 } from 'lucide-react'

import type { AgentActivity } from '@/api'
import { Badge } from '@/components/ui/badge'
import { formatDateTime, formatDuration } from '@/lib/format'
import { cn } from '@/lib/utils'
import { agentRoleMeta } from '@/shared/agent-roles'

const statusIcons: Record<
  AgentActivity['status'],
  { icon: typeof Loader2; className: string; label: string }
> = {
  completed: { icon: CheckCircle2, className: 'text-success', label: 'Completed' },
  failed: { icon: CircleX, className: 'text-destructive', label: 'Failed' },
  running: { icon: Loader2, className: 'animate-spin text-info', label: 'In progress' },
}

function AgentContribution({ activity }: { activity: AgentActivity[] }) {
  const byAgent = new Map<
    string,
    { name: string; role: AgentActivity['agentRole']; count: number }
  >()
  for (const event of activity) {
    const current = byAgent.get(event.agentId)
    if (current) current.count += 1
    else byAgent.set(event.agentId, { name: event.agentName, role: event.agentRole, count: 1 })
  }
  return (
    <div className="flex flex-wrap gap-2">
      {[...byAgent.entries()].map(([agentId, agent]) => {
        const meta = agentRoleMeta[agent.role]
        return (
          <span
            key={agentId}
            className="inline-flex items-center gap-2 rounded-full border bg-card py-1 pr-3 pl-1 text-xs"
          >
            <span
              className={cn(
                'flex size-5 items-center justify-center rounded-full',
                meta.accentClassName,
              )}
            >
              <meta.icon className="size-3" aria-hidden />
            </span>
            {agent.name}
            <span className="text-muted-foreground tabular-nums">{agent.count}</span>
          </span>
        )
      })}
    </div>
  )
}

export function ActivityTimeline({ activity }: { activity: AgentActivity[] }) {
  return (
    <div className="space-y-4">
      <AgentContribution activity={activity} />
      <ol className="relative space-y-1 border-l pl-6">
        {activity.map((event) => {
          const role = agentRoleMeta[event.agentRole]
          const status = statusIcons[event.status]
          return (
            <li key={event.id} className="relative rounded-lg p-2 hover:bg-muted/50">
              <span
                className={cn(
                  'absolute top-2.5 -left-[2.3rem] flex size-6 items-center justify-center rounded-full ring-4 ring-background',
                  role.accentClassName,
                )}
              >
                <role.icon className="size-3.5" aria-hidden />
              </span>
              <div className="flex flex-wrap items-center gap-x-2 gap-y-1">
                <span className="text-sm font-medium">{event.agentName}</span>
                {event.toolName && (
                  <Badge variant="outline" className="font-mono text-[0.7rem]">
                    {event.toolName}
                  </Badge>
                )}
                <status.icon
                  className={cn('ml-auto size-4', status.className)}
                  aria-label={status.label}
                />
              </div>
              <p className="text-sm text-muted-foreground">{event.summary}</p>
              <p className="text-xs text-muted-foreground">
                {formatDateTime(event.startedAt)}
                {event.durationMs !== null && ` · ${formatDuration(event.durationMs / 1000)}`}
              </p>
            </li>
          )
        })}
      </ol>
    </div>
  )
}
