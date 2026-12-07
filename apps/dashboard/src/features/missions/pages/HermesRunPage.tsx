import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useEffect, useState } from 'react'
import { useParams } from 'react-router'

import {
  getHermesRun,
  stopHermesRun,
  subscribeToHermesRun,
  type HermesActivity,
  type HermesRunUpdate,
} from '@/api'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { formatDuration } from '@/lib/format'
import { PageHeader } from '@/shared/components/PageHeader'
import { QueryErrorState } from '@/shared/components/QueryErrorState'

import { MissionReport } from '../components/details/MissionReport'

const stoppable = new Set([
  'queued',
  'running',
  'waiting_for_approval',
  'waiting_for_clarification',
])
const active = (status: string) => stoppable.has(status) || status === 'stopping'

export function HermesRunPage() {
  const { missionId = '' } = useParams()
  return <HermesRun key={missionId} id={missionId} />
}

function HermesRun({ id }: { id: string }) {
  const client = useQueryClient()
  const [activity, setActivity] = useState<HermesActivity[]>([])
  const [outcome, setOutcome] = useState<HermesRunUpdate>()
  const run = useQuery({
    queryKey: ['hermes-run', id],
    queryFn: ({ signal }) => getHermesRun(id, signal),
    staleTime: 0,
    refetchInterval: ({ state }) => (state.data && active(state.data.status) ? 2500 : false),
  })
  const stop = useMutation({
    mutationFn: () => stopHermesRun(id),
    onSettled: () => run.refetch(),
  })

  const runAvailable = Boolean(run.data)
  useEffect(() => {
    if (!runAvailable) return
    return subscribeToHermesRun(
      id,
      (entry) => {
        setActivity((current) =>
          current.some(({ seq }) => seq === entry.seq) ? current : [...current, entry],
        )
      },
      (settlement) => {
        setOutcome(settlement)
        void client.invalidateQueries({ queryKey: ['hermes-run', id] })
      },
    )
  }, [client, id, runAvailable])

  if (!run.data) {
    return run.isError ? (
      <QueryErrorState
        title="Unable to load the Hermes run"
        error={run.error}
        onRetry={() => void run.refetch()}
      />
    ) : (
      <p role="status">Loading mission…</p>
    )
  }

  const { status, output, error, created_at, updated_at, runtime, usage } = run.data
  const partial = run.data.partial ?? outcome?.partial
  const finishedAt = outcome?.timestamp ?? updated_at
  const diagnostic =
    error ||
    outcome?.error ||
    (status === 'failed' && !partial
      ? output || 'The gateway returned no diagnostic for this run.'
      : null)
  const report = status === 'completed' || partial ? output : null

  return (
    <div className="space-y-6">
      <PageHeader
        title="Hermes mission"
        description={id}
        actions={
          stoppable.has(status) && (
            <Button variant="outline" disabled={stop.isPending} onClick={() => stop.mutate()}>
              Stop mission
            </Button>
          )
        }
      />
      <div
        className="flex flex-wrap items-center gap-3 text-sm text-muted-foreground"
        role="status"
      >
        <Badge>{partial ? 'Partial' : status.replaceAll('_', ' ')}</Badge>
        {runtime?.model && <span>{runtime.model}</span>}
        {usage?.total_tokens !== undefined && (
          <span>{usage.total_tokens.toLocaleString()} tokens</span>
        )}
        {!active(status) &&
          status !== 'unknown' &&
          created_at != null &&
          finishedAt != null &&
          finishedAt >= created_at && <span>{formatDuration(finishedAt - created_at)}</span>}
      </div>
      {run.isError && (
        <QueryErrorState
          title="Unable to refresh the Hermes run"
          error={run.error}
          onRetry={() => void run.refetch()}
        />
      )}
      {stop.isError && <QueryErrorState title="Unable to stop the mission" error={stop.error} />}
      {diagnostic && (
        <QueryErrorState title="Hermes reported an issue" error={new Error(diagnostic)} />
      )}
      {status === 'unknown' && <p>The gateway could not determine the outcome of this run.</p>}
      {report && (
        <Card>
          <CardHeader>
            <CardTitle>Hermes response</CardTitle>
          </CardHeader>
          <CardContent>
            <MissionReport markdown={report} />
          </CardContent>
        </Card>
      )}
      {activity.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Activity</CardTitle>
          </CardHeader>
          <CardContent>
            <ol className="space-y-2 text-sm">
              {activity.map((entry) => (
                <li key={entry.seq}>{describeActivity(entry)}</li>
              ))}
            </ol>
          </CardContent>
        </Card>
      )}
    </div>
  )
}

function describeActivity({ event, tool, error, status }: HermesActivity): string {
  switch (event) {
    case 'tool.started':
      return `${tool ?? 'Tool'} started`
    case 'tool.completed':
      return `${tool ?? 'Tool'} ${error ? 'reported an error' : 'completed'}`
    case 'subagent.start':
      return 'Hermes delegated work to a subagent'
    case 'subagent.complete':
      return `Subagent result: ${status ?? 'completed'}`
    case 'replay.truncated':
      return 'Earlier activity is no longer available'
  }
}
