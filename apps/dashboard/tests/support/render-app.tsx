import { QueryClient } from '@tanstack/react-query'
import { render, type RenderResult } from '@testing-library/react'
import userEvent, { type UserEvent } from '@testing-library/user-event'
import { createMemoryRouter, RouterProvider } from 'react-router'

import { AppProviders } from '@/app/AppProviders'
import { appRoutes } from '@/app/routes'

interface RenderAppResult extends RenderResult {
  user: UserEvent
  router: ReturnType<typeof createMemoryRouter>
}

/** Renders the full application (routes, providers) at `path`. */
export function renderApp(path: string): RenderAppResult {
  const router = createMemoryRouter(appRoutes, { initialEntries: [path] })
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  const user = userEvent.setup()
  const result = render(
    <AppProviders queryClient={queryClient}>
      <RouterProvider router={router} />
    </AppProviders>,
  )
  return { ...result, user, router }
}
