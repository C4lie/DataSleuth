import { act, renderHook } from '@testing-library/react'
import { beforeEach, expect, test, vi } from 'vitest'
import useDataset from './useDataset'
import { api } from '../services/api'

vi.mock('../services/api', () => ({ api: vi.fn() }))
beforeEach(() => vi.clearAllMocks())

function responseFor(path, version) {
  if (path.endsWith('/profile/')) return { source_version: version }
  if (path.endsWith('/issues/'))
    return { source_version: version, findings: [] }
  if (path.endsWith('/recommendations/'))
    return { source_version: version, recommendations: [] }
  return { source_version: version, operations: [], versions: [] }
}

test('rejects history from a different version without showing partial results', async () => {
  api.mockImplementation(async (path) =>
    responseFor(path, path.endsWith('/history/') ? 'older' : 'current'),
  )
  const { result } = renderHook(() => useDataset())
  await act(async () => {
    await expect(result.current.loadDataset({ id: 'one' })).rejects.toThrow(
      'dataset changed while loading',
    )
  })
  expect(result.current.profile).toBeNull()
  expect(result.current.loading).toBe(false)
})

test('a late response cannot replace the dataset opened after it', async () => {
  let finishFirst
  const firstResponse = new Promise((resolve) => {
    finishFirst = resolve
  })
  api.mockImplementation(async (path) => {
    if (path.includes('/first/')) {
      await firstResponse
      return responseFor(path, 'v1')
    }
    return responseFor(path, 'v2')
  })
  const { result } = renderHook(() => useDataset())
  let firstLoad
  act(() => {
    firstLoad = result.current.loadDataset({ id: 'first' })
  })
  await act(async () => {
    await result.current.loadDataset({ id: 'second' })
  })
  await act(async () => {
    finishFirst()
    await firstLoad
  })
  expect(result.current.dataset.id).toBe('second')
  expect(result.current.profile.source_version).toBe('v2')
  expect(result.current.loading).toBe(false)
})
