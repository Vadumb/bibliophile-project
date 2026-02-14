import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem('token') || null)
  const user = ref(null)
  
  const isAuthenticated = computed(() => !!token.value)
  
  // ЗАГРУЗКА ПРОФИЛЯ С БЭКЕНДА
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
  
  function setToken(newToken) {
    token.value = newToken
    localStorage.setItem('token', newToken)
    // Не ждём, загружаем асинхронно
    fetchUserProfile()
  }
  
  function clearToken() {
    token.value = null
    user.value = null
    localStorage.removeItem('token')
  }

  // При инициализации, если токен есть - загружаем профиль
  if (token.value) {
    fetchUserProfile()
  }
  
  return { 
    token, 
    user, 
    isAuthenticated, 
    setToken, 
    clearToken,
    fetchUserProfile 
  }
})