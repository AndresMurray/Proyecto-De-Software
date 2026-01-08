<script setup>
import SiteMap from './SiteMap.vue'
defineProps({
  site: {
    type: Object,
    required: true,
  },
})

function formatCoordinate(value, type) {
  if (!value) return 'No disponible'
  const direction = type === 'lat' ? (value >= 0 ? 'N' : 'S') : (value >= 0 ? 'E' : 'O')
  return `${Math.abs(value).toFixed(6)}° ${direction}`
}

function getCityName(ciudad) {
  if (!ciudad) return 'No especificada'
  
  const match = String(ciudad).match(/nombre=([^,)]+)/)
  return match ? match[1] : 'No especificada'
}
</script>

<template>
  <section class="bg-white rounded-xl shadow-lg p-6">
    <header class="mb-6">
      <h2 class="text-lg sm:text-xl font-semibold text-gray-900 flex items-center">
        <div class="bg-violet-100 p-2 rounded-lg mr-3">
          <svg class="w-5 h-5 text-violet-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z" />
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 11a3 3 0 11-6 0 3 3 0 016 0z" />
          </svg>
        </div>
        Ubicación
      </h2>
    </header>
    
    <div class="space-y-8">
      <!-- City and Province -->
      <address class="bg-gray-50 rounded-lg p-6 not-italic">
        <h3 class="font-semibold text-gray-700 mb-4">Dirección</h3>
        <section class="space-y-4">
          <article class="flex items-center">
            <div class="bg-white p-2 rounded-lg mr-3 shadow-sm">
              <svg class="w-4 h-4 text-gray-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 21V5a2 2 0 00-2-2H7a2 2 0 00-2 2v16m14 0h2m-2 0h-5m-9 0H3m2 0h5M9 7h1m-1 4h1m4-4h1m-1 4h1m-5 10v-5a1 1 0 011-1h2a1 1 0 011 1v5m-4 0h4" />
              </svg>
            </div>
            <div>
              <span class="text-xs text-gray-500 block">Ciudad</span>
              <span class="font-semibold text-gray-900">{{ getCityName(site.ciudad) }}</span>
            </div>
          </article>
          <article class="flex items-center">
            <div class="bg-white p-2 rounded-lg mr-3 shadow-sm">
              <svg class="w-4 h-4 text-gray-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 20l-5.447-2.724A1 1 0 013 16.382V5.618a1 1 0 011.447-.894L9 7m0 13l6-3m-6 3V7m6 10l4.553 2.276A1 1 0 0021 18.382V7.618a1 1 0 00-.553-.894L15 4m0 13V4m0 0L9 7" />
              </svg>
            </div>
            <div>
              <span class="text-xs text-gray-500 block">Provincia</span>
              <span class="font-semibold text-gray-900">{{ site.provincia || 'No especificada' }}</span>
            </div>
          </article>
        </section>
      </address>

      <!-- Coordinates -->
      <div v-if="site.lat || site.lon || site.latitud || site.longitud" class="bg-blue-50 rounded-lg p-6 border border-blue-100">
        <h3 class="font-semibold text-gray-700 mb-4 flex items-center">
          <svg class="w-4 h-4 mr-2 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 20l-5.447-2.724A1 1 0 013 16.382V5.618a1 1 0 011.447-.894L9 7m0 13l6-3m-6 3V7m6 10l4.553 2.276A1 1 0 0021 18.382V7.618a1 1 0 00-.553-.894L15 4m0 13V4m0 0L9 7" />
          </svg>
          Coordenadas GPS
        </h3>
        <div class="space-y-3 text-sm">
          <div class="flex justify-between items-center">
            <span class="text-gray-600">Latitud:</span>
            <span class="font-mono bg-white px-2 py-1 rounded shadow-sm">{{ formatCoordinate(site.lat || site.latitud, 'lat') }}</span>
          </div>
          <div class="flex justify-between items-center">
            <span class="text-gray-600">Longitud:</span>
            <span class="font-mono bg-white px-2 py-1 rounded shadow-sm">{{ formatCoordinate(site.lon || site.longitud, 'lon') }}</span>
          </div>
        </div>
      </div>

      <!-- Map -->
      <div v-if="site.lat || site.latitud" class="pt-2">
        <SiteMap :site="site" />
      </div>
    </div>
  </section>
</template>

<script>
export default {
  methods: {
    openMap() {
      const lat = this.site.lat || this.site.latitud
      const lon = this.site.lon || this.site.longitud
      if (lat && lon) {
        const url = `https://www.google.com/maps?q=${lat},${lon}`
        window.open(url, '_blank')
      }
    }
  }
}
</script>

<style scoped>
/* Estilos específicos del componente */
</style>