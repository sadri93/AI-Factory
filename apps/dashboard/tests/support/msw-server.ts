import { setupServer } from 'msw/node'

/** Shared MSW server; each test installs the handlers it needs. */
export const server = setupServer()
