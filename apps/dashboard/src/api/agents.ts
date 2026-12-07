import { requestJson } from './http-client'
import { type AgentList, agentListSchema } from './schemas/agent'

export function listAgents(signal?: AbortSignal): Promise<AgentList> {
  return requestJson('/agents', agentListSchema, { signal })
}
