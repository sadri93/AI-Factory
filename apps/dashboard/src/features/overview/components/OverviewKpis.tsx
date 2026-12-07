import { Activity, CheckCircle2, Coins, Layers, Library, Timer } from 'lucide-react'

import type { Overview } from '@/api'
import { formatCurrency, formatDuration, formatNumber, formatPercent } from '@/lib/format'
import { StatCard } from '@/shared/components/StatCard'

export function OverviewKpis({ kpis }: { kpis: Overview['kpis'] }) {
  return (
    <div className="grid grid-cols-2 gap-3 md:grid-cols-3 2xl:grid-cols-6">
      <StatCard label="Missions" value={formatNumber(kpis.totalMissions)} icon={Layers} />
      <StatCard
        label="Active"
        value={formatNumber(kpis.activeMissions)}
        hint="Queued or running"
        icon={Activity}
      />
      <StatCard
        label="Success rate"
        value={formatPercent(kpis.successRate)}
        hint="Of finished missions"
        icon={CheckCircle2}
      />
      <StatCard
        label="Avg. duration"
        value={formatDuration(kpis.averageDurationSeconds)}
        icon={Timer}
      />
      <StatCard
        label="Usable sources"
        value={formatPercent(kpis.usableSourceRate)}
        hint="Of selected sources"
        icon={Library}
      />
      <StatCard label="Total cost" value={formatCurrency(kpis.totalCostUsd)} icon={Coins} />
    </div>
  )
}
