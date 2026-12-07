import type { MissionFilters } from '@/api'

/** Centralised TanStack Query keys so features can invalidate each other's data without coupling. */
export const queryKeys = {
  overview: ['overview'] as const,
  agents: ['agents'] as const,
  missions: {
    all: ['missions'] as const,
    list: (filters: MissionFilters) => ['missions', 'list', filters] as const,
    detail: (missionId: string) => ['missions', 'detail', missionId] as const,
  },
}
