import { Coins, Cpu, FileText, Globe, Search, Timer } from 'lucide-react'
import { Bar, BarChart, CartesianGrid, Pie, PieChart, XAxis, YAxis } from 'recharts'

import type { MissionMetrics } from '@/api'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import {
  type ChartConfig,
  ChartContainer,
  ChartLegend,
  ChartLegendContent,
  ChartTooltip,
  ChartTooltipContent,
} from '@/components/ui/chart'
import { formatCompactNumber, formatCurrency, formatDuration, formatNumber } from '@/lib/format'
import { StatCard } from '@/shared/components/StatCard'

const tokenChartConfig = {
  tokens: { label: 'Tokens', color: 'var(--chart-1)' },
} satisfies ChartConfig

const sourceChartConfig = {
  usable: { label: 'Usable', color: 'var(--success)' },
  truncated: { label: 'Truncated', color: 'var(--warning)' },
  failed: { label: 'Failed', color: 'var(--destructive)' },
} satisfies ChartConfig

export function MissionMetricsPanel({ metrics }: { metrics: MissionMetrics }) {
  const { usage } = metrics
  const tokenData = [
    { kind: 'Input', tokens: usage.inputTokens ?? 0 },
    { kind: 'Output', tokens: usage.outputTokens ?? 0 },
    { kind: 'Reasoning', tokens: usage.reasoningTokens ?? 0 },
  ]
  const sourceData = [
    { outcome: 'usable', count: metrics.sourcesUsable - metrics.sourcesTruncated },
    { outcome: 'truncated', count: metrics.sourcesTruncated },
    { outcome: 'failed', count: metrics.sourcesFailed },
  ]
    .filter((entry) => entry.count > 0)
    .map((entry) => ({ ...entry, fill: `var(--color-${entry.outcome})` }))

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-2 gap-3 lg:grid-cols-3 2xl:grid-cols-6">
        <StatCard label="Duration" value={formatDuration(metrics.durationSeconds)} icon={Timer} />
        <StatCard
          label="LLM calls"
          value={formatNumber(usage.llmCalls)}
          hint={usage.model ?? undefined}
          icon={Cpu}
        />
        <StatCard label="Searches" value={formatNumber(metrics.searchCalls)} icon={Search} />
        <StatCard
          label="Extractions"
          value={formatNumber(metrics.extractionCalls)}
          icon={FileText}
        />
        <StatCard
          label="Candidates"
          value={formatNumber(metrics.candidates)}
          hint={`${metrics.sourcesRequested} selected`}
          icon={Globe}
        />
        <StatCard
          label="Estimated cost"
          value={formatCurrency(usage.estimatedCostUsd)}
          icon={Coins}
        />
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Token usage</CardTitle>
            <CardDescription>Tokens consumed across all LLM calls.</CardDescription>
          </CardHeader>
          <CardContent>
            <ChartContainer config={tokenChartConfig} className="aspect-auto h-56 w-full">
              <BarChart data={tokenData} accessibilityLayer>
                <CartesianGrid vertical={false} />
                <XAxis dataKey="kind" tickLine={false} axisLine={false} />
                <YAxis
                  tickLine={false}
                  axisLine={false}
                  width={44}
                  tickFormatter={(value: number) => formatCompactNumber(value)}
                />
                <ChartTooltip content={<ChartTooltipContent hideLabel />} />
                <Bar dataKey="tokens" fill="var(--color-tokens)" radius={6} />
              </BarChart>
            </ChartContainer>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Source outcomes</CardTitle>
            <CardDescription>
              {metrics.sourcesUsable} of {metrics.sourcesRequested} selected sources are usable.
            </CardDescription>
          </CardHeader>
          <CardContent>
            {sourceData.length === 0 ? (
              <p className="flex h-56 items-center justify-center text-sm text-muted-foreground">
                No source has been extracted yet.
              </p>
            ) : (
              <ChartContainer config={sourceChartConfig} className="aspect-auto h-56 w-full">
                <PieChart>
                  <ChartTooltip content={<ChartTooltipContent nameKey="outcome" hideLabel />} />
                  <Pie data={sourceData} dataKey="count" nameKey="outcome" innerRadius={50} />
                  <ChartLegend content={<ChartLegendContent nameKey="outcome" />} />
                </PieChart>
              </ChartContainer>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
