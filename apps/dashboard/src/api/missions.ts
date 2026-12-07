import { requestJson } from './http-client'
import {
  type CreateMissionInput,
  type MissionDetail,
  type MissionFilters,
  type MissionList,
  missionDetailSchema,
  missionListSchema,
} from './schemas/mission'

export function listMissions(
  filters: MissionFilters = {},
  signal?: AbortSignal,
): Promise<MissionList> {
  const params = new URLSearchParams()
  if (filters.status) params.set('status', filters.status)
  if (filters.search?.trim()) params.set('search', filters.search.trim())
  const query = params.size > 0 ? `?${params.toString()}` : ''
  return requestJson(`/missions${query}`, missionListSchema, { signal })
}

export function getMission(missionId: string, signal?: AbortSignal): Promise<MissionDetail> {
  return requestJson(`/missions/${encodeURIComponent(missionId)}`, missionDetailSchema, { signal })
}

export function createMission(input: CreateMissionInput): Promise<MissionDetail> {
  return requestJson('/missions', missionDetailSchema, { method: 'POST', body: input })
}
