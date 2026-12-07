import type { RouteObject } from 'react-router'

import { AppLayout } from './layout/AppLayout'
import { AppLoadingScreen, NotFoundPage, RouteErrorPage } from './RoutePages'

/** Feature pages are code-split so that charts and forms load only when visited. */
export const appRoutes: RouteObject[] = [
  {
    path: '/',
    element: <AppLayout />,
    errorElement: <RouteErrorPage />,
    hydrateFallbackElement: <AppLoadingScreen />,
    children: [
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
          Component: (await import('@/features/missions/pages/MissionDetailsPage'))
            .MissionDetailsPage,
        }),
      },
      {
        path: 'agents',
        lazy: async () => ({
          Component: (await import('@/features/agents/pages/AgentsPage')).AgentsPage,
        }),
      },
      { path: '*', element: <NotFoundPage /> },
    ],
  },
]
