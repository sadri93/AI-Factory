import type { z } from 'zod'

import { apiConfig, apiUrl } from './config'

export class ApiError extends Error {
  readonly status: number | null
  readonly details: unknown

  constructor(message: string, status: number | null, details?: unknown) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.details = details
  }
}

export interface RequestOptions {
  method?: 'GET' | 'POST' | 'PUT' | 'PATCH' | 'DELETE'
  baseUrl?: string
  headers?: Record<string, string>
  body?: unknown
  signal?: AbortSignal
  timeoutMs?: number
}

/**
 * Performs a JSON request and validates the response against `schema`.
 * Network, timeout, HTTP status and payload failures surface as an `ApiError`;
 * cancellations requested through `signal` propagate as the original abort error.
 */
export async function requestJson<TSchema extends z.ZodType>(
  path: string,
  schema: TSchema,
  options: RequestOptions = {},
): Promise<z.output<TSchema>> {
  const {
    method = 'GET',
    baseUrl,
    headers,
    body,
    signal,
    timeoutMs = apiConfig.timeoutMs,
  } = options
  const timeoutSignal = AbortSignal.timeout(timeoutMs)

  const toRequestError = (error: unknown): unknown => {
    if (timeoutSignal.aborted) {
      return new ApiError(`Request timed out after ${timeoutMs} ms`, null, error)
    }
    // Caller cancellations (e.g. TanStack Query unmounts) propagate unchanged.
    return signal?.aborted ? error : new ApiError('Network request failed', null, error)
  }

  let response: Response
  try {
    response = await fetch(apiUrl(path, baseUrl), {
      method,
      headers: {
        Accept: 'application/json',
        ...(body === undefined ? {} : { 'Content-Type': 'application/json' }),
        ...headers,
      },
      body: body === undefined ? undefined : JSON.stringify(body),
      signal: signal ? AbortSignal.any([signal, timeoutSignal]) : timeoutSignal,
    })
  } catch (error) {
    throw toRequestError(error)
  }

  if (!response.ok) {
    throw new ApiError(await readErrorMessage(response), response.status)
  }

  let payload: unknown
  try {
    payload = await response.json()
  } catch (error) {
    if (timeoutSignal.aborted || signal?.aborted) throw toRequestError(error)
    payload = undefined
  }
  const parsed = schema.safeParse(payload)
  if (!parsed.success) {
    throw new ApiError('Unexpected response format', response.status, parsed.error.issues)
  }
  return parsed.data
}

async function readErrorMessage(response: Response): Promise<string> {
  const fallback = `Request failed with status ${response.status}`
  try {
    const payload: unknown = await response.json()
    if (
      typeof payload === 'object' &&
      payload !== null &&
      'message' in payload &&
      typeof payload.message === 'string'
    ) {
      return payload.message
    }
    if (typeof payload === 'object' && payload !== null && 'error' in payload) {
      const { error } = payload
      if (
        typeof error === 'object' &&
        error !== null &&
        'message' in error &&
        typeof error.message === 'string'
      )
        return error.message
    }
  } catch {
    // The error body is optional and may not be JSON.
  }
  return fallback
}
