import { Plus } from 'lucide-react'
import { Link } from 'react-router'

import { Button } from '@/components/ui/button'
import { Skeleton } from '@/components/ui/skeleton'
import { PageHeader } from '@/shared/components/PageHeader'
import { QueryErrorState } from '@/shared/components/QueryErrorState'

import { MissionActivityChart } from '../components/MissionActivityChart'
import { OverviewKpis } from '../components/OverviewKpis'
import { RecentMissionsCard } from '../components/RecentMissionsCard'
import { StatusBreakdownCard } from '../components/StatusBreakdownCard'
import { useOverview } from '../hooks/use-overview'

export function OverviewPage() {
  const overview = useOverview()

  return (
    <div className="space-y-6">
      <PageHeader
        title="Overview"
        description="Health of research missions and agent output at a glance."
        actions={
          <Button asChild>
            <Link to="/missions/new">
              <Plus />
              New mission
            </Link>
          </Button>
        }
      />

      {overview.isPending ? (
        <OverviewSkeleton />
      ) : overview.isError ? (
        <QueryErrorState error={overview.error} onRetry={() => void overview.refetch()} />
      ) : (
        <>
          <OverviewKpis kpis={overview.data.kpis} />
          <div className="grid gap-6 xl:grid-cols-3">
            <div className="xl:col-span-2">
              <MissionActivityChart data={overview.data.dailyActivity} />
            </div>
            <StatusBreakdownCard breakdown={overview.data.statusBreakdown} />
          </div>
          <RecentMissionsCard missions={overview.data.recentMissions} />
        </>
      )}
    </div>
  )
}

function OverviewSkeleton() {
  return (
    <div className="space-y-6" aria-busy="true" aria-label="Loading overview">
      <div className="grid grid-cols-2 gap-3 md:grid-cols-3 2xl:grid-cols-6">
        {Array.from({ length: 6 }, (_, index) => (
          <Skeleton key={index} className="h-24" />
        ))}
      </div>
      <div className="grid gap-6 xl:grid-cols-3">
        <Skeleton className="h-80 xl:col-span-2" />
        <Skeleton className="h-80" />
      </div>
    </div>
  )
}
