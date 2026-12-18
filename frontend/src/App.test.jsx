import { render, screen } from '@testing-library/react'
import { vi, test, expect } from 'vitest'
import App from './App'

test('connects to backend health API', async () => {
  vi.stubGlobal(
    'fetch',
    vi
      .fn()
      .mockResolvedValue({ ok: true, json: async () => ({ status: 'ok' }) }),
  )
  render(<App />)
  expect(await screen.findByText('API connected')).toBeInTheDocument()
  vi.unstubAllGlobals()
})

test('shows backend connection and recent-list failures', async () => {
  vi.stubGlobal(
    'fetch',
    vi.fn().mockRejectedValue(new Error('Connection failed')),
  )
  render(<App />)
  expect(
    await screen.findByText('API unavailable — start the backend.'),
  ).toBeInTheDocument()
  expect(await screen.findByRole('alert')).toHaveTextContent(
    'Recent datasets could not be loaded',
  )
  vi.unstubAllGlobals()
})
