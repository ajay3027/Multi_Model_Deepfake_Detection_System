const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:5001'

function getAuthHeaders() {
  const token = localStorage.getItem('dfs_token')
  return token ? { Authorization: `Bearer ${token}` } : {}
}

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: {
      'Content-Type': 'application/json',
      ...getAuthHeaders(),
      ...(options.headers || {})
    },

    ...options
  })

  if (!response.ok) {
    if (response.status === 401 || response.status === 403) {
      localStorage.removeItem('dfs_token')
      localStorage.removeItem('dfs_profile')
    }

    const error = await response.json().catch(() => ({ message: response.statusText }))
    throw new Error(
      error.message || error.error || response.statusText || 'API request failed'
    )
  }

  return response.json()
}

export async function signup(payload) {
  return request('/auth/signup', {
    method: 'POST',
    body: JSON.stringify(payload)
  })
}

export async function signin(payload) {
  return request('/auth/login', {
    method: 'POST',
    body: JSON.stringify(payload)
  })
}

export async function logout() {
  return request('/auth/logout', {
    method: 'POST'
  })
}

export async function fetchDashboard() {
  return request('/dashboard/stats')
}

export async function uploadAnalysis(type, formData) {
  const routeMap = {
    video: '/video/detect',
    image: '/image/detect',
    audio: '/audio/detect',
    document: '/document/detect'
  }
  const endpoint = routeMap[type] || '/image/detect'

  return fetch(`${API_BASE}${endpoint}`, {
    method: 'POST',
    headers: {
      ...getAuthHeaders()
    },
    body: formData
  }).then(async (res) => {
    if (!res.ok) {
      const error = await res.json().catch(() => ({ message: res.statusText }))
      throw new Error(error.message || 'Upload failed')
    }
    return res.json()
  })
}

export async function fetchHistory() {
  return request('/user/profile')
}

export async function fetchProfile() {
  try {
    return await request('/user/profile')
  } catch (error) {
    return request('/auth/profile')
  }
}
