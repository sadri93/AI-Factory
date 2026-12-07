import { Navigate, type RouteObject } from 'react-router'

import { isHermesEnabled } from '@/lib/env'

import { AppLayout } from './layout/AppLayout'
import { AppLoadingScreen, NotFoundPage, RouteErrorPage } from './RoutePages'

const hermesRoutes: RouteObject[] = [
  { index: true, element: <Navigate to="/missions/new" replace /> },
  {
    path: 'missions/new',
    lazy: async () => ({
      Component: (await import('@/features/missions/pages/HermesRequestPage')).HermesRequestPage,
    }),
  },
  {
    path: 'missions/:missionId',
    lazy: async () => ({
      Component: (await import('@/features/missions/pages/HermesRunPage')).HermesRunPage,
    }),
  },
]

const demoRoutes: RouteObject[] = [
  {
    index: true,
    lazy: async () => ({
      Component: (await import('@/features/overview/pages/OverviewPage')).OverviewPage,
    }),
  },
  {
    path: 'missions',
    lazy: async () => ({
      Component: (await import('@/features/missions/pages/MissionsHistoryPage'))
        .MissionsHistoryPage,
    }),
  },
  {
    path: 'missions/new',
    lazy: async () => ({
      Component: (await import('@/features/missions/pages/NewMissionPage')).NewMissionPage,
    }),
  },
  {
    path: 'missions/:missionId',
    lazy: async () => ({
      Component: (await import('@/features/missions/pages/MissionDetailsPage')).MissionDetailsPage,
    }),
  },
  {
    path: 'agents',
    lazy: async () => ({
      Component: (await import('@/features/agents/pages/AgentsPage')).AgentsPage,
    }),
  },
]

/** Feature pages are code-split so that charts and forms load only when visited. */
export const appRoutes: RouteObject[] = [
  {
    path: '/',
    element: <AppLayout />,
    errorElement: <RouteErrorPage />,
    hydrateFallbackElement: <AppLoadingScreen />,
    children: [
      ...(isHermesEnabled() ? hermesRoutes : demoRoutes),
      { path: '*', element: <NotFoundPage /> },
    ],
  },
]
