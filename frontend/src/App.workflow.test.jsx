import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import { vi, test, expect, beforeAll } from 'vitest'
import App from './App'
import { api, uploadCsv } from './services/api'

vi.mock('./services/api', () => ({
  api: vi.fn(),
  uploadCsv: vi.fn(),
  session: vi.fn().mockResolvedValue({ public_mode: false }),
}))
vi.mock('./components/Charts', () => ({
  default: () => <p>Distribution charts</p>,
}))
beforeAll(() => {
  HTMLDialogElement.prototype.showModal = function () {
    this.open = true
  }
  HTMLDialogElement.prototype.close = function () {
    this.open = false
  }
})

test('upload through preview and explicit confirmation refreshes version and history', async () => {
  let applied = false
  const dataset = {
    id: 'dataset',
    original_filename: 'example.csv',
    file_size: 15,
  }
  const issue = {
    id: 'missing',
    column: 'age',
    issue_type: 'missing_values',
    severity: 'medium',
    count: 1,
    percentage: 50,
    explanation: 'One value is missing',
    evidence: { data_row_numbers: [2] },
  }
  api.mockImplementation(async (path, options) => {
    const version = applied ? 'v1' : 'v0'
    if (path === 'health/') return { status: 'ok' }
    if (path === 'datasets/') return { datasets: [] }
    if (path.endsWith('preview-clean/'))
      return {
        operation: 'fill_numeric_median',
        column: 'age',
        preview_token: 'signed',
        affected_rows: 1,
        rows_before: 2,
        rows_after: 2,
        null_count_before: 1,
        null_count_after: 0,
        sample_changes: [
          { data_row_number: 2, before: { age: '' }, after: { age: '30' } },
        ],
      }
    if (path.endsWith('/clean/')) {
      expect(JSON.parse(options.body)).toEqual({
        operation: 'fill_numeric_median',
        column: 'age',
        parameters: {},
        source_version: 'v0',
        preview_token: 'signed',
        confirmed: true,
      })
      applied = true
      return { ...dataset, version_number: 1 }
    }
    if (path.endsWith('/profile/'))
      return {
        source_version: version,
        row_count: 2,
        column_count: 1,
        memory_bytes: 10,
        duplicate_row_count: 0,
        columns: [{ name: 'age', type: 'numeric' }],
        preview: [{ age: '30' }],
      }
    if (path.endsWith('/issues/'))
      return { source_version: version, findings: applied ? [] : [issue] }
    if (path.endsWith('/recommendations/'))
      return {
        source_version: version,
        recommendations: [
          {
            issue_reference: 'missing',
            operation: 'fill_numeric_median',
            column: 'age',
            parameters: {},
            label: 'Fill with median',
            reason: 'Robust baseline',
            assumptions: 'Representative sample',
            risk: 'Bias',
            expected_impact: 'One row',
          },
        ],
      }
    if (path.endsWith('/history/'))
      return { source_version: version, operations: [], versions: [] }
    throw new Error(`Unexpected endpoint ${path}`)
  })
  uploadCsv.mockResolvedValue(dataset)
  render(<App />)
  await waitFor(() =>
    expect(screen.getByLabelText('Choose CSV file')).toBeEnabled(),
  )
  fireEvent.change(screen.getByLabelText('Choose CSV file'), {
    target: { files: [new File(['age\n30\nNA'], 'example.csv')] },
  })
  await screen.findByText('Review findings')
  fireEvent.click(screen.getByText('Review findings'))
  fireEvent.click(screen.getByText('Inspect finding'))
  expect(screen.getByText(/Representative sample/)).toBeInTheDocument()
  fireEvent.click(screen.getByText('Preview operation'))
  await screen.findByRole('dialog')
  expect(applied).toBe(false)
  fireEvent.click(screen.getByText('Confirm and create cleaned copy'))
  await screen.findByText('Version 1 created. Your original file is unchanged.')
  expect(applied).toBe(true)
  fireEvent.click(screen.getByRole('button', { name: 'Export & history' }))
  await waitFor(() =>
    expect(screen.getByText('Download current CSV')).toHaveAttribute(
      'href',
      '/api/datasets/dataset/download/',
    ),
  )
})
