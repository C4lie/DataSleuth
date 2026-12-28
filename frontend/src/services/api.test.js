import { beforeEach, afterEach, expect, test, vi } from 'vitest'

beforeEach(() => vi.resetModules())
afterEach(() => vi.unstubAllGlobals())

test('shares one session bootstrap and sends CSRF on mutations', async () => {
  const fetch = vi.fn(async (url) => ({
    ok: true,
    json: async () =>
      url === '/api/session/'
        ? { public_mode: true, csrf_token: 'csrf-value' }
        : { datasets: [] },
  }))
  vi.stubGlobal('fetch', fetch)
  const { api } = await import('./api')
  await Promise.all([api('datasets/'), api('health/')])
  await api('datasets/example/clean/', { method: 'POST', body: '{}' })
  expect(
    fetch.mock.calls.filter(([url]) => url === '/api/session/'),
  ).toHaveLength(1)
  const mutation = fetch.mock.calls.find(([url]) => url.endsWith('/clean/'))[1]
  expect(mutation.headers.get('X-CSRFToken')).toBe('csrf-value')
  expect(mutation.credentials).toBe('same-origin')
})

test('retries a failed session bootstrap', async () => {
  const fetch = vi
    .fn()
    .mockRejectedValueOnce(new Error('offline'))
    .mockResolvedValue({ ok: true, json: async () => ({}) })
  vi.stubGlobal('fetch', fetch)
  const { api } = await import('./api')
  await expect(api('datasets/')).rejects.toThrow('offline')
  await expect(api('datasets/')).resolves.toEqual({})
})
