import type { Overview } from '@/api'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { missionStatusMeta } from '@/features/missions'
import { formatPercent } from '@/lib/format'
import { cn } from '@/lib/utils'

export function StatusBreakdownCard({ breakdown }: { breakdown: Overview['statusBreakdown'] }) {
  const total = breakdown.reduce((sum, entry) => sum + entry.count, 0)
  return (
    <Card>
      <CardHeader>
        <CardTitle>Status breakdown</CardTitle>
        <CardDescription>All missions by current status.</CardDescription>
      </CardHeader>
      <CardContent>
        <ul className="space-y-4">
          {breakdown.map(({ status, count }) => {
            const meta = missionStatusMeta[status]
            const share = total > 0 ? count / total : 0
            return (
              <li key={status} className="space-y-1.5">
                <div className="flex items-center justify-between text-sm">
                  <span className="flex items-center gap-2">
                    <span className={cn('size-2 rounded-full', meta.dotClassName)} aria-hidden />
                    {meta.label}
                  </span>
                  <span className="text-muted-foreground tabular-nums">
                    {count} · {formatPercent(share)}
                  </span>
                </div>
                <div className="h-1.5 overflow-hidden rounded-full bg-muted">
                  <div
                    className={cn('h-full rounded-full', meta.dotClassName)}
                    style={{ width: `${share * 100}%` }}
                  />
                </div>
              </li>
            )
          })}
        </ul>
      </CardContent>
    </Card>
  )
}
