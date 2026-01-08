<script setup>
import { checkForExpiredToken } from '@/helpers/helperToken'
import { onMounted } from 'vue'

onMounted(() => {
  checkForExpiredToken()
})

defineProps({
  site: {
    type: Object,
    required: true,
  },
})
function getConservationStatus(status) {
  const statusMap = {
    'EXCELENTE': { text: 'Excelente', color: 'green' },
    'BUENO': { text: 'Bueno', color: 'blue' },
    'REGULAR': { text: 'Regular', color: 'yellow' },
    'MALO': { text: 'Malo', color: 'orange' },
    'RUINOSO': { text: 'Ruinoso', color: 'red' },
  }
  return statusMap[status?.toUpperCase()] || { text: status || 'No especificado', color: 'gray' }
}

function getStatusClasses(status) {
  const color = getConservationStatus(status).color
  const classMap = {
    'green': 'bg-green-100 text-green-800',
    'blue': 'bg-blue-100 text-blue-800',
    'yellow': 'bg-yellow-100 text-yellow-800',
    'orange': 'bg-orange-100 text-orange-800',
    'red': 'bg-red-100 text-red-800',
    'gray': 'bg-gray-100 text-gray-800'
  }
  return classMap[color] || 'bg-gray-100 text-gray-800'
}

function getStatusDotClasses(status) {
  const color = getConservationStatus(status).color
  const classMap = {
    'green': 'bg-green-400',
    'blue': 'bg-blue-400',
    'yellow': 'bg-yellow-400',
    'orange': 'bg-orange-400',
    'red': 'bg-red-400',
    'gray': 'bg-gray-400'
  }
  return classMap[color] || 'bg-gray-400'
}
</script>

<template>
  <article class="bg-white rounded-xl shadow-lg p-6 sm:p-8">
    <header class="mb-6">
      <h2 class="text-xl sm:text-2xl font-semibold text-gray-900 flex items-center">
        <svg class="w-6 h-6 mr-3 text-violet-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
        </svg>
        Detalles del Sitio
      </h2>
    </header>

    <div class="space-y-8">
      <!-- Description -->
      <section>
        <h3 class="text-lg font-semibold text-gray-700 mb-4">Descripción Completa</h3>
        <div class="bg-gray-50 rounded-lg p-4 sm:p-6">
          <p class="text-sm sm:text-base leading-relaxed text-gray-700 whitespace-pre-line">
            {{ site.descripcion_completa || site.description || 'No hay descripción disponible.' }}
          </p>
        </div>
      </section>

      <!-- Key Information Grid -->
      <section class="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <!-- Inauguration Year -->
        <article class="bg-gradient-to-br from-violet-50 to-purple-50 rounded-xl p-6 border border-violet-100">
          <header class="flex items-center mb-4">
            <div class="bg-violet-100 p-2 rounded-lg mr-3">
              <svg class="w-6 h-6 text-violet-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
              </svg>
            </div>
            <h4 class="text-lg font-semibold text-gray-700">Año de Inauguración</h4>
          </header>
          <data class="text-3xl sm:text-4xl font-bold text-violet-600" value="{{ site.anio_inauguracion }}">
            {{ site.anio_inauguracion || 'N/A' }}
          </data>
        </article>

        <!-- Conservation Status -->
        <article class="bg-gradient-to-br from-blue-50 to-indigo-50 rounded-xl p-6 border border-blue-100">
          <header class="flex items-center mb-4">
            <div class="bg-blue-100 p-2 rounded-lg mr-3">
              <svg class="w-6 h-6 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
              </svg>
            </div>
            <h4 class="text-lg font-semibold text-gray-700">Estado de Conservación</h4>
          </header>
          <div className="pt-3">
            <span 
              :class="getStatusClasses(site.estado_conservacion)"
              class="inline-flex items-center px-4 py-2 rounded-full text-sm font-semibold border-2 shadow-sm"
            >
              <span 
                :class="getStatusDotClasses(site.estado_conservacion)"
                class="w-3 h-3 mr-3 rounded-full"
              ></span>
              {{ getConservationStatus(site.estado_conservacion).text }}
            </span>
          </div>
        </article>
      </section>

      <!-- Additional Information -->
      <div v-if="site.fecha_registro" class="border-t border-gray-200 pt-8">
        <h3 class="text-lg font-semibold text-gray-700 mb-6">Información Adicional</h3>
        <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div class="flex items-center bg-gray-50 p-4 rounded-lg">
            <svg class="w-5 h-5 mr-3 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            <div>
              <span class="text-sm text-gray-500 block">Registrado</span>
              <span class="font-semibold text-gray-900">
                {{ new Date(site.fecha_registro).toLocaleDateString('es-ES') }}
              </span>
            </div>
          </div>
         
        </div>
      </div>
    </div>
  </article>
</template>

<style scoped>
/* Estilos específicos del componente */
</style>