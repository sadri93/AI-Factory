import { Factory, FlaskConical, Plus } from 'lucide-react'
import { Link, NavLink } from 'react-router'

import { Button } from '@/components/ui/button'
import { cn } from '@/lib/utils'
import { isHermesEnabled, isMockingEnabled } from '@/lib/env'

import { navigationItems } from './navigation'

interface SidebarContentProps {
  onNavigate?: () => void
}

export function SidebarContent({ onNavigate }: SidebarContentProps) {
  return (
    <div className="flex h-full flex-col gap-6 p-4">
      <Link to="/" onClick={onNavigate} className="flex items-center gap-2 px-2">
        <span className="flex size-8 items-center justify-center rounded-lg bg-primary text-primary-foreground">
          <Factory className="size-4" aria-hidden />
        </span>
        <span className="font-semibold tracking-tight">AI Factory</span>
      </Link>

      <Button asChild className="justify-start">
        <Link to="/missions/new" onClick={onNavigate}>
          <Plus />
          New mission
        </Link>
      </Button>

      {!isHermesEnabled() && (
        <nav aria-label="Main navigation">
          <ul className="space-y-1">
            {navigationItems.map(({ to, label, icon: Icon, end }) => (
              <li key={to}>
                <NavLink
                  to={to}
                  end={end}
                  onClick={onNavigate}
                  className={({ isActive }) =>
                    cn(
                      'flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium text-sidebar-foreground/80 transition-colors hover:bg-sidebar-accent hover:text-sidebar-accent-foreground',
                      isActive && 'bg-sidebar-accent text-sidebar-accent-foreground',
                    )
                  }
                >
                  <Icon className="size-4" aria-hidden />
                  {label}
                </NavLink>
              </li>
            ))}
          </ul>
        </nav>
      )}

      {isMockingEnabled() && (
        <div className="mt-auto flex items-start gap-2 rounded-lg border border-dashed p-3 text-xs text-muted-foreground">
          <FlaskConical className="mt-0.5 size-3.5 shrink-0" aria-hidden />
          <p>Demo mode: data is served by a mock API (MSW).</p>
        </div>
      )}
    </div>
  )
}

export function AppSidebar() {
  return (
    <aside className="sticky top-0 hidden h-svh w-64 shrink-0 border-r bg-sidebar lg:block">
      <SidebarContent />
    </aside>
  )
}
