import { render, screen, fireEvent } from '@testing-library/react'
import { vi, test, expect } from 'vitest'
import Upload from './Upload'
import { uploadCsv } from '../services/api'
vi.mock('../services/api', () => ({ uploadCsv: vi.fn() }))

test('rejects unsupported selection with an actionable error', () => {
  render(<Upload onUploaded={vi.fn()} />)
  fireEvent.change(screen.getByLabelText('Choose CSV file'), {
    target: { files: [new File(['x'], 'x.txt')] },
  })
  expect(screen.getByRole('alert')).toHaveTextContent('Select a .csv file')
})

test('uploads selected CSV and reports backend errors', async () => {
  uploadCsv.mockRejectedValueOnce(new Error('Malformed CSV'))
  render(<Upload onUploaded={vi.fn()} />)
  fireEvent.change(screen.getByLabelText('Choose CSV file'), {
    target: { files: [new File(['a\n1'], 'x.csv')] },
  })
  expect(await screen.findByRole('alert')).toHaveTextContent('Malformed CSV')
})
