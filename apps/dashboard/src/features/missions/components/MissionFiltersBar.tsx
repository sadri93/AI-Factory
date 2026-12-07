import { Search } from 'lucide-react'

import type { MissionStatus } from '@/api'
import { Input } from '@/components/ui/input'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'

import { missionStatuses, missionStatusMeta } from '../lib/mission-status'

const ALL_STATUSES = 'all'

interface MissionFiltersBarProps {
  search: string
  status: MissionStatus | undefined
  onSearchChange: (search: string) => void
  onStatusChange: (status: MissionStatus | undefined) => void
}

export function MissionFiltersBar({
  search,
  status,
  onSearchChange,
  onStatusChange,
}: MissionFiltersBarProps) {
  return (
    <div className="flex flex-col gap-2 sm:flex-row">
      <div className="relative flex-1">
        <Search className="pointer-events-none absolute top-1/2 left-2.5 size-4 -translate-y-1/2 text-muted-foreground" />
        <Input
          type="search"
          aria-label="Search missions"
          placeholder="Search by name or objective…"
          className="pl-8"
          value={search}
          onChange={(event) => onSearchChange(event.target.value)}
        />
      </div>
      <Select
        value={status ?? ALL_STATUSES}
        onValueChange={(value) =>
          onStatusChange(value === ALL_STATUSES ? undefined : (value as MissionStatus))
        }
      >
        <SelectTrigger aria-label="Filter by status" className="w-full sm:w-44">
          <SelectValue />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value={ALL_STATUSES}>All statuses</SelectItem>
          {missionStatuses.map((value) => (
            <SelectItem key={value} value={value}>
              {missionStatusMeta[value].label}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
    </div>
  )
}
