import { ArrowLeft } from 'lucide-react'
import { Link, useNavigate } from 'react-router'

import { Button } from '@/components/ui/button'
import { PageHeader } from '@/shared/components/PageHeader'
import { QueryErrorState } from '@/shared/components/QueryErrorState'

import { MissionForm } from '../components/MissionForm'
import { useCreateMission } from '../hooks/use-missions'

export function NewMissionPage() {
  const navigate = useNavigate()
  const createMission = useCreateMission()

  return (
    <div className="space-y-6">
      <PageHeader
        title="New mission"
        description="Brief the agents, set execution limits and launch the run."
        actions={
          <Button variant="ghost" asChild>
            <Link to="/missions">
              <ArrowLeft />
              Back to missions
            </Link>
          </Button>
        }
      />
      {createMission.isError && (
        <QueryErrorState title="The mission could not be launched" error={createMission.error} />
      )}
      <MissionForm
        isSubmitting={createMission.isPending}
        onSubmit={(input) =>
          createMission.mutate(input, {
            onSuccess: (mission) => void navigate(`/missions/${mission.id}`),
          })
        }
      />
    </div>
  )
}
