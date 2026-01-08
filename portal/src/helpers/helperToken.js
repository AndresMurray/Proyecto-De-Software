
import { baseUrl } from './routes.js'

export async function checkForExpiredToken(url) {
  const { useAuthStore } = await import('../stores/auth.js')
  const auth = useAuthStore()
  const res = await fetch(`${baseUrl}/api/profile/me`, { credentials: 'include' })
  if (res.status === 401) {
      // limpiar auth en todos los lugares
      try {
        auth.clearAuth?.()
        if (url) {
          window.location.href = url
        }
      } catch {
      //dsa
      }
  }
}