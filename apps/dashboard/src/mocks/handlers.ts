import { delay } from 'msw'
import { type HttpHandler, HttpResponse, http } from 'msw/http'

import { apiConfig, createMissionInputSchema, missionFiltersSchema } from '@/api'

import { createAgents } from './data/agents'
import type { MockMissionStore } from './mission-store'
import { buildOverview } from './overview'

export interface HandlerOptions {
  store: MockMissionStore
  /** Artificial latency that makes loading states visible during development. */
  latencyMs?: number
}

const endpoint = (path: string): string => `${apiConfig.baseUrl}${path}`

export function createHandlers({ store, latencyMs = 0 }: HandlerOptions): HttpHandler[] {
  const simulateLatency = async (): Promise<void> => {
    if (latencyMs > 0) await delay(latencyMs)
  }

  return [
    http.get(endpoint('/overview'), async () => {
      await simulateLatency()
      return HttpResponse.json(buildOverview(store.listAll(), store.now()))
    }),

    http.get(endpoint('/missions'), async ({ request }) => {
      await simulateLatency()
      const params = new URL(request.url).searchParams
      const filters = missionFiltersSchema.safeParse({
        status: params.get('status') ?? undefined,
        search: params.get('search') ?? undefined,
      })
      if (!filters.success) {
        return HttpResponse.json({ message: 'Invalid mission filters' }, { status: 400 })
      }
      const items = store.list(filters.data)
      return HttpResponse.json({ items, total: items.length })
    }),

    http.post(endpoint('/missions'), async ({ request }) => {
      await simulateLatency()
      const input = createMissionInputSchema.safeParse(await request.json().catch(() => null))
      if (!input.success) {
        return HttpResponse.json(
          { message: 'Invalid mission', issues: input.error.issues },
          { status: 422 },
        )
      }
      return HttpResponse.json(store.create(input.data), { status: 201 })
    }),

    http.get(endpoint('/missions/:missionId'), async ({ params }) => {
      await simulateLatency()
      const mission = store.get(String(params.missionId))
      return mission
        ? HttpResponse.json(mission)
        : HttpResponse.json({ message: 'Mission not found' }, { status: 404 })
    }),

    http.get(endpoint('/agents'), async () => {
      await simulateLatency()
      const active = store
        .listAll()
        .find((mission) => mission.status === 'running' || mission.status === 'queued')
      return HttpResponse.json({ items: createAgents(store.now(), active?.id ?? null) })
    }),
  ]
}
