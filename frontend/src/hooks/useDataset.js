import { useRef, useState } from 'react'
import { api } from '../services/api'

const EMPTY_WORKSPACE = {
  dataset: null,
  profile: null,
  findings: [],
  recommendations: [],
  history: null,
}

export default function useDataset() {
  const [workspace, setWorkspace] = useState(EMPTY_WORKSPACE)
  const [loading, setLoading] = useState(false)
  const requestId = useRef(0)

  async function loadDataset(dataset) {
    const currentRequest = ++requestId.current
    setWorkspace({ ...EMPTY_WORKSPACE, dataset })
    setLoading(true)
    try {
      const [profile, issues, recommendations, history] = await Promise.all(
        ['profile', 'issues', 'recommendations', 'history'].map((endpoint) =>
          api(`datasets/${dataset.id}/${endpoint}/`),
        ),
      )
      if (currentRequest !== requestId.current) return null
      const version = profile.source_version
      if (
        [issues, recommendations, history].some(
          (result) => result.source_version !== version,
        )
      ) {
        throw new Error(
          'The dataset changed while loading. Reload it to continue.',
        )
      }
      const currentDataset = { ...dataset, source_version: version }
      setWorkspace({
        dataset: currentDataset,
        profile,
        findings: issues.findings,
        recommendations: recommendations.recommendations,
        history,
      })
      return currentDataset
    } catch (error) {
      if (currentRequest === requestId.current) throw error
      return null
    } finally {
      if (currentRequest === requestId.current) setLoading(false)
    }
  }

  return { ...workspace, loading, loadDataset }
}
