import { Link } from 'react-router'

import type { MissionSummary } from '@/api'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table'
import {
  elapsedSeconds,
  formatCurrency,
  formatDuration,
  formatLanguage,
  formatRelativeTime,
} from '@/lib/format'

import { MissionStatusBadge } from './MissionStatusBadge'

export function MissionsTable({ missions }: { missions: MissionSummary[] }) {
  return (
    <Table>
      <TableHeader>
        <TableRow>
          <TableHead className="w-[45%]">Mission</TableHead>
          <TableHead>Status</TableHead>
          <TableHead className="hidden md:table-cell">Language</TableHead>
          <TableHead className="hidden lg:table-cell">Created</TableHead>
          <TableHead className="hidden md:table-cell">Duration</TableHead>
          <TableHead className="hidden sm:table-cell">Sources</TableHead>
          <TableHead className="hidden text-right xl:table-cell">Cost</TableHead>
        </TableRow>
      </TableHeader>
      <TableBody>
        {missions.map((mission) => (
          <TableRow key={mission.id} className="relative">
            <TableCell className="max-w-0 whitespace-normal">
              <Link
                to={`/missions/${mission.id}`}
                className="font-medium after:absolute after:inset-0 hover:underline focus-visible:outline-none"
              >
                {mission.name}
              </Link>
              <p className="truncate text-xs text-muted-foreground">{mission.objective}</p>
            </TableCell>
            <TableCell>
              <MissionStatusBadge status={mission.status} />
            </TableCell>
            <TableCell className="hidden md:table-cell">
              {formatLanguage(mission.language)}
            </TableCell>
            <TableCell className="hidden text-muted-foreground lg:table-cell">
              {formatRelativeTime(mission.createdAt)}
            </TableCell>
            <TableCell className="hidden tabular-nums md:table-cell">
              {formatDuration(elapsedSeconds(mission.startedAt, mission.finishedAt))}
            </TableCell>
            <TableCell className="hidden tabular-nums sm:table-cell">
              {mission.sourcesUsable}/{mission.sourcesRequested}
            </TableCell>
            <TableCell className="hidden text-right tabular-nums xl:table-cell">
              {formatCurrency(mission.estimatedCostUsd)}
            </TableCell>
          </TableRow>
        ))}
      </TableBody>
    </Table>
  )
}
