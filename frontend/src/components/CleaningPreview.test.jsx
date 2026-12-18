import { render, screen, fireEvent } from '@testing-library/react'
import { vi, test, expect, beforeAll } from 'vitest'
import CleaningPreview from './CleaningPreview'

beforeAll(() => {
  HTMLDialogElement.prototype.showModal = function () {
    this.open = true
  }
  HTMLDialogElement.prototype.close = function () {
    this.open = false
  }
})
const preview = {
  operation: 'fill_numeric_median',
  column: 'age',
  affected_rows: 1,
  rows_before: 3,
  rows_after: 3,
  null_count_before: 1,
  null_count_after: 0,
  sample_changes: [
    { data_row_number: 2, before: { age: '' }, after: { age: '30' } },
  ],
}

test('requires a separate confirm action and allows cancellation', () => {
  const confirm = vi.fn(),
    cancel = vi.fn()
  render(
    <CleaningPreview
      preview={preview}
      onConfirm={confirm}
      onCancel={cancel}
      busy={false}
    />,
  )
  expect(screen.getByRole('dialog')).toBeInTheDocument()
  expect(confirm).not.toHaveBeenCalled()
  expect(screen.getByText('age: 30')).toBeInTheDocument()
  fireEvent.click(screen.getByText('Cancel'))
  expect(cancel).toHaveBeenCalledOnce()
  fireEvent.click(screen.getByText('Confirm and create cleaned copy'))
  expect(confirm).toHaveBeenCalledOnce()
})

test('no-op previews cannot be applied', () => {
  render(
    <CleaningPreview
      preview={{ ...preview, affected_rows: 0 }}
      onConfirm={vi.fn()}
      onCancel={vi.fn()}
    />,
  )
  expect(screen.getByText('Confirm and create cleaned copy')).toBeDisabled()
})
