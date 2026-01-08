<script setup>
import { ref, watch, onMounted } from 'vue'
import { useReviews } from '../../helpers/useReviews.js'
import { useAuthStore } from '../../stores/auth.js'
import { baseUrl } from '@/helpers/routes.js'
import { checkReviewsEnabled } from '@/helpers/maintenanceCheck.js'

const props = defineProps({
  siteId: { type: [String, Number], required: true },
})

const { reviews, loading, error, page, perPage, totalPages, hasUserReview, fetchReviews, checkUserReview, submitReview } = useReviews()
const auth = useAuthStore()

const form = ref({ descripcion: '', puntuacion: 5 })
const submitting = ref(false)
const localError = ref(null)
const localSuccess = ref(null)
const showSuccessModal = ref(false)
const reviewsEnabled = ref(true)

// Verificar si las reseñas están habilitadas
onMounted(async () => {
  const { isEnabled } = await checkReviewsEnabled()
  reviewsEnabled.value = isEnabled
})

watch(() => props.siteId, (v) => {
  if (v) {
    fetchReviews(v, 1, perPage.value)
    checkUserReview(v)
  }
}, { immediate: true })

// También verificar cuando cambia el estado de autenticación
watch(() => auth.isAuthenticated, () => {
  if (props.siteId) {
    checkUserReview(props.siteId)
  }
})

function changePage(p) {
  if (p < 1 || p > (totalPages.value || 1)) return
  fetchReviews(props.siteId, p, perPage.value)
}

async function onSubmit() {
  localError.value = null
  localSuccess.value = null
  if (!form.value.descripcion || form.value.descripcion.length < 20 || form.value.descripcion.length > 1000) {
    localError.value = 'La reseña debe tener entre 20 y 1000 caracteres.'
    return
  }
  if(form.value.puntuacion < 1 || form.value.puntuacion > 5) {
    localError.value = 'La puntuación debe estar entre 1 y 5.'
    return
  }
  submitting.value = true
  const res = await submitReview(props.siteId, { ...form.value })
  submitting.value = false
  if (!res.ok) {
    localError.value = res.message || 'Error al crear reseña'
    return
  }
  localSuccess.value = '¡Reseña enviada correctamente! Estará pendiente de aprobación.'
  showSuccessModal.value = true
  // Reset form and reload reviews (first page)
  form.value.descripcion = ''
  form.value.puntuacion = 5
  await fetchReviews(props.siteId, 1, perPage.value)
  // Actualizar el estado de si tiene reseña
  await checkUserReview(props.siteId)
}

function formatDate(iso) {
  try {
    const d = new Date(iso)
    return d.toLocaleString()
  } catch {
    return iso
  }
}

//agregar computed para el promedio de las reseñas
import { computed } from 'vue'

const averageRating = computed(() => {
  if (!reviews.value || reviews.value.length === 0) return 0
  const total = reviews.value.reduce((sum, review) => sum + review.puntuacion, 0)
  return total / reviews.value.length
})

function avatarFor(id) {
  // Simple deterministic color/avatar based on id
  const colors = ['bg-violet-500','bg-rose-500','bg-yellow-500','bg-green-500','bg-sky-500']
  const idx = (Number(id) || 0) % colors.length
  return colors[idx]
}

function getInitials(review) {
  if (review.persona && review.persona.nombre && review.persona.apellido) {
    return review.persona.nombre[0] + review.persona.apellido[0]
  }
  return String(review.id_persona).slice(-2)
}

function getUserName(review) {
  if (review.persona && review.persona.nombre && review.persona.apellido) {
    return `${review.persona.nombre} ${review.persona.apellido}`
  }
  return `Usuario #${review.id_persona}`
}

function continueWithGoogle(){
const next = encodeURIComponent(window.location.pathname + window.location.search)
window.location.href = `${baseUrl}/auth/login?next=${next}`
}
</script>

<template>
  <section class="mt-8 bg-white shadow-lg rounded-2xl p-6 ">
    <div class="flex items-center justify-between mb-4">
      <h3 class="text-2xl font-semibold text-gray-800">Reseñas</h3>
      <div class="flex items-center space-x-4">
        <!-- Average rating display -->
        <div class="flex items-center space-x-2">
          <div class="flex items-center">
            <svg v-for="n in 5" :key="n" class="w-4 h-4" :class="n <= Math.round(averageRating) ? 'text-yellow-400' : 'text-gray-300'" fill="currentColor" viewBox="0 0 20 20">
              <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.286 3.97a1 1 0 00.95.69h4.176c.969 0 1.371 1.24.588 1.81l-3.383 2.455a1 1 0 00-.364 1.118l1.286 3.97c.3.921-.755 1.688-1.54 1.118l-3.383-2.455a1 1 0 00-1.176 0L5.21 17.06c-.784.57-1.838-.197-1.539-1.118l1.286-3.97a1 1 0 00-.364-1.118L1.21 8.4c-.783-.57-.38-1.81.588-1.81h4.176a1 1 0 00.95-.69l1.286-3.97z"/>
            </svg>
          </div>
          <div class="text-sm font-medium text-gray-800">
            {{ averageRating.toFixed(1) }}
            <span class="text-xs text-gray-500">/ 5</span>
          </div>
        </div>

        <!-- Reviews count -->
        <div class="text-sm text-gray-500">
          ({{ reviews.length }} reseñas)
        </div>
      </div>
    </div>

    <!-- Form to leave a review -->
    <div class="mb-6">
      <!-- Mensaje cuando las reseñas están deshabilitadas -->
      <div v-if="!reviewsEnabled" class="bg-amber-50 border border-amber-200 rounded-lg p-4 mb-3">
        <div class="flex items-start gap-3">
          <svg class="w-5 h-5 text-amber-500 mt-0.5 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"/>
          </svg>
          <div class="text-sm text-amber-800">
            Las reseñas están temporalmente deshabilitadas. No es posible dejar nuevas reseñas en este momento.
          </div>
        </div>
      </div>
      
      <div v-else-if="!auth.isAuthenticated" class=" py-4 text-sm text-gray-600 mb-3">
      <button @click="continueWithGoogle" class="inline-flex items-center gap-2 bg-linear-to-r from-violet-600 to-purple-600 text-white px-4 py-2 rounded-full shadow hover:scale-[1.02] transition-transform disabled:opacity-50">
              <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"/></svg>
              <span>Continuar con Google para dejar reseña</span>
            </button>
      </div>
      <div v-else-if="hasUserReview" class="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-3">
        <div class="flex items-start gap-3">
          <svg class="w-5 h-5 text-blue-500 mt-0.5 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/>
          </svg>
          <div class="text-sm text-blue-800">
            Ya has dejado una reseña para este sitio. Solo puedes tener una reseña por sitio, pero puedes editarla o eliminarla desde tu perfil de usuario.
          </div>
        </div>
      </div>
      <div v-else class="space-y-3">
        <label class="block">
          <div class="flex items-center justify-between mb-1">
            <span class="text-sm font-medium text-gray-700">Tu reseña</span>
            <span class="text-xs" :class="form.descripcion.length < 20 ? 'text-red-500' : form.descripcion.length >= 1000 ? 'text-red-500' : 'text-gray-500'">
              {{ form.descripcion.length }}/1000 caracteres
            </span>
          </div>
          <textarea 
            v-model="form.descripcion" 
            rows="4" 
            maxlength="1000"
            class="mt-1 block w-full rounded-lg border border-gray-200 p-3 focus:ring-2 focus:ring-violet-200" 
            placeholder="¿Qué te pareció el sitio? (mínimo 20 caracteres)">
          </textarea>
        </label>

        <div class="flex items-center justify-between">
          <div class="flex items-center space-x-3">
            <div class="text-sm font-medium text-gray-700">Puntuación</div>
            <div class="flex">
              <button v-for="n in 5" :key="n" type="button" @click="form.puntuacion = n" class="p-1">
                <svg v-if="form.puntuacion >= n" class="w-6 h-6 text-yellow-400" fill="currentColor" viewBox="0 0 20 20"><path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.286 3.97a1 1 0 00.95.69h4.176c.969 0 1.371 1.24.588 1.81l-3.383 2.455a1 1 0 00-.364 1.118l1.286 3.97c.3.921-.755 1.688-1.54 1.118l-3.383-2.455a1 1 0 00-1.176 0L5.21 17.06c-.784.57-1.838-.197-1.539-1.118l1.286-3.97a1 1 0 00-.364-1.118L1.21 8.4c-.783-.57-.38-1.81.588-1.81h4.176a1 1 0 00.95-.69l1.286-3.97z"/></svg>
                <svg v-else class="w-6 h-6 text-gray-300" fill="currentColor" viewBox="0 0 20 20"><path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.286 3.97a1 1 0 00.95.69h4.176c.969 0 1.371 1.24.588 1.81l-3.383 2.455a1 1 0 00-.364 1.118l1.286 3.97c.3.921-.755 1.688-1.54 1.118l-3.383-2.455a1 1 0 00-1.176 0L5.21 17.06c-.784.57-1.838-.197-1.539-1.118l1.286-3.97a1 1 0 00-.364-1.118L1.21 8.4c-.783-.57-.38-1.81.588-1.81h4.176a1 1 0 00.95-.69l1.286-3.97z"/></svg>
              </button>
            </div>
          </div>

          <div class="flex items-center space-x-3 p-5">
            <button @click="onSubmit" :disabled="submitting" class="inline-flex items-center gap-2 bg-linear-to-r from-violet-600 to-purple-600 text-white px-4 py-2 rounded-full shadow hover:scale-[1.02] transition-transform disabled:opacity-50">
              <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"/></svg>
              <span>{{ submitting ? 'Enviando...' : 'Dejar reseña' }}</span>
            </button>
          </div>
        </div>

        <div v-if="localError" class="text-red-600 text-sm">{{ localError }}</div>
        <div v-if="localSuccess" class="text-green-600 text-sm">{{ localSuccess }}</div>
      </div>
    </div>

    <!-- Reviews list / skeleton -->
    <div>
      <div v-if="loading" class="grid grid-cols-1 gap-4">
        <div class="p-4 bg-gray-50 rounded-lg animate-pulse">
          <div class="flex items-center gap-4">
            <div class="w-12 h-12 bg-gray-200 rounded-full"></div>
            <div class="flex-1">
              <div class="h-4 bg-gray-200 rounded w-3/4 mb-2"></div>
              <div class="h-3 bg-gray-200 rounded w-full"></div>
            </div>
          </div>
        </div>
        <div class="p-4 bg-gray-50 rounded-lg animate-pulse">
          <div class="flex items-center gap-4">
            <div class="w-12 h-12 bg-gray-200 rounded-full"></div>
            <div class="flex-1">
              <div class="h-4 bg-gray-200 rounded w-1/2 mb-2"></div>
              <div class="h-3 bg-gray-200 rounded w-5/6"></div>
            </div>
          </div>
        </div>
      </div>

      <div v-else>
        <div v-if="error" class="text-red-600">{{ error }}</div>
        <div v-else-if="reviews.length === 0" class="text-gray-600">No hay reseñas todavía.</div>

        <ul class="grid grid-cols-1 gap-4">
          <li v-for="r in reviews" :key="r.id" class="bg-white border border-gray-100 rounded-xl p-4 shadow-sm">
            <div class="flex items-start gap-4">
              <div :class="['w-12 h-12 rounded-full flex items-center justify-center text-white font-semibold', avatarFor(r.id_persona)]">
                {{ getInitials(r) }}
              </div>
              <div class="flex-1">
                <div class="flex items-center justify-between">
                  <div>
                    <div class="text-sm font-medium text-gray-800">{{ getUserName(r) }}</div>
                    <div class="text-xs text-gray-500">{{ formatDate(r.created_at) }}</div>
                  </div>
                  <div class="flex items-center gap-2">
                    <div class="flex items-center">
                      <div class="flex text-yellow-400">
                        <svg v-for="n in 5" :key="n" class="w-4 h-4" :class="n <= r.puntuacion ? 'text-yellow-400' : 'text-gray-300'" fill="currentColor" viewBox="0 0 20 20"><path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.286 3.97a1 1 0 00.95.69h4.176c.969 0 1.371 1.24.588 1.81l-3.383 2.455a1 1 0 00-.364 1.118l1.286 3.97c.3.921-.755 1.688-1.54 1.118l-3.383-2.455a1 1 0 00-1.176 0L5.21 17.06c-.784.57-1.838-.197-1.539-1.118l1.286-3.97a1 1 0 00-.364-1.118L1.21 8.4c-.783-.57-.38-1.81.588-1.81h4.176a1 1 0 00.95-.69l1.286-3.97z"/></svg>
                      </div>
                      <div class="ml-2 text-sm text-gray-600">{{ r.puntuacion }}/5</div>
                    </div>
                  </div>
                </div>
                
                <!-- Descripción de la reseña -->
                <p class="mt-3 text-gray-700">{{ r.descripcion }}</p>
              </div>
            </div>
          </li>
        </ul>

        <!-- Pagination -->
        <div v-if="totalPages > 1" class="mt-4 flex items-center space-x-2">
          <button @click="changePage(page - 1)" :disabled="page <= 1" class="px-3 py-1 rounded border">Anterior</button>
          <div class="text-sm">Página {{ page }} de {{ totalPages }}</div>
          <button @click="changePage(page + 1)" :disabled="page >= totalPages" class="px-3 py-1 rounded border">Siguiente</button>
        </div>
      </div>
    </div>

    <!-- Success modal -->
    <div v-if="showSuccessModal" class="fixed inset-0 flex items-center justify-center z-50">
      <div class="bg-white rounded-lg shadow-lg p-6 max-w-sm w-full">
        <div class="flex items-center justify-between mb-4">
          <h4 class="text-lg font-semibold text-gray-800">Éxito</h4>
          <button @click="showSuccessModal = false" class="text-gray-500 hover:text-gray-700">
            <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/></svg>
          </button>
        </div>
        <div class="text-gray-700 text-sm mb-4">
          {{ localSuccess }}
        </div>
        <div class="flex justify-end gap-2">
          <button @click="showSuccessModal = false" class="px-4 py-2 text-sm bg-violet-600 text-white rounded-lg hover:bg-violet-700">
            OK
          </button>
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
.animate-pulse { animation: pulse 1.2s ease-in-out infinite; }
@keyframes pulse { 0% { opacity: 1 } 50% { opacity: 0.4 } 100% { opacity: 1 } }
</style>
