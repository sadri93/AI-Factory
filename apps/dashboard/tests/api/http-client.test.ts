import { delay } from 'msw'
import { HttpResponse, http } from 'msw/http'
import { describe, expect, it } from 'vitest'
import { z } from 'zod'

import { ApiError } from '@/api'
import { requestJson } from '@/api/http-client'

import { server } from '../support/msw-server'

const pingSchema = z.object({ ok: z.boolean() })

describe('requestJson', () => {
  it('returns the payload validated against the schema', async () => {
    server.use(http.get('*/api/ping', () => HttpResponse.json({ ok: true, extra: 'ignored' })))

    await expect(requestJson('/ping', pingSchema)).resolves.toEqual({ ok: true })
  })

  it('surfaces the server error message with the HTTP status', async () => {
    server.use(
      http.get('*/api/ping', () =>
        HttpResponse.json({ message: 'Mission not found' }, { status: 404 }),
      ),
    )

    const error = await requestJson('/ping', pingSchema).catch((caught: unknown) => caught)

    expect(error).toBeInstanceOf(ApiError)
    expect(error).toMatchObject({ message: 'Mission not found', status: 404 })
  })

  it('rejects payloads that do not match the expected contract', async () => {
    server.use(http.get('*/api/ping', () => HttpResponse.json({ ok: 'yes' })))

    await expect(requestJson('/ping', pingSchema)).rejects.toMatchObject({
      name: 'ApiError',
      message: 'Unexpected response format',
    })
  })

  it('sends JSON bodies for write requests', async () => {
    let received: unknown
    server.use(
      http.post('*/api/ping', async ({ request }) => {
        received = await request.json()
        return HttpResponse.json({ ok: true }, { status: 201 })
      }),
    )

    await requestJson('/ping', pingSchema, { method: 'POST', body: { name: 'Mission' } })

    expect(received).toEqual({ name: 'Mission' })
  })

  it('reports requests exceeding the timeout', async () => {
    server.use(
      http.get('*/api/ping', async () => {
        await delay(200)
        return HttpResponse.json({ ok: true })
      }),
    )

    await expect(requestJson('/ping', pingSchema, { timeoutMs: 20 })).rejects.toMatchObject({
      name: 'ApiError',
      message: 'Request timed out after 20 ms',
      status: null,
    })
  })
})
