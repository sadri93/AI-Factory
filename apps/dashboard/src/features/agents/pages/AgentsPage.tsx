import type { AgentStatus } from '@/api'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Skeleton } from '@/components/ui/skeleton'
import { PageHeader } from '@/shared/components/PageHeader'
import { QueryErrorState } from '@/shared/components/QueryErrorState'

import { AgentCard } from '../components/AgentCard'
import { AgentStatusIndicator } from '../components/AgentStatusIndicator'
import { AgentTopology } from '../components/AgentTopology'
import { AgentWorkloadChart } from '../components/AgentWorkloadChart'
import { useAgents } from '../hooks/use-agents'
import { agentStatusMeta } from '../lib/agent-status'
import { buildAgentTree } from '../lib/agent-tree'

const statusOrder = Object.keys(agentStatusMeta) as AgentStatus[]

export function AgentsPage() {
  const agents = useAgents()

  return (
    <div className="space-y-6">
      <PageHeader
        title="Agents"
        description="Roles, delegation hierarchy and workload of the agents executing missions."
      />

      {agents.isPending ? (
        <div className="space-y-6" aria-busy="true" aria-label="Loading agents">
          <Skeleton className="h-72 w-full" />
          <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
            {Array.from({ length: 3 }, (_, index) => (
              <Skeleton key={index} className="h-64" />
            ))}
          </div>
        </div>
      ) : agents.isError ? (
        <QueryErrorState error={agents.error} onRetry={() => void agents.refetch()} />
      ) : (
        <>
          <Card>
            <CardHeader>
              <CardTitle>Delegation topology</CardTitle>
              <CardDescription className="flex flex-wrap gap-x-4 gap-y-1">
                {statusOrder.map((status) => {
                  const count = agents.data.items.filter((agent) => agent.status === status).length
                  return count > 0 ? (
                    <span key={status} className="inline-flex items-center gap-1">
                      <AgentStatusIndicator status={status} />
                      <span className="tabular-nums">{count}</span>
                    </span>
                  ) : null
                })}
              </CardDescription>
            </CardHeader>
            <CardContent>
              <AgentTopology roots={buildAgentTree(agents.data.items)} />
            </CardContent>
          </Card>

          <AgentWorkloadChart agents={agents.data.items} />

          <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
            {agents.data.items.map((agent) => (
              <AgentCard key={agent.id} agent={agent} />
            ))}
          </div>
        </>
      )}
    </div>
  )
}
