import { render, screen, fireEvent } from '@testing-library/react'
import { test, expect } from 'vitest'
import Findings from './Findings'

test('shows finding evidence on request and supports empty states', () => {
  const { rerender } = render(
    <Findings
      findings={[
        {
          id: '1',
          issue_type: 'numeric_outlier',
          severity: 'low',
          column: 'age',
          count: 1,
          percentage: 5,
          explanation: 'Unusual does not mean wrong',
          evidence: { upper_bound: 90 },
        },
      ]}
    />,
  )
  fireEvent.click(screen.getByText('Inspect finding'))
  expect(
    screen.getByRole('heading', { name: 'low severity findings' }),
  ).toBeInTheDocument()
  expect(screen.getByText(/upper bound/)).toBeInTheDocument()
  rerender(<Findings />)
  expect(screen.getByText(/does not guarantee/)).toBeInTheDocument()
})
