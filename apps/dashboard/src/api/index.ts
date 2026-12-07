/**
 * Public surface of the dashboard API layer.
 *
 * Features import exclusively from `@/api`. The schemas are provisional dashboard
 * view models: they will be replaced by clients generated from the public API's
 * OpenAPI specification (e.g. with Orval) without changing feature code.
 */
export { ApiError } from './http-client'
export { apiConfig } from './config'
export { createMission, getMission, listMissions } from './missions'
export { listAgents } from './agents'
export { getOverview } from './overview'
export * from './hermes'
export * from './schemas/mission'
export * from './schemas/agent'
export * from './schemas/overview'
