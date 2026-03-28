import { Activity, DollarSign, Fuel, TrendingUp } from 'lucide-react'
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from '@/components/ui/card'

const KPI_CARDS = [
  {
    title: 'Active Rigs',
    value: '—',
    description: 'Currently operational',
    icon: Activity,
  },
  {
    title: 'Monthly Revenue',
    value: '—',
    description: 'Current month SAR',
    icon: DollarSign,
  },
  {
    title: 'Utilization Rate',
    value: '—',
    description: 'Fleet average',
    icon: TrendingUp,
  },
  {
    title: 'Fuel Consumption',
    value: '—',
    description: 'Monthly total (L)',
    icon: Fuel,
  },
] as const

export function DashboardIndex() {
  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-semibold tracking-tight">Dashboard</h2>
        <p className="text-muted-foreground">
          Welcome to Abraj Insight Engine
        </p>
      </div>

      {/* KPI Cards */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {KPI_CARDS.map((kpi) => (
          <Card key={kpi.title}>
            <CardHeader className="flex flex-row items-center justify-between pb-2">
              <CardDescription>{kpi.title}</CardDescription>
              <kpi.icon className="size-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <CardTitle className="text-2xl font-bold">{kpi.value}</CardTitle>
              <p className="text-xs text-muted-foreground mt-1">{kpi.description}</p>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Placeholder chart area */}
      <div className="grid gap-4 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Revenue Trend</CardTitle>
            <CardDescription>Monthly revenue across all rigs</CardDescription>
          </CardHeader>
          <CardContent className="h-64 flex items-center justify-center text-muted-foreground">
            Chart placeholder — connect to API in Phase 2
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle>Utilization Overview</CardTitle>
            <CardDescription>Fleet utilization by rig</CardDescription>
          </CardHeader>
          <CardContent className="h-64 flex items-center justify-center text-muted-foreground">
            Chart placeholder — connect to API in Phase 2
          </CardContent>
        </Card>
      </div>

      {/* Recent activity placeholder */}
      <Card>
        <CardHeader>
          <CardTitle>Recent Activity</CardTitle>
          <CardDescription>Latest data imports and system events</CardDescription>
        </CardHeader>
        <CardContent className="text-sm text-muted-foreground">
          No activity yet — data will populate after API integration.
        </CardContent>
      </Card>
    </div>
  )
}
