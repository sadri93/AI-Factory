import {
  Activity,
  AlertTriangle,
  ArrowLeft,
  BarChart3,
  FileText,
  Hourglass,
  Library,
  SearchX,
} from 'lucide-react'
import type { ReactNode } from 'react'
import { Link, useParams } from 'react-router'

import { ApiError, type MissionDetail } from '@/api'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import {
  Empty,
  EmptyContent,
  EmptyDescription,
  EmptyHeader,
  EmptyMedia,
  EmptyTitle,
} from '@/components/ui/empty'
import { Skeleton } from '@/components/ui/skeleton'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { elapsedSeconds, formatDateTime, formatDuration, formatLanguage } from '@/lib/format'
import { PageHeader } from '@/shared/components/PageHeader'
import { QueryErrorState } from '@/shared/components/QueryErrorState'

import { ActivityTimeline } from '../components/details/ActivityTimeline'
import { IssuesList } from '../components/details/IssuesList'
import { MissionMetricsPanel } from '../components/details/MissionMetricsPanel'
import { MissionReport } from '../components/details/MissionReport'
import { SourcesList } from '../components/details/SourcesList'
import { MissionStatusBadge } from '../components/MissionStatusBadge'
import { useMission } from '../hooks/use-missions'
import { isActiveMissionStatus } from '../lib/mission-status'

export function MissionDetailsPage() {
  const { missionId = '' } = useParams()
  const mission = useMission(missionId)

  if (mission.isPending) return <MissionDetailsSkeleton />
  if (mission.isError) {
    if (mission.error instanceof ApiError && mission.error.status === 404) {
      return (
        <Empty>
          <EmptyHeader>
            <EmptyMedia variant="icon">
              <SearchX />
            </EmptyMedia>
            <EmptyTitle>Mission not found</EmptyTitle>
            <EmptyDescription>It may have been removed or the link is incorrect.</EmptyDescription>
          </EmptyHeader>
          <EmptyContent>
            <Button asChild variant="outline">
              <Link to="/missions">Back to missions</Link>
            </Button>
          </EmptyContent>
        </Empty>
      )
    }
    return <QueryErrorState error={mission.error} onRetry={() => void mission.refetch()} />
  }

  return <MissionDetailsView mission={mission.data} />
}

function MissionDetailsView({ mission }: { mission: MissionDetail }) {
  const active = isActiveMissionStatus(mission.status)
  return (
    <div className="space-y-6">
      <Button variant="ghost" size="sm" asChild className="-ml-2">
        <Link to="/missions">
          <ArrowLeft />
          Missions
        </Link>
      </Button>
      <PageHeader
        title={mission.name}
        eyebrow={
          <div className="flex items-center gap-2">
            <MissionStatusBadge status={mission.status} />
            <span className="font-mono text-xs text-muted-foreground">{mission.id}</span>
          </div>
        }
        description={mission.objective}
      />

      <dl className="grid grid-cols-2 gap-x-6 gap-y-3 rounded-xl border bg-card p-4 text-sm sm:grid-cols-4">
        <MetaItem label="Created">{formatDateTime(mission.createdAt)}</MetaItem>
        <MetaItem label={active ? 'Elapsed' : 'Duration'}>
          {formatDuration(elapsedSeconds(mission.startedAt, mission.finishedAt))}
        </MetaItem>
        <MetaItem label="Report language">{formatLanguage(mission.language)}</MetaItem>
        <MetaItem label="Runtime">{mission.runtime}</MetaItem>
      </dl>

      <Tabs defaultValue="results" className="gap-4">
        <div className="-mx-1 overflow-x-auto overflow-y-hidden px-1 pb-1">
          <TabsList>
            <TabsTrigger value="results">
              <FileText />
              Results
            </TabsTrigger>
            <TabsTrigger value="sources">
              <Library />
              Sources ({mission.sources.length})
            </TabsTrigger>
            <TabsTrigger value="errors">
              <AlertTriangle />
              Errors ({mission.issues.length})
            </TabsTrigger>
            <TabsTrigger value="activity">
              <Activity />
              Agent activity
            </TabsTrigger>
            <TabsTrigger value="metrics">
              <BarChart3 />
              Metrics
            </TabsTrigger>
          </TabsList>
        </div>

        <TabsContent value="results">
          <div className="grid gap-6 lg:grid-cols-3">
            <Card className="lg:col-span-2">
              <CardHeader>
                <CardTitle>Report</CardTitle>
                <CardDescription>Sourced synthesis produced by the analysis agent.</CardDescription>
              </CardHeader>
              <CardContent>
                {mission.report ? (
                  <MissionReport markdown={mission.report} />
                ) : (
                  <NoReport mission={mission} />
                )}
              </CardContent>
            </Card>
            <MissionBriefCard mission={mission} />
          </div>
        </TabsContent>

        <TabsContent value="sources">
          {mission.sources.length > 0 ? (
            <SourcesList sources={mission.sources} />
          ) : (
            <EmptyTab
              icon={<Library />}
              title="No sources yet"
              description="Extracted sources will appear here with their provenance."
            />
          )}
        </TabsContent>

        <TabsContent value="errors">
          {mission.issues.length > 0 ? (
            <IssuesList issues={mission.issues} sources={mission.sources} />
          ) : (
            <EmptyTab
              icon={<AlertTriangle />}
              title="No errors reported"
              description="Failures and truncations are listed here with their stage."
            />
          )}
        </TabsContent>

        <TabsContent value="activity">
          {mission.activity.length > 0 ? (
            <ActivityTimeline activity={mission.activity} />
          ) : (
            <EmptyTab
              icon={<Hourglass />}
              title="Waiting for agents"
              description="Agent activity starts once the mission leaves the queue."
            />
          )}
        </TabsContent>

        <TabsContent value="metrics">
          <MissionMetricsPanel metrics={mission.metrics} />
        </TabsContent>
      </Tabs>
    </div>
  )
}

function MetaItem({ label, children }: { label: string; children: ReactNode }) {
  return (
    <div className="min-w-0">
      <dt className="text-xs text-muted-foreground">{label}</dt>
      <dd className="truncate font-medium">{children}</dd>
    </div>
  )
}

function NoReport({ mission }: { mission: MissionDetail }) {
  const active = isActiveMissionStatus(mission.status)
  return (
    <EmptyTab
      icon={<Hourglass />}
      title={active ? 'Report in progress' : 'No report produced'}
      description={
        active
          ? 'The report will appear here when the agents complete the mission.'
          : 'The mission ended before a report was written. See the errors tab for details.'
      }
    />
  )
}

function MissionBriefCard({ mission }: { mission: MissionDetail }) {
  return (
    <Card className="h-fit">
      <CardHeader>
        <CardTitle>Mission brief</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4 text-sm">
        <div>
          <p className="text-xs text-muted-foreground">Reference URLs</p>
          {mission.referenceUrls.length > 0 ? (
            <ul className="mt-1 space-y-1">
              {mission.referenceUrls.map((url) => (
                <li key={url} className="truncate">
                  <a
                    href={url}
                    target="_blank"
                    rel="noreferrer noopener"
                    className="hover:underline"
                  >
                    {url}
                  </a>
                </li>
              ))}
            </ul>
          ) : (
            <p className="mt-1 text-muted-foreground">None — sources discovered by the agents.</p>
          )}
        </div>
        <dl className="grid grid-cols-3 gap-2">
          <MetaItem label="Timeout">{formatDuration(mission.limits.timeoutSeconds)}</MetaItem>
          <MetaItem label="Max turns">{mission.limits.maxTurns}</MetaItem>
          <MetaItem label="Max tokens">{mission.limits.maxOutputTokens}</MetaItem>
        </dl>
      </CardContent>
    </Card>
  )
}

function EmptyTab({
  icon,
  title,
  description,
}: {
  icon: ReactNode
  title: string
  description: string
}) {
  return (
    <Empty className="border">
      <EmptyHeader>
        <EmptyMedia variant="icon">{icon}</EmptyMedia>
        <EmptyTitle>{title}</EmptyTitle>
        <EmptyDescription>{description}</EmptyDescription>
      </EmptyHeader>
    </Empty>
  )
}

function MissionDetailsSkeleton() {
  return (
    <div className="space-y-6" aria-busy="true" aria-label="Loading mission">
      <Skeleton className="h-6 w-24" />
      <Skeleton className="h-10 w-2/3" />
      <Skeleton className="h-20 w-full" />
      <Skeleton className="h-9 w-96 max-w-full" />
      <Skeleton className="h-64 w-full" />
    </div>
  )
}
