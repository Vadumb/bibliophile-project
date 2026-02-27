import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem('accessToken') || null)
  const refreshToken = ref(localStorage.getItem('refreshToken') || null)  // добавил
  const user = ref(null)
  
  const isAuthenticated = computed(() => !!token.value)
  
  async function fetchUserProfile() {
    if (!token.value) return null
    
    try {
      const response = await fetch('/api/current-user/', {
        headers: {
          'Authorization': `Bearer ${token.value}`
        }
      })
      
      if (response.ok) {
        const userData = await response.json()
        user.value = userData
        return userData
      }
    } catch (error) {
      console.error('Failed to fetch user profile:', error)
    }
    return null
  }
  
  function setToken(access, refresh) {  // обновил
    token.value = access
    refreshToken.value = refresh
    localStorage.setItem('accessToken', access)
    localStorage.setItem('refreshToken', refresh)
    fetchUserProfile()
  }
  
  function clearToken() {
    token.value = null
    refreshToken.value = null
    user.value = null
    localStorage.removeItem('accessToken')
    localStorage.removeItem('refreshToken')
  }

  if (token.value) {
    fetchUserProfile()
  }
  
  return { 
    token,
    refreshToken,
    user, 
    isAuthenticated, 
    setToken, 
    clearToken,
    fetchUserProfile 
  }
})