const HISTORY_KEY = 'dfs_history'
const PROFILE_KEY = 'dfs_profile'

function safeParse(value) {
  try {
    return JSON.parse(value)
  } catch {
    return null
  }
}

export function getCurrentUserId() {
  const token = localStorage.getItem('dfs_token')
  if (!token || !token.startsWith('token_')) return null
  return Number(token.replace('token_', '')) || null
}

export function getStoredHistory(userId = null) {
  const history = safeParse(localStorage.getItem(HISTORY_KEY)) || []
  if (userId == null) return history
  return history.filter((record) => Number(record.userId) === Number(userId))
}

export function saveAnalysisRecord(record) {
  const userId = getCurrentUserId()
  const history = getStoredHistory()
  const next = [{ ...record, userId }, ...history].slice(0, 50)
  localStorage.setItem(HISTORY_KEY, JSON.stringify(next))
}

export function clearStoredHistory(userId = null) {
  if (userId == null) {
    localStorage.removeItem(HISTORY_KEY)
    return
  }
  const history = getStoredHistory().filter((record) => Number(record.userId) !== Number(userId))
  localStorage.setItem(HISTORY_KEY, JSON.stringify(history))
}

export function getStoredProfile() {
  const stored = safeParse(localStorage.getItem(PROFILE_KEY)) || {}
  const currentUserId = getCurrentUserId()

  if (!stored.userId || !currentUserId) {
    return {} 
  }

  if (Number(stored.userId) !== Number(currentUserId)) {
    return {}
  }

  return stored
}

export function saveStoredProfile(profile) {
  const userId = getCurrentUserId()
  if (userId) {
    localStorage.setItem(PROFILE_KEY, JSON.stringify({ ...profile, userId }))
  } else {
    localStorage.setItem(PROFILE_KEY, JSON.stringify(profile))
  }
}

export function clearStoredProfile() {
  localStorage.removeItem(PROFILE_KEY)
}

export function clearAuthStorage() {
  localStorage.removeItem('dfs_token')
  clearStoredProfile()
}
