import { describe, expect, it } from 'vitest'

import type { Agent } from '@/api'
import { buildAgentTree } from '@/features/agents/lib/agent-tree'
import { createAgents } from '@/mocks/data/agents'

const agent = (id: string, parentId: string | null): Agent => {
  const template = createAgents(new Date('2026-12-07T12:00:00.000Z'), null)[0]
  if (!template) throw new Error('Agent fixtures must not be empty')
  return { ...template, id, name: id, parentId }
}

describe('buildAgentTree', () => {
  it('nests agents under their parent and keeps orphans as roots', () => {
    const tree = buildAgentTree([
      agent('manager', null),
      agent('discovery', 'manager'),
      agent('worker', 'discovery'),
      agent('orphan', 'unknown-parent'),
    ])

    expect(tree.map((node) => node.agent.id)).toEqual(['manager', 'orphan'])
    expect(tree[0]?.children.map((node) => node.agent.id)).toEqual(['discovery'])
    expect(tree[0]?.children[0]?.children.map((node) => node.agent.id)).toEqual(['worker'])
  })
})
