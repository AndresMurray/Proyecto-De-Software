import { ref } from 'vue'
import { useAuthStore } from '../stores/auth.js'
import { storeToRefs } from 'pinia'
import { baseUrl } from './routes.js'
import { checkForExpiredToken } from './helperToken.js'

export function useFavorites() {
  const auth = useAuthStore()
  const { isAuthenticated } = storeToRefs(auth)
  
  const isFavorite = ref(false)
  const favoriteLoading = ref(false)

  function checkIfFavorite(siteId, favoritesFromState) {
    if (!isAuthenticated.value) return

    // Si el caller nos pasó una lista (cuando venimos desde un listado), la usamos
    if (Array.isArray(favoritesFromState) && favoritesFromState.length > 0) {
      isFavorite.value = favoritesFromState.includes(parseInt(siteId))
      return
    }
    ;(async () => {
      favoriteLoading.value = true
      try {
        const url = `${baseUrl}/api/me/favourites?page=1&per_page=1000`
        const res = await fetch(url, { credentials: 'include' })
        if (!res.ok) {
          console.warn('No se pudo obtener favoritos para checkIfFavorite', res.status)
          return
        }
        const payload = await res.json()
        const favourites = payload.data || []
        // El schema de favoritos viene serializado como sitios, buscar por id
        isFavorite.value = favourites.some(f => parseInt(f.id) === parseInt(siteId))
      } catch (err) {
        console.error('Error fetching favourites for checkIfFavorite', err)
      } finally {
        favoriteLoading.value = false
      }
    })()
  }

  async function toggleFavorite(siteId) {
    checkForExpiredToken()
    if (!isAuthenticated.value) return
    
    favoriteLoading.value = true
    
    try {
      const method = isFavorite.value ? 'DELETE' : 'PUT'
      const url = `${baseUrl}/api/${siteId}/favourite`
      
      const response = await fetch(url, {
        method,
        credentials: 'include',
        headers: {
          'Content-Type': 'application/json',
        },
      })
      
      if (response.ok) {
        const data = await response.json()
        console.log('✅ Favorito actualizado:', data.message)
        
        // Actualizar estado local
        isFavorite.value = !isFavorite.value
        
        // Mostrar feedback visual temporal
        const action = isFavorite.value ? 'agregado a' : 'eliminado de'
        console.log(`🎉 Sitio ${action} favoritos`)
        
      } else {
        const errorData = await response.json()
        console.error('❌ Error toggling favorite:', errorData.error?.message || response.status)
      }
    } catch (error) {
      console.error('❌ Error de red en favoritos:', error)
    } finally {
      favoriteLoading.value = false
    }
  }

  return {
    isFavorite,
    favoriteLoading,
    isAuthenticated,
    checkIfFavorite,
    toggleFavorite,
  }
}