import type { MissionStatus } from '@/api'
import { Badge } from '@/components/ui/badge'
import { cn } from '@/lib/utils'

import { missionStatusMeta } from '../lib/mission-status'

export function MissionStatusBadge({ status }: { status: MissionStatus }) {
  const meta = missionStatusMeta[status]
  return (
    <Badge variant="secondary" className={cn('gap-1.5 border-transparent', meta.badgeClassName)}>
      <span className={cn('size-1.5 rounded-full', meta.dotClassName)} aria-hidden />
      {meta.label}
    </Badge>
  )
}
