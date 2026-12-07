import { ArrowRight } from 'lucide-react'
import { Link } from 'react-router'

import type { MissionSummary } from '@/api'
import { Button } from '@/components/ui/button'
import {
  Card,
  CardAction,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from '@/components/ui/card'
import { MissionStatusBadge } from '@/features/missions'
import { formatRelativeTime } from '@/lib/format'

export function RecentMissionsCard({ missions }: { missions: MissionSummary[] }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Recent missions</CardTitle>
        <CardDescription>Latest launched missions.</CardDescription>
        <CardAction>
          <Button variant="ghost" size="sm" asChild>
            <Link to="/missions">
              View all
              <ArrowRight />
            </Link>
          </Button>
        </CardAction>
      </CardHeader>
      <CardContent className="px-2">
        <ul>
          {missions.map((mission) => (
            <li key={mission.id}>
              <Link
                to={`/missions/${mission.id}`}
                className="flex items-center gap-3 rounded-lg px-2 py-2.5 hover:bg-muted/60"
              >
                <div className="min-w-0 flex-1">
                  <p className="truncate text-sm font-medium">{mission.name}</p>
                  <p className="text-xs text-muted-foreground">
                    {formatRelativeTime(mission.createdAt)} · {mission.sourcesUsable}/
                    {mission.sourcesRequested} sources
                  </p>
                </div>
                <MissionStatusBadge status={mission.status} />
              </Link>
            </li>
          ))}
        </ul>
      </CardContent>
    </Card>
  )
}
