import { createBrowserRouter, RouterProvider } from 'react-router'

import { AppProviders } from './AppProviders'
import { createQueryClient } from './query-client'
import { appRoutes } from './routes'

const queryClient = createQueryClient()
const router = createBrowserRouter(appRoutes, { basename: import.meta.env.BASE_URL })

export function App() {
  return (
    <AppProviders queryClient={queryClient}>
      <RouterProvider router={router} />
    </AppProviders>
  )
}
