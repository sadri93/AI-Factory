import { afterEach, expect, it, vi } from 'vitest'

import { subscribeToHermesRun } from '@/api'

afterEach(() => vi.unstubAllGlobals())

it('delivers the native failure diagnostic and closes the terminal event stream', () => {
  const close = vi.fn()
  const stream: { onmessage?: (message: MessageEvent<string>) => void; close: () => void } = {
    close,
  }
  vi.stubGlobal(
    'EventSource',
    class {
      constructor() {
        return stream
      }
    },
  )
  const onActivity = vi.fn()
  const onSettled = vi.fn()
  subscribeToHermesRun('run_012345678901234567890123456789ab', onActivity, onSettled)

  const error = 'HTTP 429: Rate limit exceeded: free-models-per-day'
  stream.onmessage?.(
    new MessageEvent('message', {
      data: JSON.stringify({ event: 'run.failed', timestamp: 1796663972, error }),
    }),
  )
  expect(onSettled).toHaveBeenCalledWith(expect.objectContaining({ event: 'run.failed', error }))
  expect(onActivity).not.toHaveBeenCalled()
  expect(close).toHaveBeenCalledOnce()
})
