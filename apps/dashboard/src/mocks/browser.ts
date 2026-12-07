import { createDemoStore } from './demo-store'
import { createHandlers } from './handlers'

const DEV_LATENCY_MS = 350

/** Starts the MSW service worker that serves the mock API in the browser. */
export async function startMockWorker(): Promise<void> {
  const { setupWorker } = await import('msw/browser')
  const store = createDemoStore(() => new Date())
  const worker = setupWorker(...createHandlers({ store, latencyMs: DEV_LATENCY_MS }))
  await worker.start({
    onUnhandledFrame: 'bypass',
    quiet: true,
    serviceWorker: { url: `${import.meta.env.BASE_URL}mockServiceWorker.js` },
  })
}
