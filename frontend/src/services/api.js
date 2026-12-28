let sessionPromise

async function request(path, options = {}) {
  const response = await fetch(`/api/${path}`, {
    credentials: 'same-origin',
    ...options,
  })
  let data
  try {
    data = await response.json()
  } catch {
    throw new Error('Unexpected server response. Check the backend and retry.')
  }
  if (!response.ok)
    throw new Error(
      typeof data.detail === 'string' ? data.detail : JSON.stringify(data),
    )
  return data
}

export function session() {
  sessionPromise ??= request('session/').catch((error) => {
    sessionPromise = undefined
    throw error
  })
  return sessionPromise
}

export async function api(path, options = {}) {
  const visitor = await session()
  const headers = new Headers(options.headers)
  if (visitor.csrf_token && !['GET', 'HEAD'].includes(options.method || 'GET'))
    headers.set('X-CSRFToken', visitor.csrf_token)
  return request(path, { ...options, headers })
}

export async function uploadCsv(file, onProgress) {
  const visitor = await session()
  return new Promise((resolve, reject) => {
    const xhr = new XMLHttpRequest()
    xhr.open('POST', '/api/datasets/upload/')
    if (visitor.csrf_token)
      xhr.setRequestHeader('X-CSRFToken', visitor.csrf_token)
    xhr.upload.onprogress = (e) => {
      if (e.lengthComputable) onProgress(Math.round((100 * e.loaded) / e.total))
    }
    xhr.onerror = () =>
      reject(new Error('Connection failed. Check that the backend is running.'))
    xhr.onload = () => {
      try {
        const data = JSON.parse(xhr.responseText)
        if (xhr.status >= 200 && xhr.status < 300) resolve(data)
        else
          reject(
            new Error(data.detail || 'Upload failed. Please check the CSV.'),
          )
      } catch {
        reject(new Error('Unexpected server response. Please retry.'))
      }
    }
    const body = new FormData()
    body.append('file', file)
    body.append('consent', '1')
    xhr.send(body)
  })
}
