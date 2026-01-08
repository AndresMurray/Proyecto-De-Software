<template>
  <aside>
    <!-- Mobile: botón para mostrar/ocultar filtros -->
    <div class="md:hidden mb-3">
      <button @click="showFilters = !showFilters" class="w-full px-3 py-2 bg-violet-600 text-white text-sm rounded-md flex items-center justify-between">
        <span>Filtros</span>
        <svg :class="{'rotate-180': showFilters}" class="w-4 h-4 transition-transform" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" d="M19 9l-7 7-7-7" />
        </svg>
      </button>
    </div>

    <!-- Overlay for mobile when filters are open -->
    <div v-if="showFilters" class="fixed inset-0 bg-black/40 z-40 md:hidden" @click="showFilters = false"></div>

    <!-- Mobile modal panel -->
    <transition name="slide-down">
      <div v-if="showFilters" class="fixed inset-x-3 top-16 z-50 bg-white rounded-lg shadow-lg p-4 md:hidden">
        <div class="flex items-center justify-between mb-3">
          <h2 class="text-lg font-semibold">Filtros</h2>
          <button @click="showFilters = false" aria-label="Cerrar filtros" class="px-2 py-1 text-gray-600 hover:text-gray-800">✕</button>
        </div>
        <div class="overflow-auto max-h-[70vh]">
          <!-- Contenido de filtros para mobile -->
          <div class="space-y-4">
            <!-- Buscar -->
            <div>
              <input v-model="searchText" type="text" placeholder="Buscar por texto..." class="border border-gray-300 rounded-lg px-4 py-3 w-full text-sm focus:ring-2 focus:ring-violet-500 focus:border-violet-500 transition-colors" />
            </div>

            <!-- Ciudad -->
            <div class="relative">
              <label class="block text-sm font-semibold text-gray-800 mb-2">Ciudad</label>
              <input v-model="cityInput" @input="onCityInput" class="w-full border border-gray-300 rounded-lg px-4 py-3 text-sm focus:ring-2 focus:ring-violet-500 focus:border-violet-500 transition-colors" placeholder="Ingresar ciudad..." type="text" />
              <ul v-if="citySuggestionsFiltered.length && showCitySuggestions" class="absolute z-10 w-full border border-gray-200 bg-white mt-1 max-h-40 overflow-auto shadow-lg rounded-lg">
                <li v-for="s in citySuggestionsFiltered" :key="s" @click="selectCity(s)" class="px-4 py-3 hover:bg-violet-50 cursor-pointer text-sm border-b last:border-b-0">{{ s }}</li>
              </ul>
            </div>

            <!-- Provincia -->
            <div class="relative">
              <label class="block text-sm font-semibold text-gray-800 mb-2">Provincia</label>
              <input v-model="provinceInput" @input="onProvinceInput" class="w-full border border-gray-300 rounded-lg px-4 py-3 text-sm focus:ring-2 focus:ring-violet-500 focus:border-violet-500 transition-colors" placeholder="Ingresar provincia..." type="text" />
              <ul v-if="provinceSuggestionsFiltered.length && showProvinceSuggestions" class="absolute z-10 w-full border border-gray-200 bg-white mt-1 max-h-40 overflow-auto shadow-lg rounded-lg">
                <li v-for="s in provinceSuggestionsFiltered" :key="s" @click="selectProvince(s)" class="px-4 py-3 hover:bg-violet-50 cursor-pointer text-sm border-b last:border-b-0">{{ s }}</li>
              </ul>
            </div>

            <!-- Tags -->
            <div class="relative">
              <label class="block text-sm font-semibold text-gray-800 mb-2">Tags (máximo 5)</label>
              <div class="flex gap-3">
                <input v-model="tagInput" @input="onTagInput" @keydown.enter.prevent="addTagFromInput" class="flex-1 border border-gray-300 rounded-lg px-4 py-3 text-sm focus:ring-2 focus:ring-violet-500 focus:border-violet-500 transition-colors" placeholder="Agregar tag..." type="text" />
                <button @click="addTagFromInput" class="px-4 py-3 bg-violet-600 hover:bg-violet-700 text-white rounded-lg text-sm font-medium transition-colors shadow-sm">+</button>
              </div>
              <ul v-if="tagSuggestionsFiltered.length && showTagSuggestions" class="absolute z-10 w-full border border-gray-200 bg-white mt-1 max-h-40 overflow-auto shadow-lg rounded-lg">
                <li v-for="s in tagSuggestionsFiltered" :key="s" @click="addTag(s)" class="px-4 py-3 hover:bg-violet-50 cursor-pointer text-sm border-b last:border-b-0">{{ s }}</li>
              </ul>

              <div v-if="selectedTags.length" class="mt-3 flex flex-wrap gap-2">
                <span v-for="(t, idx) in selectedTags" :key="t" class="bg-violet-100 text-violet-700 px-3 py-1.5 rounded-full text-xs flex items-center gap-2 border border-violet-200">
                  {{ t }}
                  <button @click="removeTag(idx)" class="text-violet-500 hover:text-violet-700 ml-1 font-bold">×</button>
                </span>
              </div>
            </div>

            <!-- Estado -->
            <div class="bg-gray-50 rounded-lg p-4">
              <label class="block text-sm font-semibold text-gray-800 mb-3">Estado de conservación</label>
              <div class="space-y-3">
                <label class="flex items-center text-sm cursor-pointer hover:bg-white rounded px-2 py-1 transition-colors">
                  <input type="checkbox" value="bueno" v-model="estadosSeleccionados" class="mr-3 h-4 w-4 text-violet-600 focus:ring-violet-500 border-gray-300 rounded" />
                  <span class="text-gray-700 pl-3">Bueno</span>
                </label>
                <label class="flex items-center text-sm cursor-pointer hover:bg-white rounded px-2 py-1 transition-colors">
                  <input type="checkbox" value="regular" v-model="estadosSeleccionados" class="mr-3 h-4 w-4 text-violet-600 focus:ring-violet-500 border-gray-300 rounded" />
                  <span class="text-gray-700 pl-3">Regular</span>
                </label>
                <label class="flex items-center text-sm cursor-pointer hover:bg-white rounded px-2 py-1 transition-colors">
                  <input type="checkbox" value="malo" v-model="estadosSeleccionados" class="mr-3 h-4 w-4 text-violet-600 focus:ring-violet-500 border-gray-300 rounded" />
                  <span class="text-gray-700 pl-3">Malo</span>
                </label>
              </div>
            </div>

            <!-- Favoritos -->
            <div v-if="isAuthenticated" class="bg-blue-50 rounded-lg p-4">
              <label class="flex items-center text-sm cursor-pointer">
                <input type="checkbox" v-model="favoritos" class="mr-3 h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded" />
                <span class="text-blue-800 font-medium">Solo sitios favoritos</span>
              </label>
            </div>

            <!-- Ordenar -->
            <div>
              <label class="block text-sm font-semibold text-gray-800 mb-2 ">Ordenar por</label>
              <div class="grid grid-cols-2 gap-4">
                <select v-model="orderBy" class="border border-gray-300 rounded-lg pb-5 px-4 py-3 text-sm focus:ring-2 focus:ring-violet-500 focus:border-violet-500 transition-colors bg-white">
                  <option value="created_at">Fecha de registro</option>
                  <option value="name">Nombre</option>
                  <option value="best">Mejor rankeados</option>
                </select>
                <select v-model="orderDir" class="border border-gray-300 rounded-lg px-4 pt-5 py-3 text-sm focus:ring-2 focus:ring-violet-500 focus:border-violet-500 transition-colors bg-white">
                  <option value="desc">Descendente</option>
                  <option value="asc">Ascendente</option>
                </select>
              </div>
            </div>
          </div>

          <!-- Botones -->
          <div class="mt-6 pt-4 border-t border-gray-200 flex gap-4 justify-center">
          
            <button @click="apply" class="px-8 py-3 bg-violet-600 hover:bg-violet-700 text-white rounded-lg text-sm font-medium transition-all shadow-md hover:shadow-lg">
              Aplicar Filtros
            </button>
          </div>
        </div>
      </div>
    </transition>

    <!-- Desktop: panel horizontal -->
    <div class="hidden md:block bg-white p-6 rounded-xl shadow-sm border border-gray-100">
      <h2 class="text-xl font-bold text-gray-800 mb-6 pb-3 border-b border-gray-200">Filtros de búsqueda</h2>
      
      <!-- Buscar -->
      <div class="mb-6">
        <input v-model="searchText" type="text" placeholder="Buscar por texto..." class="border border-gray-300 rounded-lg px-4 py-3 w-full text-base focus:ring-2 focus:ring-violet-500 focus:border-violet-500 transition-colors" />
      </div>

      <!-- Grid de filtros -->
      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6 mb-6">
        <!-- Ciudad -->
        <div class="relative">
          <label class="block text-sm font-semibold text-gray-800 mb-2">Ciudad</label>
          <input v-model="cityInput" @input="onCityInput" class="w-full border border-gray-300 rounded-lg px-4 py-3 text-sm focus:ring-2 focus:ring-violet-500 focus:border-violet-500 transition-colors" placeholder="Ingresar ciudad..." type="text" />
          <ul v-if="citySuggestionsFiltered.length && showCitySuggestions" class="absolute z-10 w-full border border-gray-200 bg-white mt-1 max-h-40 overflow-auto shadow-lg rounded-lg">
            <li v-for="s in citySuggestionsFiltered" :key="s" @click="selectCity(s)" class="px-4 py-3 hover:bg-violet-50 cursor-pointer border-b last:border-b-0 text-sm">{{ s }}</li>
          </ul>
        </div>

        <!-- Provincia -->
        <div class="relative">
          <label class="block text-sm font-semibold text-gray-800 mb-2">Provincia</label>
          <input v-model="provinceInput" @input="onProvinceInput" class="w-full border border-gray-300 rounded-lg px-4 py-3 text-sm focus:ring-2 focus:ring-violet-500 focus:border-violet-500 transition-colors" placeholder="Ingresar provincia..." type="text" />
          <ul v-if="provinceSuggestionsFiltered.length && showProvinceSuggestions" class="absolute z-10 w-full border border-gray-200 bg-white mt-1 max-h-40 overflow-auto shadow-lg rounded-lg">
            <li v-for="s in provinceSuggestionsFiltered" :key="s" @click="selectProvince(s)" class="px-4 py-3 hover:bg-violet-50 cursor-pointer border-b last:border-b-0 text-sm">{{ s }}</li>
          </ul>
        </div>

        <!-- Tags -->
        <div class="relative">
          <label class="block text-sm font-semibold text-gray-800 mb-2">Tags (máximo 5)</label>
          <div class="flex gap-2">
            <input v-model="tagInput" @input="onTagInput" @keydown.enter.prevent="addTagFromInput" class="flex-1 border border-gray-300 rounded-lg px-4 py-3 text-sm focus:ring-2 focus:ring-violet-500 focus:border-violet-500 transition-colors" placeholder="Agregar tag..." type="text" />
            <button @click="addTagFromInput" class="px-4 py-3 bg-violet-600 hover:bg-violet-700 text-white rounded-lg font-medium transition-colors shadow-sm text-sm">+</button>
          </div>
          <ul v-if="tagSuggestionsFiltered.length && showTagSuggestions" class="absolute z-10 w-full border border-gray-200 bg-white mt-1 max-h-40 overflow-auto shadow-lg rounded-lg">
            <li v-for="s in tagSuggestionsFiltered" :key="s" @click="addTag(s)" class="px-4 py-3 hover:bg-violet-50 cursor-pointer border-b last:border-b-0 text-sm">{{ s }}</li>
          </ul>

          <div v-if="selectedTags.length" class="mt-3 flex flex-wrap gap-2">
            <span v-for="(t, idx) in selectedTags" :key="t" class="bg-violet-100 text-violet-700 px-3 py-1 rounded-full text-xs flex items-center gap-1 border border-violet-200">
              {{ t }}
              <button @click="removeTag(idx)" class="text-violet-500 hover:text-violet-700 ml-1 font-bold">×</button>
            </span>
          </div>
        </div>

        <!-- Estado -->
        <div class="bg-gray-50 rounded-lg p-4">
          <label class="block text-sm font-semibold text-gray-800 mb-3">Estado de conservación</label>
          <div class="space-y-2">
            <label class="flex items-center cursor-pointer hover:bg-white rounded px-2 py-1 transition-colors">
              <input type="checkbox" value="bueno" v-model="estadosSeleccionados" class="mr-3 h-4 w-4 text-violet-600 focus:ring-violet-500 border-gray-300 rounded" />
              <span class="text-gray-700 font-medium text-sm pl-3">Bueno</span>
            </label>
            <label class="flex items-center cursor-pointer hover:bg-white rounded px-2 py-1 transition-colors">
              <input type="checkbox" value="regular" v-model="estadosSeleccionados" class="mr-3 h-4 w-4 text-violet-600 focus:ring-violet-500 border-gray-300 rounded" />
              <span class="text-gray-700 font-medium text-sm pl-3">Regular</span>
            </label>
            <label class="flex items-center cursor-pointer hover:bg-white rounded px-2 py-1 transition-colors">
              <input type="checkbox" value="malo" v-model="estadosSeleccionados" class="mr-3 h-4 w-4 text-violet-600 focus:ring-violet-500 border-gray-300 rounded" />
              <span class="text-gray-700 font-medium pl-3 text-sm">Malo</span>
            </label>
          </div>
        </div>

        <!-- Favoritos -->
        <div v-if="isAuthenticated" class="bg-blue-50 rounded-lg p-4">
          <label class="block text-sm font-semibold text-gray-800 mb-2">Favoritos</label>
          <label class="flex items-center cursor-pointer">
            <input type="checkbox" v-model="favoritos" class="mr-3 h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded" />
            <span class="text-blue-800 font-medium text-sm pl-3">Solo sitios favoritos</span>
          </label>
        </div>

        <!-- Ordenar -->
        <div>
          <label class="block text-sm font-semibold text-gray-800 mb-2">Ordenar por</label>
          <div class="space-y-2">
            <select v-model="orderBy" class="w-full border border-gray-300 rounded-lg px-4 py-3 text-sm focus:ring-2 focus:ring-violet-500 focus:border-violet-500 transition-colors bg-white">
              <option value="created_at">Fecha de registro</option>
              <option value="name">Nombre</option>
              <option value="best">Mejor rankeados</option>
            </select>
            <select v-model="orderDir" class="w-full border border-gray-300 rounded-lg px-4 py-3 text-sm focus:ring-2 focus:ring-violet-500 focus:border-violet-500 transition-colors bg-white">
              <option value="desc">Descendente</option>
              <option value="asc">Ascendente</option>
            </select>
          </div>
        </div>
      </div>

      <!-- Botones -->
      <div class="flex gap-4 justify-center pt-5">
       
        <button @click="apply" class="px-8 py-3 bg-violet-600 cursor-pointer hover:bg-violet-700 text-white rounded-lg font-medium transition-all shadow-md hover:shadow-lg">
          Aplicar Filtros
        </button>
      </div>
    </div>
  </aside>
</template>

<script setup>

import { ref, computed, watch } from 'vue'
import { useFiltersStore } from '@/stores/filters'
import { useAuthStore } from '@/stores/auth'
import { storeToRefs } from 'pinia'

const showFilters = ref(false)
const props = defineProps({
  citySuggestions: { type: Array, default: () => [] },
  provinceSuggestions: { type: Array, default: () => [] },
  tagSuggestions: { type: Array, default: () => [] }
})
const emit = defineEmits(['apply-filters', 'clear-filters'])

// Auth store
const auth = useAuthStore()
const { isAuthenticated } = storeToRefs(auth)

// Pinia store
const filtersStore = useFiltersStore()
const {
  searchText, city, province, tags, estado, orderBy, orderDir, favoritos
} = storeToRefs(filtersStore)






// Form state
const cityInput = ref(city.value || '')
const provinceInput = ref(province.value || '')
const tagInput = ref('')
const selectedTags = ref((props.tagSuggestions && [...props.tagSuggestions]) || [])
const estadosSeleccionados = ref(Array.isArray(estado.value) ? [...estado.value] : [])

// Sincroniza los checkboxes con el store cuando cambia el filtro global
watch(estado, (newVal) => {
  estadosSeleccionados.value = Array.isArray(newVal) ? [...newVal] : []
})

// Sincroniza los inputs/selects con el store cuando cambian los filtros globales
watch(city, (newVal) => {
  cityInput.value = newVal || ''
})
watch(province, (newVal) => {
  provinceInput.value = newVal || ''
})
watch(tags, (newVal) => {
  selectedTags.value = Array.isArray(newVal) ? [...newVal] : []
})
watch(searchText, (newVal) => {
  searchText.value = newVal || ''
})
watch(favoritos, (newVal) => {
  favoritos.value = !!newVal
})
watch(orderBy, (newVal) => {
  orderBy.value = newVal || 'created_at'
})
watch(orderDir, (newVal) => {
  orderDir.value = newVal || 'desc'
})


// Suggestions state
const showCitySuggestions = ref(false)
const showProvinceSuggestions = ref(false)
const showTagSuggestions = ref(false)


// Computed suggestions
const citySuggestionsFiltered = computed(() => {
  const q = String(cityInput.value || '').toLowerCase()
  return q ? props.citySuggestions.filter(s => String(s).toLowerCase().includes(q)).slice(0, 8) : []
})

const provinceSuggestionsFiltered = computed(() => {
  const q = String(provinceInput.value || '').toLowerCase()
  return q ? props.provinceSuggestions.filter(s => String(s).toLowerCase().includes(q)).slice(0, 8) : []
})

const tagSuggestionsFiltered = computed(() => {
  const q = String(tagInput.value || '').toLowerCase()
  return q ? props.tagSuggestions.filter(s => String(s).toLowerCase().includes(q)).slice(0, 8) : []
})

// Watch for external filter changes
watch(
  () => props.initialFilters,
  (newVal) => {
    if (!newVal) return
    searchText.value = newVal.searchText || ''
    cityInput.value = newVal.city || ''
    provinceInput.value = newVal.province || ''
    selectedTags.value = Array.isArray(newVal.tags) ? [...newVal.tags] : []
    //estadosSeleccionados.value = Array.isArray(newVal.estado) ? [...newVal.estado] : []
    orderBy.value = newVal.orderBy || 'created_at'
    orderDir.value = newVal.orderDir || 'desc'
    favoritos.value = !!newVal.favoritos
  },
  { immediate: true, deep: true }
)

// Suggestion handlers
function onCityInput() { 
  showCitySuggestions.value = !!citySuggestionsFiltered.value.length 
}

function onProvinceInput() { 
  showProvinceSuggestions.value = !!provinceSuggestionsFiltered.value.length 
}

function selectCity(value) { 
  cityInput.value = value
  city.value = value
  showCitySuggestions.value = false
}
function selectProvince(value) { 
  provinceInput.value = value
  province.value = value
  showProvinceSuggestions.value = false
}
function onTagInput() { 
  showTagSuggestions.value = !!tagSuggestionsFiltered.value.length 
}



// Tag handlers
function addTagFromInput() {
  const t = String(tagInput.value || '').trim()
  if (!t) return
  addTag(t)
}

function addTag(t) {
  if (selectedTags.value.includes(t)) { 
    tagInput.value = ''
    return 
  }
  if (selectedTags.value.length >= 5) return
  selectedTags.value.push(t)
  tagInput.value = ''
  showTagSuggestions.value = false
}

function removeTag(idx) { 
  selectedTags.value.splice(idx, 1) 
}

// Actions
function apply() {
  // Sincronizar valores locales con el store antes de emitir/aplicar
  city.value = cityInput.value
  province.value = provinceInput.value
  tags.value = selectedTags.value.slice()
  // sincronizar estados seleccionados con el store
  estado.value = Array.isArray(estadosSeleccionados.value) ? estadosSeleccionados.value.slice() : []
  // Si usás estadosSeleccionados, también sincronizalo aquí
  // estado.value = estadosSeleccionados.value.slice()
  emit('apply-filters', {
    city: city.value || null,
    province: province.value || null,
    tags: tags.value.slice(),
    estado: Array.isArray(estado.value) ? estado.value.map(e => String(e).toLowerCase()) : null,
    orderBy: orderBy.value,
    orderDir: orderDir.value,
    searchText: searchText.value || '',
    favoritos: favoritos.value
  })
  showFilters.value = false
}

function clear() {
  cityInput.value = ''
  provinceInput.value = ''
  selectedTags.value = []
  estadosSeleccionados.value = []
  //estadosSeleccionados.value = []
  orderBy.value = 'created_at'
  orderDir.value = 'desc'
  searchText.value = ''
  favoritos.value = false
  emit('clear-filters')
  showFilters.value = false
}

// Expose clear to parent if needed
defineExpose({ clear })
</script>

<style scoped>
.slide-down-enter-active, 
.slide-down-leave-active { 
  transition: transform 0.2s ease, opacity 0.2s ease;
}

.slide-down-enter-from { 
  transform: translateY(-10px); 
  opacity: 0; 
}

.slide-down-enter-to { 
  transform: translateY(0); 
  opacity: 1; 
}

.slide-down-leave-from { 
  transform: translateY(0); 
  opacity: 1; 
}

.slide-down-leave-to { 
  transform: translateY(-10px); 
  opacity: 0; 
}
</style>
