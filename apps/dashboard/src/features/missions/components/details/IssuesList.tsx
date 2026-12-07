import { AlertTriangle, CircleX } from 'lucide-react'

import type { MissionIssue, MissionSource } from '@/api'
import { Badge } from '@/components/ui/badge'
import { formatDateTime } from '@/lib/format'
import { cn } from '@/lib/utils'

const stageLabels: Record<MissionIssue['stage'], string> = {
  runtime: 'Runtime',
  search: 'Search',
  extraction: 'Extraction',
  report: 'Report',
}

interface IssuesListProps {
  issues: MissionIssue[]
  sources: MissionSource[]
}

export function IssuesList({ issues, sources }: IssuesListProps) {
  const sourcesById = new Map(sources.map((source) => [source.id, source]))
  return (
    <ul className="divide-y rounded-xl border bg-card">
      {issues.map((issue) => {
        const isError = issue.severity === 'error'
        const Icon = isError ? CircleX : AlertTriangle
        const source = issue.sourceId ? sourcesById.get(issue.sourceId) : undefined
        return (
          <li key={issue.id} className="flex gap-3 p-4">
            <Icon
              className={cn(
                'mt-0.5 size-4 shrink-0',
                isError ? 'text-destructive' : 'text-warning',
              )}
              aria-label={isError ? 'Error' : 'Warning'}
            />
            <div className="min-w-0 flex-1 space-y-1">
              <div className="flex flex-wrap items-center gap-2">
                <Badge variant="outline">{stageLabels[issue.stage]}</Badge>
                <span className="text-xs text-muted-foreground">
                  {formatDateTime(issue.occurredAt)}
                </span>
              </div>
              <p className="text-sm">{issue.message}</p>
              {source && (
                <p className="truncate text-xs text-muted-foreground">
                  Source: {source.title || source.requestedUrl}
                </p>
              )}
            </div>
          </li>
        )
      })}
    </ul>
  )
}
