import { useQuery, type UseQueryResult } from '@tanstack/react-query'

import { getOverview, type Overview } from '@/api'
import { queryKeys } from '@/shared/query-keys'

const ACTIVE_OVERVIEW_POLL_MS = 5_000

export function useOverview(): UseQueryResult<Overview> {
  return useQuery({
    queryKey: queryKeys.overview,
    queryFn: ({ signal }) => getOverview(signal),
    refetchInterval: (query) =>
      (query.state.data?.kpis.activeMissions ?? 0) > 0 ? ACTIVE_OVERVIEW_POLL_MS : false,
  })
}
