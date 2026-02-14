import { boot } from 'quasar/wrappers'
import { useAuthStore } from 'src/stores/auth'

export default boot(() => {
  // Сохраняем оригинальный fetch
  const originalFetch = window.fetch
  
  // Переопределяем fetch
  window.fetch = async function(...args) {
    const [resource, config = {}] = args
    const authStore = useAuthStore()
    
    // Добавляем токен в заголовки, если он есть
    if (authStore.token) {
      config.headers = {
        ...config.headers,
        'Authorization': `Bearer ${authStore.token}`
      }
    }
    
    // Вызываем оригинальный fetch
    return originalFetch(resource, config)
  }
})