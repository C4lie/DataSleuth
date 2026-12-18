import { render, screen } from '@testing-library/react'
import { vi, test, expect } from 'vitest'
import App from './App'

test('connects to backend health API', async () => {
  vi.stubGlobal('fetch', vi.fn().mockResolvedValue({ ok: true, json: async () => ({ status: 'ok' }) }))
  render(<App />)
  expect(await screen.findByText('API connected')).toBeInTheDocument()
  vi.unstubAllGlobals()
})
