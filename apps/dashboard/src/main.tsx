import './index.css'

import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'

import { App } from './app/App'
import { isMockingEnabled } from './lib/env'

async function bootstrap(): Promise<void> {
  if (isMockingEnabled()) {
    const { startMockWorker } = await import('./mocks/browser')
    await startMockWorker()
  }
  const container = document.getElementById('root')
  if (!container) throw new Error('Root element #root is missing from index.html')
  createRoot(container).render(
    <StrictMode>
      <App />
    </StrictMode>,
  )
}

void bootstrap()
