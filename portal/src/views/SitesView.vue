<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { storeToRefs } from 'pinia'
import { useFiltersStore } from '@/stores/filters'
import { useAuthStore } from '@/stores/auth'
import PaginationNav from '../components/PaginationNav.vue'
import FiltersPanel from '../components/FiltersPanel.vue'
import MapView from './MapView.vue'
import SiteCard from '../components/SiteCard.vue'
import { baseUrl as API_URL } from '@/helpers/routes'
import { useProfile } from '../helpers/profile.js'
import { getCityName, extractTagNames } from '@/helpers/siteUtils'
// Auth store para favoritos
const auth = useAuthStore()
const { isAuthenticated } = storeToRefs(auth)
const favoriteIds = ref([])
// Cargar favoritos del usuario autenticado
const { getFavorites: fetchFavorites } = useProfile()

const props = defineProps({
  sites: {
    type: Array,
    required: true,
  }
})

const filtersPanelRef = ref(null)
const mapViewRef = ref(null)
const showMobileMap = ref(false)
const isClearing = ref(false)
const route = useRoute()
const router = useRouter()
const filtersStore = useFiltersStore()
const {
  searchText, city, province, tags, estado, orderBy, orderDir, page,
  lat, lng, radius_km, favoritos
} = storeToRefs(filtersStore)
const sites = ref(props.sites)
const pageSize = 5
const serverTotalPages = ref(null)
const totalPages = computed(() => {
  // Si hay filtros client-side activos, calcular del filteredSites
  if (hasClientSideFilters.value) {
    return Math.max(1, Math.ceil(filteredSites.value.length / pageSize))
  }
  // Si no hay filtros client-side, usar la paginación del servidor
  if (serverTotalPages.value) return serverTotalPages.value
  return Math.max(1, Math.ceil(sites.value.length / pageSize))
})
const currentPage = computed({
  get: () => page.value,
  set: (v) => { page.value = Number(v) || 1 }
})
const fromSearch = computed(() => route.query.from === 'search')

async function fetchSites(q = '') {
  try {
    const buildOrderParams = () => {
      let apiOrder = 'latest'
      if (orderBy.value === 'created_at') apiOrder = 'latest'
      else if (orderBy.value === 'name') apiOrder = 'nombre'
      else if (orderBy.value === 'best') apiOrder = (orderDir.value === 'asc') ? 'rating-1-5' : 'rating-5-1'
      return { order_by: apiOrder, order_dir: orderDir.value }
    }

    if (!q) {
      // Si el filtro de favoritos está activo, pedir endpoint de favoritos del usuario
      if (favoritos.value) {
        const favRes = await fetch(`${API_URL}/api/me/favourites?page=${page.value}&per_page=${pageSize}`, { credentials: 'include' })
        const { data, meta } = await favRes.json()
        sites.value = data
        if (meta && meta.total) serverTotalPages.value = Math.max(1, Math.ceil(meta.total / pageSize))
        return
      }

      const params = new URLSearchParams({ page: String(page.value), per_page: String(pageSize), ...buildOrderParams() })
      
      // Agregar filtros de estado si están activos (como CSV)
      if (estado.value && estado.value.length) {
        const estadosCapitalizados = estado.value.map(e => 
          String(e).toLowerCase().replace(/^./, s => s.toUpperCase())
        )
        params.append('estado_conservacion', estadosCapitalizados.join(','))
      }
      
      // Agregar filtros de tags si están activos (como CSV)
      if (tags.value && tags.value.length) {
        params.append('tags', tags.value.join(','))
      }
      
      const res = await fetch(`${API_URL}/api/sites?${params.toString()}`)
      const { data, meta } = await res.json()
      // Siempre reemplazar en lugar de concatenar para evitar duplicados al navegar páginas
      sites.value = data
      if (meta && meta.total) serverTotalPages.value = Math.max(1, Math.ceil(meta.total / pageSize))
      return
    }

    const searchParams = new URLSearchParams({ page: String(page.value), per_page: String(pageSize), q: q, ...buildOrderParams() })
    
    // Agregar filtros de estado en búsqueda también (como CSV)
    if (estado.value && estado.value.length) {
      const estadosCapitalizados = estado.value.map(e => 
        String(e).toLowerCase().replace(/^./, s => s.toUpperCase())
      )
      searchParams.append('estado_conservacion', estadosCapitalizados.join(','))
    }
    
    // Agregar filtros de tags en búsqueda también (como CSV)
    if (tags.value && tags.value.length) {
      searchParams.append('tags', tags.value.join(','))
    }
    
    const res = await fetch(`${API_URL}/api/sites/search_any?${searchParams.toString()}`)
    const { data, meta } = await res.json()
    // Siempre reemplazar en lugar de concatenar para evitar duplicados al navegar páginas
    sites.value = data
    if (meta && meta.total) serverTotalPages.value = Math.max(1, Math.ceil(meta.total / pageSize))
  } catch {
    // manejar error
  }
}

onMounted(() => {
  // Leer filtros de la URL al montar y sincronizar con el store
  filtersStore.setFilters({
    searchText: route.query.q,
    city: route.query.city,
    province: route.query.province,
    tags: route.query.tags ? [].concat(route.query.tags) : [],
    estado: route.query.estado ? [].concat(route.query.estado) : [],
    orderBy: route.query.orderBy,
    orderDir: route.query.orderDir,
    page: route.query.page,
    favoritos: route.query.favoritos === '1' || route.query.favoritos === 'true',
    lat: route.query.lat,
    lng: route.query.lng,
    radius_km: route.query.radius_km
  })
  
  // Hacer fetch con los filtros restaurados si no hay sitios cargados o si hay filtros activos
  const hasFilters = searchText.value || city.value || province.value || 
                     (tags.value && tags.value.length) || 
                     (estado.value && estado.value.length) ||
                     favoritos.value || lat.value || lng.value
  
  if (!sites.value.length || hasFilters) {
    fetchSites(searchText.value)
  }
  
  // Si está autenticado, cargar favoritos
  if (isAuthenticated.value) {
    fetchFavorites().then(favs => {
      // favs puede ser array de sitios completos o de ids, normalizamos a ids
      favoriteIds.value = Array.isArray(favs)
        ? favs.map(f => typeof f === 'object' ? (f.site_id || f.id) : f)
        : []
    })
  }
})



// Sincroniza el store con los query params
watch(
  [searchText, city, province, tags, estado, orderBy, orderDir, page, favoritos, lat, lng, radius_km],
  () => {
    const newQuery = {
      q: searchText.value || undefined,
      city: city.value || undefined,
      province: province.value || undefined,
      tags: tags.value.length ? tags.value : undefined,
      estado: estado.value.length ? estado.value : undefined,
      orderBy: orderBy.value,
      orderDir: orderDir.value,
      page: page.value,
      favoritos: favoritos.value ? 1 : undefined,
      lat: lat.value,
      lng: lng.value,
      radius_km: radius_km.value
    }
    
    // Usar replace para evitar llenar el historial con cada cambio de filtro
    router.replace({ query: newQuery })
  },
  { deep: true }
)

watch(page, () => {
  // Siempre hacer fetch cuando cambia la página para evitar duplicados
  fetchSites(searchText.value)
})

// Watch para filtros que requieren refetch del servidor
watch([estado, tags, orderBy, orderDir], () => {
  // Resetear página y hacer fetch con los nuevos filtros
  if (page.value !== 1) {
    page.value = 1
  } else {
    // Si ya estamos en página 1, hacer fetch directamente
    fetchSites(searchText.value)
  }
})

const pagedSites = computed(() => {
  // Si hay filtros client-side activos, usar filteredSites
  if (hasClientSideFilters.value) {
    const start = (page.value - 1) * pageSize
    return filteredSites.value.slice(start, start + pageSize)
  }
  // Si no hay filtros client-side, usar sites directamente (ya viene paginado del servidor)
  return sites.value
})

// derive suggestions for the filters from current known sites
const citySuggestions = computed(() => {
  const set = new Set()
  sites.value.forEach(s => {
    const name = getCityName(s.ciudad)
    if (name) set.add(name)
  })
  return Array.from(set)
})
const provinceSuggestions = computed(() => {
  const set = new Set()
  sites.value.forEach(s => {
    if (s.provincia) set.add(s.provincia)
  })
  return Array.from(set)
})
const tagSuggestions = computed(() => {
  const set = new Set()
  sites.value.forEach(s => {
    const tags = extractTagNames(s)
    tags.forEach(t => set.add(t))
  })
  return Array.from(set).filter(Boolean)
})

const isRecentQuery = computed(() => {
  const q = route.query.recent
  return q === '1' || q === 'true' || q === 1 || q === true
})

// Detectar si hay filtros activos del lado del cliente
const hasClientSideFilters = computed(() => {
  // estado, tags y favoritos ya se filtran en el servidor via fetchSites
  // Solo son filtros cliente-side: city, province, recent
  return !!(city.value || province.value || isRecentQuery.value)
})

const filteredSites = computed(() => {
  // Usar el store Pinia como fuente de verdad
  const f = {
    searchText: searchText.value,
    city: city.value,
    province: province.value,
    tags: tags.value,
    estado: estado.value,
    orderBy: orderBy.value,
    orderDir: orderDir.value,
    favoritos: favoritos.value
  }
  let list = Array.isArray(sites.value) ? sites.value.slice() : []

  // Filtro de favoritos: solo aplicar si no se usó el endpoint de favoritos
  // (si favoritos.value está activo, fetchSites ya trae solo favoritos del backend)
  // Este filtro solo sirve cuando favoritos se combina con otros filtros cliente-side
  // pero en la práctica, cuando favoritos está activo, fetchSites ya filtra en backend

  // Filtro de búsqueda por texto
  if (f.searchText && f.searchText.trim() !== '') {
    // Función para quitar tildes/acentos
    const normalize = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '');
    const q = normalize(f.searchText.trim().toLowerCase());
    list = list.filter(site => {
      const nombre = normalize((site.name || site.nombre || '').toLowerCase());
      const descripcion = normalize((site.descripcion_breve || '').toLowerCase());
      const ciudad = normalize((site.ciudad?.nombre || site.ciudad || '').toLowerCase());
      const provincia = normalize((site.provincia || '').toLowerCase());
      const tags = normalize((site.tags || site.tags_names || site.sitio_compuesto_por_tag || [])
        .map(t => (typeof t === 'string' ? t : (t.name || t.nombre || '')))
        .join(' ')
        .toLowerCase());
      return (
        nombre.includes(q) ||
        descripcion.includes(q) ||
        ciudad.includes(q) ||
        provincia.includes(q) ||
        tags.includes(q)
      );
    });
  }

  // Función para quitar tildes/acentos
  const normalize = s => (s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '')
  // filter by city
  if (f.city) {
    const q = normalize(String(f.city).toLowerCase())
    list = list.filter(s => normalize(getCityName(s.ciudad).toLowerCase()).includes(q))
  }
  // filter by province
  if (f.province) {
    const q = normalize(String(f.province).toLowerCase())
    list = list.filter(s => normalize((s.provincia || '').toLowerCase()).includes(q))
  }
  // Tags ya se filtran en el servidor, no necesitamos filtrar aquí
  // Estado ya se filtra en el servidor, no necesitamos filtrar aquí

  // ordering
  if (f.orderBy === 'name') {
    list.sort((a, b) => {
      const na = (a.name || a.nombre || '').toString().toLowerCase()
      const nb = (b.name || b.nombre || '').toString().toLowerCase()
      return f.orderDir === 'asc' ? na.localeCompare(nb) : nb.localeCompare(na)
    })
  } else if (f.orderBy === 'created_at') {
    list.sort((a, b) => {
      const da = new Date(a.created_at || a.fecha_registro || a.createdAt || a.anio_inauguracion || 0).getTime() || 0
      const db = new Date(b.created_at || b.fecha_registro || b.createdAt || b.anio_inauguracion || 0).getTime() || 0
      return f.orderDir === 'asc' ? da - db : db - da
    })
  } else if (f.orderBy === 'rating') {
    // No ordenar aquí, ya viene ordenado del backend
  }

  // If the `recent` query param is present, limit to items created within the last week
  if (isRecentQuery.value) {
    const weekMs = 7 * 24 * 60 * 60 * 1000
    const now = Date.now()
    list = list.filter(it => {
      const ts = it && (it.created_at || it.fecha_registro)
      if (!ts) return false
      const d = new Date(ts)
      return !isNaN(d) && (now - d.getTime() <= weekMs)
    })
  }

  return list
})

// mapSites removed — map uses `sites`/modal props directly in this view

function applyFilters(filters) {
  filtersStore.setFilters(filters)
  page.value = 1
  fetchSites(searchText.value)
}
function clearAll() {
  // Prevenir múltiples ejecuciones
  if (isClearing.value) return
  isClearing.value = true
  
  try {
    // Limpiar filtros del store incluyendo parámetros geográficos
    filtersStore.clearFilters()
    
    // Limpiar componentes
    if (filtersPanelRef.value && typeof filtersPanelRef.value.clear === 'function') {
      filtersPanelRef.value.clear()
    }
    
    // Cerrar modal del mapa si está abierto
    showMobileMap.value = false
    
    // Limpiar URL de filtros sin disparar watchers
    router.replace({
      query: {
        orderBy: 'created_at',
        orderDir: 'desc',
        page: 1
      }
    })
    
    // Hacer fetch para obtener sitios sin filtros
    fetchSites()
  } finally {
    // Liberar el lock después de un pequeño delay
    setTimeout(() => {
      isClearing.value = false
    }, 500)
  }
}

async function onMapRadiusChanged(payload) {
  // payload: { lat, lng, radius_km }
  try {
    const base = API_URL
    const params = new URLSearchParams()
    params.append('lat', String(payload.lat))
    params.append('lng', String(payload.lng))
    params.append('radius_km', String(payload.radius_km))

    // include tags if any (append multiple 'tags' params)
    if (tags.value && tags.value.length) {
      tags.value.forEach(t => params.append('tags', String(t)))
    }

    // estado: map to capitalized expected values (Bueno/Regular/Malo) como CSV
    if (estado.value && estado.value.length) {
      const estadosCapitalizados = estado.value.map(e => 
        String(e).toLowerCase().replace(/^./, s => s.toUpperCase())
      )
      params.append('estado_conservacion', estadosCapitalizados.join(','))
    }

    // order mapping
    if (orderBy.value) {
      let order_by = 'latest'
      if (orderBy.value === 'created_at') order_by = 'latest'
      else if (orderBy.value === 'name') order_by = 'nombre'
      else if (orderBy.value === 'rating') {
        order_by = 'rating'
      }
      params.append('order_by', order_by)
      if (orderDir.value) params.append('order_dir', orderDir.value)
    }

    lat.value = payload.lat
    lng.value = payload.lng
    radius_km.value = payload.radius_km
    page.value = 1

    router.push({
      query: {
        ...route.query,
        lat: payload.lat,
        lng: payload.lng,
        radius_km: payload.radius_km
      }
    })

    // Request advanced_search and replace current sites with server result
    const url = `${base}/api/sites/advanced_search?${params.toString()}`
    const res = await fetch(url)
    const json = await res.json()
    const list = Array.isArray(json.data) ? json.data : []
    sites.value = list
    
    // Actualizar metadata de paginación desde la respuesta del servidor
    if (json.meta && json.meta.total !== undefined) {
      serverTotalPages.value = Math.max(1, Math.ceil(json.meta.total / pageSize))
    } else {
      // Si no hay meta.total, significa que todos los resultados están en una sola página
      serverTotalPages.value = 1
    }
    
    page.value = 1
  } catch (err) {
    console.error('Error fetching sites by map radius:', err)
  }
}
</script>

<template>
  <main class="min-h-screen bg-violet-50">
    <div class="max-w-full w-full mx-auto py-4 px-4 xl:px-8">
      <!-- Header -->
      <div class="mb-4 text-center">
        <h1 class="text-2xl md:text-3xl font-bold text-violet-900 mb-2">Listado de sitios</h1>
        <div v-if="fromSearch" class="text-sm text-gray-600">Coincidencias para "{{ route.query.q }}"</div>
      </div>

      <!-- Mobile controls -->
      <div class="md:hidden mb-4 flex gap-4 flex-wrap pb-5">
        <button @click="showMobileMap = !showMobileMap" class="px-3 py-2 bg-blue-600 text-white text-sm rounded-md hover:bg-blue-700 transition flex items-center gap-1">
          <svg class="w-4 h-4" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z" />
            <path stroke-linecap="round" stroke-linejoin="round" d="M15 11a3 3 0 11-6 0 3 3 0 016 0z" />
          </svg>
          Mapa
        </button>
        <button @click="clearAll" :disabled="isClearing" class="px-3 py-2 border cursor-pointer border-gray-300 bg-white text-gray-700 text-sm rounded-md hover:bg-gray-50 transition disabled:opacity-50 disabled:cursor-not-allowed">
          {{ isClearing ? 'Limpiando...' : 'Limpiar filtros' }}
        </button>
      </div>

      <!-- Desktop controls -->
      <div class="hidden md:flex gap-4 items-center mb-6 pb-5">
        <button @click="showMobileMap = !showMobileMap" class="px-4 py-2 cursor-pointer bg-blue-600 text-white rounded-md hover:bg-blue-700 transition flex items-center gap-2">
          <svg class="w-5 h-5" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z" />
            <path stroke-linecap="round" stroke-linejoin="round" d="M15 11a3 3 0 11-6 0 3 3 0 016 0z" />
          </svg>
          Ver Mapa
        </button>
        <button @click="clearAll" :disabled="isClearing" class="px-4 py-2 border cursor-pointer border-gray-300 bg-white text-gray-700 rounded-md hover:bg-gray-50 transition disabled:opacity-50 disabled:cursor-not-allowed">
          {{ isClearing ? 'Limpiando...' : 'Limpiar todos los filtros' }}
        </button>
      </div>

      <!-- Map Modal (Mobile & Desktop) -->
      <div v-if="showMobileMap" class="fixed inset-0 bg-black/50 z-50" @click="showMobileMap = false">
        <div class="absolute inset-4 md:inset-8 bg-white rounded-lg p-4 md:p-6" @click.stop>
          <div class="flex items-center justify-between mb-4">
            <h3 class="text-lg md:text-xl font-semibold">Mapa de sitios</h3>
            <button @click="showMobileMap = false" class="px-3 py-2 text-gray-600 hover:text-gray-800 hover:bg-gray-100 rounded-md transition">✕</button>
          </div>
          <div class="h-full">
            <MapView 
              ref="mapViewRef" 
              :allSites="sites" 
              :initial-lat="lat" 
              :initial-lng="lng" 
              :initial-radius="radius_km"
              @radius-changed="onMapRadiusChanged"
            />
          </div>
        </div>
      </div>

      <!-- Filters Panel -->
      <div class="mb-8">
        <FiltersPanel
          ref="filtersPanelRef"
          :citySuggestions="citySuggestions"
          :provinceSuggestions="provinceSuggestions"
          :tagSuggestions="tagSuggestions"
          @apply-filters="applyFilters"
          @clear-filters="clearAll"
        />
      </div>

      <!-- Sites grid -->
      <TransitionGroup
        v-if="pagedSites.length"
        tag="ul"
        class="grid grid-cols-1 pt-5 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-4 mb-8"
        name="fade-move"
        mode="out-in"
      >
        <li v-for="site in pagedSites" :key="site.id">
          <router-link
            :to="{ name: 'SiteDetail', params: { id: site.id }, state: { site } }"
            class="block focus:outline-none focus:ring-2 focus:ring-violet-300 rounded-lg"
            :aria-label="`Ver sitio ${site.nombre}`"
          >
            <SiteCard :site="site" />
          </router-link>
        </li>
      </TransitionGroup>
      <div v-else class="text-center text-lg text-gray-500 py-12">
        No hay sitios para mostrar.
      </div>

      <!-- Pagination -->
      <PaginationNav
        v-if="totalPages > 1 && (!hasClientSideFilters || filteredSites.length > pageSize)"
        :currentPage="currentPage"
        :totalPages="totalPages"
        @update:page="currentPage = $event"
        class="mt-8"
      />
    </div>
  </main>
</template>

<style>
/* Animación para el TransitionGroup */
.fade-move-enter-active,
.fade-move-leave-active {
  transition: all 0.1s cubic-bezier(0.4, 0, 0.2, 1);
}
.fade-move-enter-from {
  opacity: 0;
  transform: translateY(20px);
}
.fade-move-leave-to {
  opacity: 0;
  transform: translateY(-20px);
}
</style>
