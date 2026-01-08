<script setup>
import HeroSection from './HeroSection.vue'
import SectionContainer from './shared/SectionContainer.vue'
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth.js'
import { storeToRefs } from 'pinia'
import { checkForExpiredToken } from '../helpers/helperToken.js'
import { baseUrl as API_URL} from '@/helpers/routes'
onMounted(() => {
  checkForExpiredToken()
})
const props = defineProps({
  favorites: {
    type: Array,
    default: () => [],
  },
})

const auth = useAuthStore()
const { isAuthenticated, loading } = storeToRefs(auth)
const searchValue = ref('')
const router = useRouter()

// (intro text shown in a subtle card below the hero)

// API base URL from env or fallback


const sites = ref([])
const sitesNext = ref([])
// lista de favoritos del usuario
const favoritesList = ref([])
// sitios recientemente agregados
const recentlyAdded = ref([])
const recentlyAddedNext = ref([])
const loadingSites = ref(true)

async function fetchSites({ page = 1, per_page = 6, order_by = 'nombre' } = {}) {
  try {
    const res = await fetch(
      `${API_URL}/api/sites?page=${page}&per_page=${per_page}&order_by=${order_by}`,
    )

    const { data } = await res.json()
    return data
  } catch {
    return []
  }
}

async function fetchFavouriteSites({ page = 1, per_page = 6 } = {}) {
  try {
    const res = await fetch(`${API_URL}/api/me/favourites?page=${page}&per_page=${per_page}`, {
      credentials: 'include'
    })
    console.log(res.status)
    const { data } = await res.json()
    return data
  } catch {
    return []
  }
}
async function fetchRecentlyAdded({ page = 1, per_page = 6 } = {}) {
  try {
    // Request more items from the API (in case some are older than 1 week)
    const candidates = await fetchSites({ page, per_page, order_by: 'latest' })
    const weekMs = 7 * 24 * 60 * 60 * 1000
    const recent = (candidates || []).filter((it) => {
      const ts = it && (it.created_at || it.fecha_registro)
      if (!it || !ts) return false
      const d = new Date(ts)
      return !isNaN(d) && Date.now() - d.getTime() <= weekMs
    })
      .slice(0, per_page)
    return recent
  } catch {
    return []
  }
}
onMounted(async () => {
  // Precarga carrousel y siguiente página en background
  // Sitios (orden alfabético)
  sites.value = await fetchSites({ order_by: 'nombre', per_page: 6, page: 1 })
  loadingSites.value = false

  // Favoritos del usuario
  favoritesList.value = await fetchFavouriteSites({ per_page: 6, page: 1 })

  // Recientemente agregados (solo los de la última semana)
  try {
    recentlyAdded.value = await fetchRecentlyAdded({ per_page: 6, page: 1 })
  } catch {
    recentlyAdded.value = []
  }

  // Precarga siguiente página (en background)
  fetchSites({ order_by: 'nombre', per_page: 6, page: 2 }).then((data) => (sitesNext.value = data))
  fetchRecentlyAdded({ per_page: 12, page: 2 }).then((data) => {
    const weekMs = 7 * 24 * 60 * 60 * 1000
    recentlyAddedNext.value = (data || [])
      .filter((it) => {
        const ts = it && (it.created_at || it.fecha_registro)
        if (!it || !ts) return false
        const d = new Date(ts)
        return !isNaN(d) && Date.now() - d.getTime() <= weekMs
      })
      .slice(0, 6)
  })
})

// no extra mount behavior required for the intro card

function goToSites() {
  router.push({ name: 'Sites', query: { sites: sites, favorites: props.favorites } })
}

function goToFavorites() {
  // Navegar a la vista de Sites mostrando solo favoritos
  router.push({ name: 'Sites', query: { favoritos: 1, page: 1 } })
}

function goToRecentlyAdded() {
  // Navegar a la vista de Sites ordenada por fecha (recientes)
  // add `recent=1` so SitesView can apply the 1-week filter client-side
  router.push({ name: 'Sites', query: { recent: 1, orderBy: 'created_at', orderDir: 'desc', page: 1 } })
}
</script>

<style scoped>
.text-page-text {
  color: #4b3869;
}

/* small card style for intro */
.intro-card {
  /* subtle, blended background so it doesn't read as a raised card */
  background: linear-gradient(180deg, rgba(247,246,251,0.85), rgba(255,255,255,0.6));
  border-radius: 0.5rem; /* slightly rounded */
  /* much lighter shadow and thin border to blend with page */
  box-shadow: 0 2px 8px rgba(75,35,105,0.03);
  border: 1px solid rgba(75,35,105,0.04);
  position: relative;
  z-index: 10; /* keep above hero decorative elements when needed */
  /* Centering & responsive sizing */
  margin-left: auto;
  margin-right: auto;
  width: 100%;
  max-width: 42rem; /* ~672px, similar to max-w-2xl */
}

@media (min-width: 1024px) {
  .intro-card {
    padding-left: 2rem;
    padding-right: 2rem;
  }
}

/* header area: center contents without forcing a fixed height */
.intro-header {
  display: flex;
  align-items: center; /* vertically center child */
  justify-content: center; /* horizontally center child */
}

/* Reduce font sizes on small screens to improve density on mobile */
@media (max-width: 640px) {
  /* Intro card heading and paragraph */
  #home-intro {
    font-size: 1rem; /* smaller than default */
  }
  .intro-card p {
    font-size: 0.875rem;
  }

  /* Affect child components (SectionContainer, SiteCard) using deep selector */
  ::v-deep .text-2xl {
    font-size: 1.125rem !important; /* reduce section titles */
  }
  ::v-deep .text-lg {
    font-size: 0.95rem !important; /* reduce card titles */
  }
  ::v-deep .text-base {
    font-size: 0.9rem !important;
  }
  ::v-deep .text-sm {
    font-size: 0.8rem !important;
  }
  ::v-deep .text-xs {
    font-size: 0.72rem !important;
  }
  /* Reduce padding on SiteCard to make grid denser */
  ::v-deep .p-4 {
    padding: 0.75rem !important;
  }
}
</style>

<template>
  <HeroSection v-model="searchValue" />

  <section role="main" aria-labelledby="home-intro" class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-12">
    <article class="mx-auto mb-8 intro-header text-center pb-5">
      <div class="intro-card p-6">
        <div class="flex flex-col items-center text-center space-y-2" role="region" aria-labelledby="home-intro">
          <h2 id="home-intro" class="text-gray-800 text-lg font-semibold mb-1">Explora sitios históricos</h2>
          <p class="text-page-text text-sm sm:text-base leading-relaxed m-0">
            Descubre recomendaciones y comparte tus propias reseñas.
            Usa la búsqueda para encontrar lugares por nombre o ubicación.
          </p>
        </div>
      </div>
    </article>

    <!-- Sitios históricos con carousel -->
    <SectionContainer
      title="Sitios históricos"
      :items="sites"
      :loading="loadingSites"
      :use-carousel="true"
      :show-link="true"
      section-class="mb-12"
      @link-click="goToSites"
    />

  <!-- Favoritos (solo si está autenticado). Mientras verificamos el token mostramos loader -->
  <SectionContainer v-if="isAuthenticated" title="Favoritos" :items="favoritesList" :use-carousel="true" section-class="mb-12" :show-link="favoritesList.length > 0" @link-click="goToFavorites" />
  <SectionContainer v-else-if="loading" title="Favoritos" :items="[]" :loading="true" :use-carousel="true" section-class="mb-12" :show-link="false" @link-click="goToFavorites" />

    <!-- Recientemente agregados -->
    <SectionContainer title="Recientemente agregados" :items="recentlyAdded" :use-carousel="true" section-class="mb-12" :show-link="recentlyAdded.length > 0" @link-click="goToRecentlyAdded" />
  </section>
</template>
