import { Compass, FileSearch, type LucideIcon, Network, Sparkles } from 'lucide-react'

import type { AgentRole } from '@/api'

interface AgentRoleMeta {
  label: string
  icon: LucideIcon
  /** Tailwind classes for the role accent (icon container). */
  accentClassName: string
}

export const agentRoleMeta: Record<AgentRole, AgentRoleMeta> = {
  manager: {
    label: 'Manager',
    icon: Network,
    accentClassName: 'bg-chart-1/15 text-chart-1',
  },
  discovery: {
    label: 'Discovery',
    icon: Compass,
    accentClassName: 'bg-chart-2/15 text-chart-2',
  },
  research: {
    label: 'Research',
    icon: FileSearch,
    accentClassName: 'bg-chart-3/15 text-chart-3',
  },
  analysis: {
    label: 'Analysis',
    icon: Sparkles,
    accentClassName: 'bg-chart-5/15 text-chart-5',
  },
}
