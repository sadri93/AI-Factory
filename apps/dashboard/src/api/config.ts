const DEFAULT_API_BASE_URL = '/api'
const DEFAULT_TIMEOUT_MS = 15_000

function readBaseUrl(): string {
  const configured = import.meta.env.VITE_API_BASE_URL?.trim()
  return (configured || DEFAULT_API_BASE_URL).replace(/\/+$/, '')
}

export const apiConfig = {
  baseUrl: readBaseUrl(),
  timeoutMs: DEFAULT_TIMEOUT_MS,
} as const

/** Builds an absolute endpoint URL so requests behave identically in browsers and tests. */
export function apiUrl(path: string, baseUrl = apiConfig.baseUrl): string {
  return new URL(`${baseUrl}${path}`, globalThis.location?.origin).toString()
}
