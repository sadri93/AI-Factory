import {
  keepPreviousData,
  useMutation,
  useQuery,
  useQueryClient,
  type UseMutationResult,
  type UseQueryResult,
} from '@tanstack/react-query'

import {
  type CreateMissionInput,
  createMission,
  getMission,
  listMissions,
  type MissionDetail,
  type MissionFilters,
  type MissionList,
} from '@/api'
import { queryKeys } from '@/shared/query-keys'

import { isActiveMissionStatus } from '../lib/mission-status'

/** Refresh cadence while a mission is still queued or running. */
export const ACTIVE_MISSION_POLL_MS = 2_000

export function useMissions(filters: MissionFilters): UseQueryResult<MissionList> {
  return useQuery({
    queryKey: queryKeys.missions.list(filters),
    queryFn: ({ signal }) => listMissions(filters, signal),
    placeholderData: keepPreviousData,
    refetchInterval: (query) =>
      query.state.data?.items.some((mission) => isActiveMissionStatus(mission.status))
        ? ACTIVE_MISSION_POLL_MS
        : false,
  })
}

export function useMission(missionId: string): UseQueryResult<MissionDetail> {
  return useQuery({
    queryKey: queryKeys.missions.detail(missionId),
    queryFn: ({ signal }) => getMission(missionId, signal),
    refetchInterval: (query) =>
      query.state.data && isActiveMissionStatus(query.state.data.status)
        ? ACTIVE_MISSION_POLL_MS
        : false,
  })
}

export function useCreateMission(): UseMutationResult<MissionDetail, Error, CreateMissionInput> {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: createMission,
    onSuccess: (mission) => {
      queryClient.setQueryData(queryKeys.missions.detail(mission.id), mission)
      for (const queryKey of [queryKeys.missions.all, queryKeys.overview, queryKeys.agents]) {
        void queryClient.invalidateQueries({ queryKey, refetchType: 'active' })
      }
    },
  })
}
