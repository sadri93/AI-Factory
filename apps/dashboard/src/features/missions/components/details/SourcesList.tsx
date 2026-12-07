import { ExternalLink, FileWarning, Globe } from 'lucide-react'

import type { MissionSource } from '@/api'
import { Badge } from '@/components/ui/badge'
import { Card, CardContent } from '@/components/ui/card'
import { formatDateTime, formatLanguage } from '@/lib/format'
import { cn } from '@/lib/utils'

function sourceState(source: MissionSource): { label: string; className: string } {
  if (source.error) return { label: 'Failed', className: 'bg-destructive/15 text-destructive' }
  if (source.truncated) return { label: 'Truncated', className: 'bg-warning/15 text-warning' }
  return { label: 'Usable', className: 'bg-success/15 text-success' }
}

function hostname(url: string): string {
  try {
    return new URL(url).hostname
  } catch {
    return url
  }
}

export function SourcesList({ sources }: { sources: MissionSource[] }) {
  return (
    <ul className="grid gap-3 xl:grid-cols-2">
      {sources.map((source) => {
        const state = sourceState(source)
        const href = source.resolvedUrl ?? source.requestedUrl
        return (
          <li key={source.id}>
            <Card className="h-full gap-3 py-4">
              <CardContent className="space-y-3 px-4">
                <div className="flex items-start justify-between gap-3">
                  <div className="min-w-0 space-y-1">
                    <a
                      href={href}
                      target="_blank"
                      rel="noreferrer noopener"
                      className="group inline-flex items-center gap-1 font-medium hover:underline"
                    >
                      <span className="line-clamp-2">{source.title || hostname(href)}</span>
                      <ExternalLink
                        className="size-3.5 shrink-0 text-muted-foreground"
                        aria-hidden
                      />
                    </a>
                    <p className="flex items-center gap-1 truncate text-xs text-muted-foreground">
                      <Globe className="size-3 shrink-0" aria-hidden />
                      {hostname(href)}
                    </p>
                  </div>
                  <Badge variant="secondary" className={cn('border-transparent', state.className)}>
                    {state.label}
                  </Badge>
                </div>
                {source.excerpt && (
                  <blockquote className="border-l-2 border-primary/40 pl-3 text-sm text-muted-foreground italic">
                    {source.excerpt}
                  </blockquote>
                )}
                {source.error && (
                  <p className="flex items-start gap-2 text-sm text-destructive">
                    <FileWarning className="mt-0.5 size-4 shrink-0" aria-hidden />
                    {source.error}
                  </p>
                )}
                <dl className="flex flex-wrap gap-x-4 gap-y-1 text-xs text-muted-foreground">
                  {source.language && (
                    <div className="flex gap-1">
                      <dt>Language:</dt>
                      <dd>{formatLanguage(source.language)}</dd>
                    </div>
                  )}
                  <div className="flex gap-1">
                    <dt>Retrieved:</dt>
                    <dd>{formatDateTime(source.retrievedAt)}</dd>
                  </div>
                </dl>
              </CardContent>
            </Card>
          </li>
        )
      })}
    </ul>
  )
}
