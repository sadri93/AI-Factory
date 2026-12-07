import { Bar, BarChart, CartesianGrid, XAxis, YAxis } from 'recharts'

import type { Agent } from '@/api'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import {
  type ChartConfig,
  ChartContainer,
  ChartLegend,
  ChartLegendContent,
  ChartTooltip,
  ChartTooltipContent,
} from '@/components/ui/chart'

const chartConfig = {
  missionsHandled: { label: 'Missions', color: 'var(--chart-1)' },
  toolCalls: { label: 'Tool calls', color: 'var(--chart-2)' },
} satisfies ChartConfig

export function AgentWorkloadChart({ agents }: { agents: Agent[] }) {
  const data = agents.map((agent) => ({
    name: agent.name,
    missionsHandled: agent.stats.missionsHandled,
    toolCalls: agent.stats.toolCalls,
  }))
  return (
    <Card>
      <CardHeader>
        <CardTitle>Workload</CardTitle>
        <CardDescription>Missions handled and tool calls per agent.</CardDescription>
      </CardHeader>
      <CardContent>
        <ChartContainer config={chartConfig} className="aspect-auto h-72 w-full">
          <BarChart data={data} layout="vertical" accessibilityLayer margin={{ left: 8 }}>
            <CartesianGrid horizontal={false} />
            <XAxis type="number" tickLine={false} axisLine={false} allowDecimals={false} />
            <YAxis type="category" dataKey="name" tickLine={false} axisLine={false} width={112} />
            <ChartTooltip content={<ChartTooltipContent />} />
            <ChartLegend content={<ChartLegendContent />} />
            <Bar dataKey="missionsHandled" fill="var(--color-missionsHandled)" radius={4} />
            <Bar dataKey="toolCalls" fill="var(--color-toolCalls)" radius={4} />
          </BarChart>
        </ChartContainer>
      </CardContent>
    </Card>
  )
}
