/** Mock API (MSW) is enabled unless explicitly disabled with `VITE_ENABLE_MOCKS=false`. */
export function isMockingEnabled(): boolean {
  return !isHermesEnabled() && import.meta.env.VITE_ENABLE_MOCKS !== 'false'
}

export function isHermesEnabled(): boolean {
  return import.meta.env.VITE_ENABLE_HERMES === 'true'
}
