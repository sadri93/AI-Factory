import { Bar, BarChart, CartesianGrid, XAxis, YAxis } from 'recharts'

import type { DailyActivity } from '@/api'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import {
  type ChartConfig,
  ChartContainer,
  ChartLegend,
  ChartLegendContent,
  ChartTooltip,
  ChartTooltipContent,
} from '@/components/ui/chart'
import { formatShortDate } from '@/lib/format'

const chartConfig = {
  succeeded: { label: 'Succeeded', color: 'var(--success)' },
  partial: { label: 'Partial', color: 'var(--warning)' },
  failed: { label: 'Failed', color: 'var(--destructive)' },
} satisfies ChartConfig

export function MissionActivityChart({ data }: { data: DailyActivity[] }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Mission outcomes</CardTitle>
        <CardDescription>
          Finished missions per day over the last {data.length} days.
        </CardDescription>
      </CardHeader>
      <CardContent>
        <ChartContainer config={chartConfig} className="aspect-auto h-64 w-full">
          <BarChart data={data} accessibilityLayer>
            <CartesianGrid vertical={false} />
            <XAxis
              dataKey="date"
              tickLine={false}
              axisLine={false}
              tickMargin={8}
              minTickGap={16}
              tickFormatter={(value: string) => formatShortDate(value)}
            />
            <YAxis allowDecimals={false} tickLine={false} axisLine={false} width={28} />
            <ChartTooltip
              content={
                <ChartTooltipContent labelFormatter={(value) => formatShortDate(String(value))} />
              }
            />
            <ChartLegend content={<ChartLegendContent />} />
            <Bar dataKey="succeeded" stackId="outcome" fill="var(--color-succeeded)" />
            <Bar dataKey="partial" stackId="outcome" fill="var(--color-partial)" />
            <Bar
              dataKey="failed"
              stackId="outcome"
              fill="var(--color-failed)"
              radius={[4, 4, 0, 0]}
            />
          </BarChart>
        </ChartContainer>
      </CardContent>
    </Card>
  )
}
