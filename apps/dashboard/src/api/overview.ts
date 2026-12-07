import { requestJson } from './http-client'
import { type Overview, overviewSchema } from './schemas/overview'

export function getOverview(signal?: AbortSignal): Promise<Overview> {
  return requestJson('/overview', overviewSchema, { signal })
}
