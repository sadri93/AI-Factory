import { Plus, SearchX } from 'lucide-react'
import { useDeferredValue } from 'react'
import { Link, useSearchParams } from 'react-router'

import { type MissionStatus, missionStatusSchema } from '@/api'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
import { Empty, EmptyDescription, EmptyHeader, EmptyMedia, EmptyTitle } from '@/components/ui/empty'
import { Skeleton } from '@/components/ui/skeleton'
import { PageHeader } from '@/shared/components/PageHeader'
import { QueryErrorState } from '@/shared/components/QueryErrorState'

import { MissionFiltersBar } from '../components/MissionFiltersBar'
import { MissionsTable } from '../components/MissionsTable'
import { useMissions } from '../hooks/use-missions'

function readStatus(value: string | null): MissionStatus | undefined {
  const parsed = missionStatusSchema.safeParse(value)
  return parsed.success ? parsed.data : undefined
}

export function MissionsHistoryPage() {
  const [searchParams, setSearchParams] = useSearchParams()
  const search = searchParams.get('q') ?? ''
  const status = readStatus(searchParams.get('status'))
  const deferredSearch = useDeferredValue(search)
  const missions = useMissions({ status, search: deferredSearch || undefined })

  const updateParam = (key: 'q' | 'status', value: string | undefined): void => {
    setSearchParams(
      (current) => {
        const next = new URLSearchParams(current)
        if (value) next.set(key, value)
        else next.delete(key)
        return next
      },
      { replace: true },
    )
  }

  return (
    <div className="space-y-6">
      <PageHeader
        title="Missions"
        description="History of research missions and their outcomes."
        actions={
          <Button asChild>
            <Link to="/missions/new">
              <Plus />
              New mission
            </Link>
          </Button>
        }
      />

      <MissionFiltersBar
        search={search}
        status={status}
        onSearchChange={(value) => updateParam('q', value)}
        onStatusChange={(value) => updateParam('status', value)}
      />

      <Card className="py-0">
        <CardContent className="px-0">
          {missions.isPending ? (
            <div className="space-y-3 p-4">
              {Array.from({ length: 6 }, (_, index) => (
                <Skeleton key={index} className="h-10 w-full" />
              ))}
            </div>
          ) : missions.isError ? (
            <div className="p-4">
              <QueryErrorState error={missions.error} onRetry={() => void missions.refetch()} />
            </div>
          ) : missions.data.items.length === 0 ? (
            <Empty>
              <EmptyHeader>
                <EmptyMedia variant="icon">
                  <SearchX />
                </EmptyMedia>
                <EmptyTitle>No missions found</EmptyTitle>
                <EmptyDescription>
                  Adjust the filters or launch a new mission to get started.
                </EmptyDescription>
              </EmptyHeader>
            </Empty>
          ) : (
            <MissionsTable missions={missions.data.items} />
          )}
        </CardContent>
      </Card>
      {missions.data && (
        <p className="text-xs text-muted-foreground">
          {missions.data.total} mission{missions.data.total === 1 ? '' : 's'}
        </p>
      )}
    </div>
  )
}
