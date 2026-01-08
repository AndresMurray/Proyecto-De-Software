import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useFiltersStore = defineStore('filters', () => {
  // Estado de filtros y paginación
  const searchText = ref('')
  const city = ref('')
  const province = ref('')
  const tags = ref([])
  const estado = ref([])
  const orderBy = ref('created_at')
  const orderDir = ref('desc')
  const page = ref(1)
  // Filtro de favoritos
  const favoritos = ref(false)
  // Filtros geográficos
  const lat = ref(null)
  const lng = ref(null)
  const radius_km = ref(null)

  // Métodos para setear filtros
  function setFilters(f) {
    searchText.value = f.searchText || ''
    city.value = f.city || ''
    province.value = f.province || ''
    tags.value = Array.isArray(f.tags) ? [...f.tags] : []
    estado.value = Array.isArray(f.estado) ? [...f.estado] : []
    orderBy.value = f.orderBy || 'created_at'
    orderDir.value = f.orderDir || 'desc'
    page.value = f.page ? parseInt(f.page) : 1
    favoritos.value = !!f.favoritos
    lat.value = f.lat ?? null
    lng.value = f.lng ?? null
    radius_km.value = f.radius_km ?? null
  }

  function clearFilters() {
    searchText.value = ''
    city.value = ''
    province.value = ''
    tags.value = []
    estado.value = []
    orderBy.value = 'created_at'
    orderDir.value = 'desc'
    page.value = 1
    favoritos.value = false
    lat.value = null
    lng.value = null
    radius_km.value = null
  }

  return {
    searchText, city, province, tags, estado, orderBy, orderDir, page, favoritos, lat, lng, radius_km,
    setFilters, clearFilters
  }
})
