<script setup>
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { baseUrl } from '@/helpers/routes'
import { useSite } from '../helpers/useSite.js'
import { useFavorites } from '../helpers/useFavorites.js'
import SiteHeader from '../components/sites/SiteHeader.vue'
import SiteLocation from '../components/sites/SiteLocation.vue'
import SiteDetails from '../components/sites/SiteDetails.vue'
import SiteCategories from '../components/sites/SiteCategories.vue'
import SiteReviews from '../components/sites/SiteReviews.vue'
import SiteImages from '../components/sites/SiteImages.vue'

const props = defineProps({
  siteFromState: {
    type: Object,
    default: null,
  },
  favoritesFromState: {
    type: Array,
    default: () => [],
  },
  siteId: {
    type: String,
    required: true,
  },
})

// Usar composables
const { site, loading, error, fetchSite, goBack } = useSite()
const { 
  isFavorite, 
  favoriteLoading, 
  isAuthenticated, 
  checkIfFavorite, 
  toggleFavorite 
} = useFavorites()

// Función wrapper para toggleFavorite
const handleToggleFavorite = () => toggleFavorite(props.siteId)

// Redirigir a OAuth guardando la ruta actual como 'next'
const router = useRouter()
function continueWithGoogle() {
  const next = encodeURIComponent(router.currentRoute.value.fullPath)
  window.location.href = `${baseUrl}/auth/login?next=${next}`
}

onMounted(async () => {
  // Si tenemos el sitio desde el estado, lo usamos directamente
  if (props.siteFromState) {
    site.value = props.siteFromState
    loading.value = false
    checkIfFavorite(props.siteId, props.favoritesFromState)
  } else {
    // Si no, hacemos fetch del sitio
    await fetchSite(props.siteId)
    checkIfFavorite(props.siteId, props.favoritesFromState)
  }
})
</script>

<template>
  <main class="min-h-screen bg-linear-to-br from-violet-50 to-purple-50">
    <div class="w-full">
      <!-- Loading State -->
      <div v-if="loading" class="flex items-center justify-center min-h-screen">
        <div class="text-center">
          <div class="animate-spin rounded-full h-16 w-16 border-b-4 border-violet-600 mx-auto mb-4"></div>
          <span class="text-xl text-violet-700 font-medium">Cargando sitio...</span>
        </div>
      </div>

      <!-- Error State -->
      <div v-else-if="error" class="flex items-center justify-center min-h-screen px-4">
        <div class="bg-red-50 border border-red-200 rounded-xl p-8 max-w-md w-full text-center shadow-lg">
          <div class="text-red-500 mb-4">
            <svg class="w-16 h-16 mx-auto" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.964-.833-2.732 0L3.732 16.5c-.77.833.192 2.5 1.732 2.5z" />
            </svg>
          </div>
          <h2 class="text-2xl font-semibold text-red-800 mb-4">{{ error }}</h2>
          <button 
            @click="goBack"
            class="bg-red-600 hover:bg-red-700 text-white px-6 py-3 cursor-pointer rounded-lg transition-colors font-medium w-full"
          >
            Volver
          </button>
        </div>
      </div>

      <!-- Site Content -->
      <article v-else-if="site" class="w-full">
        <!-- Header with Back Button -->
        <nav class="bg-white border-b border-gray-200 sticky top-0 z-10 shadow-sm">
          <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
            <div class="flex justify-between items-center">
              <button 
                @click="goBack"
                class="inline-flex items-center text-violet-600 hover:text-violet-800 cursor-pointer font-medium transition-colors"
              >
                <svg class="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7" />
                </svg>
                Volver
              </button>
              
              <!-- Favorite Button -->
              <button 
                v-if="isAuthenticated"
                @click="handleToggleFavorite"
                :disabled="favoriteLoading"
                :class="[
                  'inline-flex items-center px-4 py-2 rounded-lg font-medium cursor-pointer transition-all duration-200',
                  isFavorite 
                    ? 'bg-red-100 hover:bg-red-200 text-red-700 border-2 border-red-200' 
                    : 'bg-violet-100 hover:bg-violet-200 text-violet-700 border-2 border-violet-200',
                  favoriteLoading ? 'opacity-50 cursor-not-allowed' : 'hover:shadow-md'
                ]">
              
                <svg 
                  :class="['w-5 h-5 mr-2', favoriteLoading ? 'animate-spin' : '']" 
                  fill="none" 
                  stroke="currentColor" 
                  viewBox="0 0 24 24"
                >
                  <path 
                    v-if="!favoriteLoading"
                    stroke-linecap="round" 
                    stroke-linejoin="round" 
                    stroke-width="2" 
                    :d="isFavorite 
                      ? 'M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z'
                      : 'M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z'"
                    :fill="isFavorite ? 'currentColor' : 'none'"
                  />
                  <path 
                    v-else
                    stroke-linecap="round" 
                    stroke-linejoin="round" 
                    stroke-width="2" 
                    d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"
                  />
                </svg>
                {{ favoriteLoading ? 'Procesando...' : (isFavorite ? 'Quitar de favoritos' : 'Agregar a favoritos') }}
              </button>
              <button v-else
                type="button"
                @click="continueWithGoogle"
                class="inline-flex items-center gap-3 px-5 py-3 rounded-full bg-white text-gray-700 border border-gray-200 shadow-md transition transform hover:shadow-lg hover:-translate-y-0.5 active:scale-95 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-violet-500">
                <!--ïcono de Google -->
                <svg class="w-5 h-5" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
                  <path fill="#EA4335" d="M12 11.5v3.4h4.6c-.2 1.3-1.5 3.8-4.6 3.8-2.8 0-5-2.3-5-5s2.2-5 5-5c1.6 0 2.6.7 3.2 1.3l2.2-2.1C16.6 6 14.6 5 12 5 7.6 5 4 8.6 4 13s3.6 8 8 8c4.6 0 7.8-3.2 7.8-7.6 0-.5-.1-.9-.2-1.3H12z"/>
                </svg>

                <span class="font-semibold text-sm">Continuar con Google para marcar como favorito</span>
                </button>
            </div>
          </div>
        </nav>

        <!-- Main Content -->
        <main class="max-w-none mx-auto px-6 sm:px-8 lg:px-16 xl:px-24 py-6 lg:py-8">
          <header class="mb-8 pb-10">
            <SiteHeader :site="site" />
          </header>

          <section class="grid grid-cols-1 lg:grid-cols-2 gap-6 lg:gap-8">

            <article class="space-y-6 lg:space-y-8">
              <SiteDetails :site="site" />
              <div class="max-w-none mx-auto py-6 lg:py-8">  
                <SiteImages :siteId="props.siteId" />
              </div>
            </article>
            
            <aside class="space-y-6 lg:space-y-8">
              <div class="space-y-6 lg:space-y-8">
                <SiteLocation :site="site" />
                <SiteCategories :site="site" />
              </div>
            </aside>
          </section>
          
          <!-- Reviews Component -->
          <div class="max-w-none mx-auto px-6 sm:px-8 lg:px-16 xl:px-24 py-6 lg:py-8">
            <SiteReviews :siteId="props.siteId" />
          </div>
          

        </main>
      </article>
    </div>
  </main>
</template>

<style scoped>
/* Loading animation */
@keyframes spin {
  to {
    transform: rotate(360deg);
  }
} 

.animate-spin {
  animation: spin 1s linear infinite;
}
</style>