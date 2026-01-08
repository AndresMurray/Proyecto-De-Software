import { ref } from 'vue'
import { baseUrl } from './routes.js'
export function useProfile() {
  const profileLoading = ref(false)
  const profileError = ref(null)

  // PUT /api/profile/me - Actualizar perfil del usuario
  async function updateProfile(nombre, apellido) {
    profileLoading.value = true
    profileError.value = null

    try {
      const response = await fetch(`${baseUrl}/api/profile/me`, {
        method: 'PUT',
        credentials: 'include',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ nombre, apellido }),
      })

      if (response.ok) {
        const updatedProfile = await response.json()
        console.log('✅ Perfil actualizado')
        return updatedProfile
      } else {
        const errorData = await response.json()
        profileError.value = errorData.error?.message || 'Error al actualizar'
        return null
      }
    } catch (error) {
      console.error('❌ Error actualizando perfil:', error)
      profileError.value = 'Error de conexión'
      return null
    } finally {
      profileLoading.value = false
    }
  }

 async function getFavorites(page = 1, perPage = 50) {
    try {
      const response = await fetch(`${baseUrl}/api/me/favourites?page=${page}&per_page=${perPage}`, {
        credentials: 'include',
      })

      if (response.ok) {
        const result = await response.json()
        // El backend retorna { meta: {...}, data: [...] }
        console.log('✅ Respuesta de favoritos:', result)
        return result.data || []
      }

      console.error('❌ Error en respuesta:', response.status)
      return []
    } catch (error) {
      console.error('❌ Error obteniendo favoritos:', error)
      return []
    }
  }

  // DELETE /api/{site_id}/favourite - Eliminar un sitio de favoritos
  async function removeFavorite(siteId) {
    try {
      const response = await fetch(`${baseUrl}/api/${siteId}/favourite`, {
        method: 'DELETE',
        credentials: 'include',
        headers: {
          'Content-Type': 'application/json',
        },
      })

      if (response.ok) {
        const data = await response.json()
        console.log('✅ Favorito eliminado:', data.message)
        return true
      }

      return false
    } catch (error) {
      console.error('❌ Error eliminando favorito:', error)
      return false
    }
  }

  // GET /api/profile/me/resenas - Obtener reseñas del usuario
  async function getReviews() {
    try {
      const response = await fetch(`${baseUrl}/api/profile/me/resenas`, {
        credentials: 'include',
      })

      if (response.ok) {
        const result = await response.json()
        // Asegúrate de devolver el array correcto
        return result.data || []
      }

      return []
    } catch (error) {
      console.error('❌ Error obteniendo reseñas:', error)
      return []
    }
  }

  return {
    profileLoading,
    profileError,
    updateProfile,
    getFavorites,
    getReviews,
    removeFavorite,
  }
}