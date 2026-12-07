import type { ReactNode } from 'react'
import { Link } from 'react-router'

import type { Agent } from '@/api'
import { Badge } from '@/components/ui/badge'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Progress } from '@/components/ui/progress'
import { formatDuration, formatNumber, formatPercent, formatRelativeTime } from '@/lib/format'
import { cn } from '@/lib/utils'
import { agentRoleMeta } from '@/shared/agent-roles'

import { AgentStatusIndicator } from './AgentStatusIndicator'

export function AgentCard({ agent }: { agent: Agent }) {
  const role = agentRoleMeta[agent.role]
  const { stats } = agent
  return (
    <Card className="h-full">
      <CardHeader>
        <div className="flex items-start gap-3">
          <span
            className={cn(
              'flex size-10 shrink-0 items-center justify-center rounded-lg',
              role.accentClassName,
            )}
          >
            <role.icon className="size-5" aria-hidden />
          </span>
          <div className="min-w-0 flex-1 space-y-1">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <CardTitle>{agent.name}</CardTitle>
              <AgentStatusIndicator status={agent.status} />
            </div>
            <CardDescription>{agent.description}</CardDescription>
          </div>
        </div>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="space-y-1.5">
          <div className="flex justify-between text-xs">
            <span className="text-muted-foreground">Success rate</span>
            <span className="font-medium tabular-nums">{formatPercent(stats.successRate)}</span>
          </div>
          <Progress
            value={(stats.successRate ?? 0) * 100}
            aria-label={`${agent.name} success rate`}
          />
        </div>
        <dl className="grid grid-cols-3 gap-2 text-sm">
          <Stat label="Missions">{formatNumber(stats.missionsHandled)}</Stat>
          <Stat label="Tool calls">{formatNumber(stats.toolCalls)}</Stat>
          <Stat label="Avg. time">{formatDuration(stats.averageDurationSeconds)}</Stat>
        </dl>
        <div className="flex flex-wrap gap-1.5">
          {agent.tools.map((tool) => (
            <Badge key={tool} variant="outline" className="font-mono text-[0.7rem]">
              {tool}
            </Badge>
          ))}
        </div>
        <p className="text-xs text-muted-foreground">
          {agent.model ?? 'No model'} · active {formatRelativeTime(stats.lastActiveAt)}
          {agent.currentMissionId && (
            <>
              {' · on '}
              <Link
                to={`/missions/${agent.currentMissionId}`}
                className="font-mono text-primary hover:underline"
              >
                {agent.currentMissionId}
              </Link>
            </>
          )}
        </p>
      </CardContent>
    </Card>
  )
}

function Stat({ label, children }: { label: string; children: ReactNode }) {
  return (
    <div>
      <dt className="text-xs text-muted-foreground">{label}</dt>
      <dd className="font-medium tabular-nums">{children}</dd>
    </div>
  )
}
