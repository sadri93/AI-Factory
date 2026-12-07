import { screen, waitFor, within } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import { ACTIVE_DEMO_MISSION_ID } from '@/mocks/demo-store'

import { CREATED_MISSION_ID, installMockApi } from '../support/mock-api'
import { renderApp } from '../support/render-app'

describe('overview', () => {
  it('summarises missions and links to the most recent ones', async () => {
    installMockApi()
    renderApp('/')

    expect(await screen.findByText('Recent missions')).toBeInTheDocument()
    const missionsKpi = screen.getByText('Missions', { selector: 'p' }).parentElement
    expect(missionsKpi).toHaveTextContent('19')
    expect(
      screen.getByRole('link', { name: /Reproducible Python dependency installs/ }),
    ).toHaveAttribute('href', '/missions/msn-0018')
  })
})

describe('mission history', () => {
  it('filters the table by search text', async () => {
    installMockApi()
    const { user } = renderApp('/missions')

    expect(await screen.findByText('19 missions')).toBeInTheDocument()
    await user.type(screen.getByRole('searchbox', { name: 'Search missions' }), 'soil')

    await waitFor(() => expect(screen.getByText('2 missions')).toBeInTheDocument())
    const rows = within(screen.getByRole('table')).getAllByRole('link')
    expect(rows.every((row) => row.textContent?.includes('soil'))).toBe(true)
  })

  it('applies the status filter from the URL', async () => {
    installMockApi()
    renderApp('/missions?status=failed')

    expect(await screen.findByText('2 missions')).toBeInTheDocument()
    const table = screen.getByRole('table')
    expect(within(table).getAllByText('Failed')).toHaveLength(2)
    expect(within(table).queryByText('Succeeded')).not.toBeInTheDocument()
  })
})

describe('mission details', () => {
  it('shows the report, sources, errors and agent activity of a mission', async () => {
    installMockApi()
    const { user } = renderApp('/missions/msn-0015')

    expect(
      await screen.findByRole('heading', { level: 1, name: 'Battery recycling processes' }),
    ).toBeInTheDocument()
    expect(screen.getByRole('heading', { name: 'Limitations' })).toBeInTheDocument()

    await user.click(screen.getByRole('tab', { name: 'Sources (3)' }))
    expect(await screen.findByText('Energy balance of smelting routes')).toBeInTheDocument()

    await user.click(screen.getByRole('tab', { name: 'Errors (2)' }))
    expect(
      await screen.findByText('Extraction failed: the server responded with HTTP 403.'),
    ).toBeInTheDocument()

    await user.click(screen.getByRole('tab', { name: 'Agent activity' }))
    expect(await screen.findByText('Wrote the sourced Markdown report.')).toBeInTheDocument()
  })

  it('explains when a mission does not exist', async () => {
    installMockApi()
    renderApp('/missions/msn-unknown')

    expect(await screen.findByText('Mission not found')).toBeInTheDocument()
  })
})

describe('mission creation', () => {
  it('validates the brief before sending it', async () => {
    installMockApi()
    const { user, router } = renderApp('/missions/new')

    await user.click(await screen.findByRole('button', { name: 'Launch mission' }))

    expect(screen.getByText('Name is required')).toBeInTheDocument()
    expect(screen.getByLabelText('Name')).toHaveAttribute('aria-invalid', 'true')
    expect(router.state.location.pathname).toBe('/missions/new')
  })

  it('launches a mission and opens its details page', async () => {
    const store = installMockApi()
    const { user, router } = renderApp('/missions/new')

    await user.type(await screen.findByLabelText('Name'), 'Coastal erosion monitoring')
    await user.type(
      screen.getByLabelText('Objective'),
      'Compare satellite and drone based monitoring methods.',
    )
    await user.click(screen.getByRole('button', { name: 'Launch mission' }))

    expect(
      await screen.findByRole('heading', { level: 1, name: 'Coastal erosion monitoring' }),
    ).toBeInTheDocument()
    expect(router.state.location.pathname).toBe(`/missions/${CREATED_MISSION_ID}`)
    expect(screen.getByText('Queued')).toBeInTheDocument()
    expect(store.get(CREATED_MISSION_ID)?.limits.maxTurns).toBe(6)
  })
})

describe('agents', () => {
  it('renders the delegation hierarchy with live status', async () => {
    installMockApi()
    renderApp('/agents')

    const hierarchy = await screen.findByRole('list', { name: 'Agent delegation hierarchy' })
    expect(within(hierarchy).getByText('Mission manager')).toBeInTheDocument()
    expect(within(hierarchy).getByText('Search worker B')).toBeInTheDocument()
    expect(
      within(hierarchy).getAllByRole('link', { name: ACTIVE_DEMO_MISSION_ID }).length,
    ).toBeGreaterThan(0)
  })
})

describe('theme', () => {
  it('switches to dark mode and remembers the choice', async () => {
    installMockApi()
    const { user } = renderApp('/agents')

    await user.click(await screen.findByRole('button', { name: 'Change theme' }))
    await user.click(await screen.findByRole('menuitem', { name: 'Dark' }))

    expect(document.documentElement).toHaveClass('dark')
    expect(localStorage.getItem('ai-factory-theme')).toBe('dark')
  })
})
