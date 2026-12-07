import { Link } from 'react-router'

import type { Agent } from '@/api'
import { cn } from '@/lib/utils'
import { agentRoleMeta } from '@/shared/agent-roles'

import type { AgentNode } from '../lib/agent-tree'
import { AgentStatusIndicator } from './AgentStatusIndicator'

function AgentNodeCard({ agent }: { agent: Agent }) {
  const role = agentRoleMeta[agent.role]
  const busy = agent.status === 'busy'
  return (
    <div
      className={cn(
        'w-48 rounded-xl border bg-card p-3 text-left shadow-xs transition-shadow',
        busy && 'border-primary/60 ring-2 ring-primary/20',
      )}
    >
      <div className="flex items-center gap-2">
        <span
          className={cn(
            'flex size-8 shrink-0 items-center justify-center rounded-lg',
            role.accentClassName,
          )}
        >
          <role.icon className="size-4" aria-hidden />
        </span>
        <div className="min-w-0">
          <p className="truncate text-sm font-medium">{agent.name}</p>
          <p className="text-xs text-muted-foreground">{role.label}</p>
        </div>
      </div>
      <div className="mt-3 flex items-center justify-between gap-2">
        <AgentStatusIndicator status={agent.status} />
        {agent.currentMissionId && (
          <Link
            to={`/missions/${agent.currentMissionId}`}
            className="truncate font-mono text-[0.7rem] text-primary hover:underline"
          >
            {agent.currentMissionId}
          </Link>
        )}
      </div>
    </div>
  )
}

function AgentBranch({ node }: { node: AgentNode }) {
  return (
    <li>
      <AgentNodeCard agent={node.agent} />
      {node.children.length > 0 && (
        <ul>
          {node.children.map((child) => (
            <AgentBranch key={child.agent.id} node={child} />
          ))}
        </ul>
      )}
    </li>
  )
}

/** Delegation hierarchy rendered as an organisation chart (connectors are drawn in CSS). */
export function AgentTopology({ roots }: { roots: AgentNode[] }) {
  return (
    <div className="overflow-x-auto pb-2">
      <ul className="agent-tree mx-auto w-max" aria-label="Agent delegation hierarchy">
        {roots.map((node) => (
          <AgentBranch key={node.agent.id} node={node} />
        ))}
      </ul>
    </div>
  )
}
