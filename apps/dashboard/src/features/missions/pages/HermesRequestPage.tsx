import { useMutation } from '@tanstack/react-query'
import { useRef, useState } from 'react'
import { useNavigate } from 'react-router'

import { launchHermesRun } from '@/api'
import { Button } from '@/components/ui/button'
import { Label } from '@/components/ui/label'
import { Textarea } from '@/components/ui/textarea'
import { PageHeader } from '@/shared/components/PageHeader'
import { QueryErrorState } from '@/shared/components/QueryErrorState'

export function HermesRequestPage() {
  const navigate = useNavigate()
  const [objective, setObjective] = useState('')
  const previous = useRef<{ input: string; key: string } | null>(null)
  const launch = useMutation({
    mutationFn: ({ input, key }: { input: string; key: string }) => launchHermesRun(input, key),
    onSuccess: ({ run_id }) => void navigate(`/missions/${run_id}`),
  })

  return (
    <div className="max-w-3xl space-y-6">
      <PageHeader title="New mission" description="Describe the research you want Hermes to run." />
      {launch.isError && (
        <QueryErrorState title="Unable to launch the mission" error={launch.error} />
      )}
      <form
        className="space-y-4"
        onSubmit={(event) => {
          event.preventDefault()
          const input = objective.trim()
          if (!input || launch.isPending) return
          const submission =
            previous.current?.input === input
              ? previous.current
              : { input, key: crypto.randomUUID() }
          previous.current = submission
          launch.mutate(submission)
        }}
      >
        <Label htmlFor="hermes-objective">Research request</Label>
        <Textarea
          id="hermes-objective"
          rows={8}
          required
          maxLength={12000}
          value={objective}
          disabled={launch.isPending}
          onChange={(event) => setObjective(event.target.value)}
        />
        <Button type="submit" disabled={!objective.trim() || launch.isPending}>
          {launch.isPending ? 'Launching…' : 'Launch mission'}
        </Button>
      </form>
    </div>
  )
}
