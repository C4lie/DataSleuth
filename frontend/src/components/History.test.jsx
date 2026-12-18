import { render, screen } from '@testing-library/react'
import { test, expect } from 'vitest'
import History from './History'

test('offers controlled downloads and explains export transformations', () => {
  render(
    <History
      dataset={{ id: 'abc' }}
      history={{
        operations: [],
        versions: [{ id: 'source', number: 0, row_count: 3 }],
      }}
    />,
  )
  expect(screen.getByText('Download current CSV')).toHaveAttribute(
    'href',
    '/api/datasets/abc/download/',
  )
  expect(screen.getByText('Download operation log')).toHaveAttribute(
    'href',
    '/api/datasets/abc/history/?download=1',
  )
  expect(screen.getByText(/Spreadsheet safety/)).toBeInTheDocument()
  expect(screen.getByText(/No cleaning operations/)).toBeInTheDocument()
})
