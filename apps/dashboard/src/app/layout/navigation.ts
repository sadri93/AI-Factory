import { Bot, LayoutDashboard, ListChecks, type LucideIcon } from 'lucide-react'

export interface NavigationItem {
  to: string
  label: string
  icon: LucideIcon
  /** Only highlight the item on an exact path match. */
  end?: boolean
}

export const navigationItems: NavigationItem[] = [
  { to: '/', label: 'Overview', icon: LayoutDashboard, end: true },
  { to: '/missions', label: 'Missions', icon: ListChecks },
  { to: '/agents', label: 'Agents', icon: Bot },
]
