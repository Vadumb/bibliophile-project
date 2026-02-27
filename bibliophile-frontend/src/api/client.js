import { useAuthStore } from 'src/stores/auth'

let isRefreshing = false
let failedQueue = []

const processQueue = (error, token = null) => {
  failedQueue.forEach(prom => {
    if (error) {
      prom.reject(error)
    } else {
      prom.resolve(token)
    }
  })
  failedQueue = []
}

async function refreshToken() {
  const authStore = useAuthStore()
  const response = await fetch('/api/token/refresh/', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ refresh: authStore.refreshToken })
  })
  
  if (!response.ok) {
    authStore.clearToken()
    throw new Error('Refresh failed')
  }
  
  const data = await response.json()
  authStore.setToken(data.access, authStore.refreshToken)
  return data.access
}

export async function apiFetch(url, options = {}) {
  const authStore = useAuthStore()
  
  const mergedOptions = {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options.headers,
      ...(authStore.token ? { 'Authorization': `Bearer ${authStore.token}` } : {})
    }
  }
  
  let response = await fetch(url, mergedOptions)
  
  if (response.status === 401) {
    const originalRequest = { url, options: mergedOptions }
    
    if (!isRefreshing) {
      isRefreshing = true
      
      try {
        const newToken = await refreshToken()
        processQueue(null, newToken)
        
        originalRequest.options.headers['Authorization'] = `Bearer ${newToken}`
        return fetch(originalRequest.url, originalRequest.options)
      } catch (err) {
        processQueue(err, null)
        throw err
      } finally {
        isRefreshing = false
      }
    }
    
    return new Promise((resolve, reject) => {
      failedQueue.push({
        resolve: (token) => {
          originalRequest.options.headers['Authorization'] = `Bearer ${token}`
          resolve(fetch(originalRequest.url, originalRequest.options))
        },
        reject: (err) => reject(err)
      })
    })
  }
  
  return response
}