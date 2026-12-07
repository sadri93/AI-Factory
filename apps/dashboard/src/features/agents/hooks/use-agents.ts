import { useQuery, type UseQueryResult } from '@tanstack/react-query'

import { type AgentList, listAgents } from '@/api'
import { queryKeys } from '@/shared/query-keys'

const BUSY_AGENTS_POLL_MS = 5_000

export function useAgents(): UseQueryResult<AgentList> {
  return useQuery({
    queryKey: queryKeys.agents,
    queryFn: ({ signal }) => listAgents(signal),
    refetchInterval: (query) =>
      query.state.data?.items.some((agent) => agent.status === 'busy')
        ? BUSY_AGENTS_POLL_MS
        : false,
  })
}
