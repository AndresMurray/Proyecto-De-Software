<script setup>
import { ref, onMounted } from 'vue'
import { useAuthStore } from '../stores/auth.js'
import { storeToRefs } from 'pinia'
import { useProfile } from '../helpers/profile.js'
import { useReviews } from '../helpers/useReviews.js'
import { baseUrl } from '../helpers/routes.js'
import EditProfileModal from '../components/profile/EditProfileModal.vue'
import ProfileHeader from '../components/profile/ProfileHeader.vue'
import FavoritesSites from '../components/profile/FavoritesSites.vue'
import ReviewList from '../components/profile/ReviewList.vue'
import SuccessMessage from '../components/shared/SuccessMessage.vue'
import ErrorMessage from '../components/shared/ErrorMessage.vue'
import ErrorState from '../components/shared/ErrorState.vue'
import ConfirmModal from '../components/shared/ConfirmModal.vue'
import { checkForExpiredToken } from '@/helpers/helperToken.js'
import { checkReviewsEnabled } from '@/helpers/maintenanceCheck.js'

const auth = useAuthStore()
const { user } = storeToRefs(auth)

const { getFavorites: getProfileFavorites, getReviews, updateProfile } = useProfile()
const { updateReview, deleteReview } = useReviews()

// Estado de error
const error = ref(null)

// Estado del modal
const isEditModalOpen = ref(false)

// Estado de éxito
const successMessage = ref('')

// Estado de error
const errorMessage = ref('')

// Estado del modal de confirmación para eliminar favorito
const showDeleteFavoriteModal = ref(false)
const siteToDelete = ref(null)

// Estado de reviews habilitadas
const reviewsEnabled = ref(true)

// Datos del usuario desde Pinia
const userData = ref({
  nombre: '',
  apellido: '',
  email: '',
  foto: '',
})

// Sitios favoritos
const favoriteSites = ref([])

// Reseñas del usuario
const userReviews = ref([])

// Paginación de reseñas
const currentReviewPage = ref(1)

// Paginación de favoritos
const currentFavoritePage = ref(1)

// Helpers para mensajes
const showSuccess = (message) => {
  successMessage.value = message
  setTimeout(() => {
    successMessage.value = ''
  }, 3000)
}

const showError = (message) => {
  errorMessage.value = message
  setTimeout(() => {
    errorMessage.value = ''
  }, 3000)
}

// Helper para parsear nombres de entidades serializadas
const parseEntityName = (entity, fallback = '') => {
  if (!entity) return fallback
  if (typeof entity === 'object' && entity.nombre) return entity.nombre
  if (typeof entity === 'object' && entity.name) return entity.name
  if (typeof entity === 'string') {
    const match = entity.match(/nombre=['"]?([^'">)]+)/)
    return match ? match[1] : entity
  }
  return fallback
}

// Helper para mapear favoritos
const mapFavoriteToSite = (fav) => {
  const ciudadNombre = parseEntityName(fav.city || fav.ciudad, 'Sin ubicación')
  const provinciaNombre = parseEntityName(fav.province || fav.provincia)

  return {
    id: fav.id,
    nombre: fav.name || fav.nombre,
    descripcion_breve: fav.description || fav.descripcion_breve || fav.descripcion || 'Sin descripción disponible',
    ciudad: { nombre: ciudadNombre },
    provincia: provinciaNombre,
    rating: fav.average_rating || fav.calificacion_promedio || fav.rating || null,
    estado_conservacion: fav.estado_conservacion || fav.conservation_status || null,
    tags: fav.tags || fav.tags_names || fav.sitio_compuesto_por_tag || []
  }
}

// Cargar datos al montar el componente
onMounted(async () => {
  await checkForExpiredToken('/');
  await loadUserData()
})

const loadUserData = async () => {
  error.value = null
  
  try {
    // Verificar si las reseñas están habilitadas
    const { isEnabled } = await checkReviewsEnabled()
    reviewsEnabled.value = isEnabled
    
    // Cargar datos del usuario desde Pinia
    if (user.value) {
      userData.value = {
        nombre: user.value.nombre || '',
        apellido: user.value.apellido || '',
        email: user.value.email || '',
        foto: user.value.foto || '',
      }
      console.log(`Cargando datos del perfil para ${userData.value.email}, nombre: ${userData.value.nombre}, apellido: ${userData.value.apellido}` )
    }

    // Cargar favoritos (si el endpoint existe)
    try {
      const favorites = await getProfileFavorites()
      favoriteSites.value = favorites.map(mapFavoriteToSite)
    } catch {
      console.log('Endpoint de favoritos no disponible, usando array vacío')
      favoriteSites.value = []
    }

    // Cargar reseñas (si el endpoint existe)
    try {
      const reviews = await getReviews()
      userReviews.value = reviews.map(review => ({
        id: review.id,
        sitio_id: review.sitio_id || review.id_sitio,
        sitio: review.sitio_nombre || 'Sitio desconocido',
        puntuacion: review.puntuacion,
        descripcion: review.descripcion,
        created_at: formatDate(review.created_at),
        estado: review.estado || 'Pendiente'
      }))
    } catch  {
      console.log('Endpoint de reseñas no disponible, usando array vacío')
      userReviews.value = []
    }

  } catch {
    console.error('Error cargando datos del perfil')
    error.value = 'Error al cargar los datos del perfil. Por favor, intenta nuevamente.'
  }
}

// Formatear fecha
const formatDate = (dateString) => {
  if (!dateString) return 'Fecha desconocida'
  
  const date = new Date(dateString)
  const options = { day: 'numeric', month: 'short', year: 'numeric' }
  return date.toLocaleDateString('es-ES', options)
}

// Función para editar perfil
const editProfile = () => {
  isEditModalOpen.value = true
}

// Función para cerrar el modal
const closeEditModal = () => {
  isEditModalOpen.value = false
}

// Función para guardar cambios del perfil
const saveProfileChanges = async (newData) => {
  try {
 
    const success = await updateProfile(newData.nombre, newData.apellido)
    
    if (success) {
      userData.value.nombre = newData.nombre
      userData.value.apellido = newData.apellido
      
      auth.user.nombre = newData.nombre
      auth.user.apellido = newData.apellido
      localStorage.setItem('user', JSON.stringify(auth.user))
      
      isEditModalOpen.value = false
      showSuccess('¡Cambios realizados con éxito!')
      console.log('✅ Perfil actualizado exitosamente')
    } else {
      throw new Error('No se pudo actualizar el perfil')
    }
  } catch (err) {
    console.error('Error actualizando perfil:', err)
    // El modal mostrará el error, no cerramos el modal
    throw err
  }
}


// Función para remover de favoritos
const removeFavorite = async (siteId) => {
  // Encontrar el sitio y mostrar el modal
  const site = favoriteSites.value.find(s => s.id === siteId)
  if (site) {
    siteToDelete.value = site
    showDeleteFavoriteModal.value = true
  }
}

// Cerrar modal de confirmación
const closeDeleteFavoriteModal = () => {
  showDeleteFavoriteModal.value = false
  siteToDelete.value = null
}

// Confirmar eliminación de favorito
const confirmDeleteFavorite = async () => {
  if (!siteToDelete.value) return
  
  try {
   
    const url = `${baseUrl}/api/${siteToDelete.value.id}/favourite`
    
    const response = await fetch(url, {
      method: 'DELETE',
      credentials: 'include',
      headers: {
        'Content-Type': 'application/json',
      },
    })
    
    if (response.ok) {
      // Eliminar del array local directamente
      favoriteSites.value = favoriteSites.value.filter(site => site.id !== siteToDelete.value.id)
      console.log('✅ Favorito removido exitosamente')
      showSuccess('¡Favorito eliminado con éxito!')
    } else {
      throw new Error('No se pudo remover el favorito')
    }
  } catch (err) {
    console.error('Error removiendo favorito:', err)
    showError('Error al remover de favoritos. Por favor, intenta nuevamente.')
  } finally {
    closeDeleteFavoriteModal()
  }
}

// Funciones para manejar reseñas
const handleEditReview = async (reviewId, editData) => {
  if (!reviewsEnabled.value) {
    showError('Las reseñas están deshabilitadas temporalmente')
    return
  }
  
  const review = userReviews.value.find(r => r.id === reviewId)
  if (!review) return

  try {
    const result = await updateReview(review.sitio_id, review.id, editData)
    if (result.ok) {
      const index = userReviews.value.findIndex(r => r.id === reviewId)
      if (index !== -1) {
        userReviews.value[index].descripcion = editData.descripcion
        userReviews.value[index].puntuacion = editData.puntuacion
        userReviews.value[index].estado = 'Pendiente' // Se vuelve a revisar
      }
      showSuccess('¡Reseña actualizada con éxito! La reseña vuelve a estar pendiente de aprobación.')
    } else {
      showError(result.message || 'Error al actualizar la reseña')
    }
  } catch (err) {
    console.error('Error actualizando reseña:', err)
    showError('Error al actualizar la reseña')
  }
}

const handleDeleteReview = async (review) => {
  try {
    const result = await deleteReview(review.sitio_id, review.id)
    if (result.ok) {
      userReviews.value = userReviews.value.filter(r => r.id !== review.id)
      showSuccess('¡Reseña eliminada con éxito!')
    } else {
      showError(result.message || 'Error al eliminar la reseña')
    }
  } catch (err) {
    console.error('Error eliminando reseña:', err)
    showError('Error al eliminar la reseña')
  }
}
</script>

<template>
  <div class="min-h-screen bg-gray-50 py-4 px-4 md:py-6 md:px-6 lg:py-8 lg:px-12">
    <!-- Mensaje de éxito -->
    <SuccessMessage :message="successMessage" />
    
    <!-- Mensaje de error -->
    <ErrorMessage :message="errorMessage" />

    <!-- Modal de Editar Perfil -->
    <EditProfileModal
      :is-open="isEditModalOpen"
      :user-data="userData"
      @close="closeEditModal"
      @save="saveProfileChanges"
    />

    <!-- Estado de Error -->
    <ErrorState 
      v-if="error" 
      :message="error" 
      @retry="loadUserData" 
    />

    <!-- Contenido del Perfil -->
    <div v-else class="w-full grid grid-cols-1 lg:grid-cols-3 gap-4 md:gap-6 lg:gap-8">
      <div class="lg:col-span-1">
        <ProfileHeader 
          :user-data="userData" 
          :reviews-count="userReviews.length"
          :favorites-count="favoriteSites.length"
          @edit-profile="editProfile"
        />
      </div>

      <!-- Favoritos y Reseñas -->
      <div class="lg:col-span-2 space-y-4 md:space-y-6 lg:space-y-8">
        <FavoritesSites 
          :sites="favoriteSites"
          :current-page="currentFavoritePage"
          @update:current-page="currentFavoritePage = $event"
          @remove-favorite="removeFavorite" 
        />

      <ReviewList
        :reviews="userReviews"
        :current-page="currentReviewPage"
        :reviews-enabled="reviewsEnabled"
        @update:current-page="currentReviewPage = $event"
        @edit-review="handleEditReview"
        @delete-review="handleDeleteReview"
      />
      </div>
    </div>

    <!-- Modal de confirmación para eliminar favorito -->
    <ConfirmModal
      :is-open="showDeleteFavoriteModal"
      title="Eliminar de favoritos"
      :message="`¿Estás seguro de que deseas eliminar '${siteToDelete?.nombre}' de tus favoritos?`"
      confirm-text="Eliminar"
      cancel-text="Cancelar"
      @close="closeDeleteFavoriteModal"
      @confirm="confirmDeleteFavorite"
    />
  </div>
</template>
