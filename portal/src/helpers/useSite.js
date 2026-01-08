import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { baseUrl } from './routes.js'

export function useSite() {
  const router = useRouter()
  const site = ref(null)
  const loading = ref(true)
  const error = ref(null)

  async function fetchSite(siteId) {
    try {
      loading.value = true
      const response = await fetch(`${baseUrl}/api/sites/${siteId}`)
      
      if (!response.ok) {
        if (response.status === 404) {
          error.value = 'Sitio no encontrado'
        } else {
          error.value = 'Error al cargar el sitio'
        }
        return
      }
      
      site.value = await response.json()
    } catch (err) {
      error.value = 'Error de conexión'
      console.error('Error fetching site:', err)
    } finally {
      loading.value = false
    }
  }

  function goBack() {
    router.back()
  }

  return {
    site,
    loading,
    error,
    fetchSite,
    goBack,
  }
}