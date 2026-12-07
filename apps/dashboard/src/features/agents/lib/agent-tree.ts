import type { Agent } from '@/api'

export interface AgentNode {
  agent: Agent
  children: AgentNode[]
}

/**
 * Builds the delegation hierarchy from the flat agent list.
 * Agents whose parent is unknown are treated as roots so that none is hidden.
 */
export function buildAgentTree(agents: Agent[]): AgentNode[] {
  const nodes = new Map<string, AgentNode>(
    agents.map((agent) => [agent.id, { agent, children: [] }]),
  )
  const roots: AgentNode[] = []
  for (const node of nodes.values()) {
    const parent = node.agent.parentId ? nodes.get(node.agent.parentId) : undefined
    if (parent && parent !== node) parent.children.push(node)
    else roots.push(node)
  }
  return roots
}
