import type { MissionStatus } from '@/api'

interface MissionStatusMeta {
  label: string
  badgeClassName: string
  dotClassName: string
}

export const missionStatusMeta: Record<MissionStatus, MissionStatusMeta> = {
  queued: {
    label: 'Queued',
    badgeClassName: 'bg-muted text-muted-foreground',
    dotClassName: 'bg-muted-foreground',
  },
  running: {
    label: 'Running',
    badgeClassName: 'bg-info/15 text-info',
    dotClassName: 'bg-info animate-pulse',
  },
  succeeded: {
    label: 'Succeeded',
    badgeClassName: 'bg-success/15 text-success',
    dotClassName: 'bg-success',
  },
  partial: {
    label: 'Partial',
    badgeClassName: 'bg-warning/15 text-warning',
    dotClassName: 'bg-warning',
  },
  failed: {
    label: 'Failed',
    badgeClassName: 'bg-destructive/15 text-destructive',
    dotClassName: 'bg-destructive',
  },
  timed_out: {
    label: 'Timed out',
    badgeClassName: 'bg-destructive/10 text-destructive',
    dotClassName: 'bg-destructive/70',
  },
}

export const missionStatuses = Object.keys(missionStatusMeta) as MissionStatus[]

export function isActiveMissionStatus(status: MissionStatus): boolean {
  return status === 'queued' || status === 'running'
}
