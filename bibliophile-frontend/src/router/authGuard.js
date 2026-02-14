import { useAuthStore } from 'src/stores/auth'

const publicRoutes = ['/', '/login', '/register'] // публичные маршруты которые будет пропускать authGuard

export default function authGuard(to, from, next) {
  const authStore = useAuthStore()
  
  // Если маршрут публичный — пропускаем
  if (publicRoutes.includes(to.path)) {
    return next()
  }
  
  // Если пользователь не авторизован — редирект на логин
  if (!authStore.isAuthenticated) {
    return next('/login')
  }
  
  // Иначе пропускаем
  next()
}