<script setup>
const props = defineProps({
  site: {
    type: Object,
    required: true,
  },
})

function formatDate(dateString) {
  if (!dateString) return 'No disponible'
  return new Date(dateString).toLocaleDateString('es-ES', {
    year: 'numeric',
    month: 'long',
    day: 'numeric'
  })
}
</script>

<template>
  <header class="bg-white rounded-xl shadow-lg p-6 sm:p-8">
    <div class="flex flex-col lg:flex-row lg:items-start lg:justify-between">
      <div class="flex-1 min-w-0">
        <h1 class="text-2xl sm:text-3xl lg:text-4xl font-bold text-gray-900 mb-3 break-words">
          {{ site.nombre || site.name }}
        </h1>
        <p class="text-base sm:text-lg text-gray-600 mb-6 leading-relaxed">
          {{ site.descripcion_breve || site.description }}
        </p>
        <div class="flex flex-wrap gap-4 text-xs sm:text-sm text-gray-500">
          <span class="flex items-center bg-gray-50 px-3 py-2 rounded-lg">
            <svg class="w-4 h-4 mr-2 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
            </svg>
            <span class="font-medium">Registrado:</span>
            <span class="ml-1">{{ formatDate(site.fecha_registro) }}</span>
          </span>
          <span class="flex items-center bg-gray-50 px-3 py-2 rounded-lg">
            <svg class="w-4 h-4 mr-2 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
            </svg>
            <span class="font-medium">Visible:</span>
            <span class="ml-1">{{ site.visible ? 'Sí' : 'No' }}</span>
          </span>
        </div>
      </div>
      
      <!-- Status Badge -->
      <div class="mt-6 lg:mt-0 lg:ml-8 flex-shrink-0">
        <span 
          :class="{
            'bg-green-100 text-green-800 border-green-200': site.visible,
            'bg-red-100 text-red-800 border-red-200': !site.visible
          }"
          class="inline-flex items-center px-4 py-2 rounded-full text-sm font-semibold border-2 shadow-sm"
        >
          <span 
            :class="{
              'bg-green-500': site.visible,
              'bg-red-500': !site.visible
            }"
            class="w-3 h-3 mr-3 rounded-full shadow-sm"
          ></span>
          {{ site.visible ? 'Sitio Público' : 'Sitio Privado' }}
        </span>
      </div>
    </div>
  </header>
</template>

<style scoped>
/* Estilos específicos del componente si son necesarios */
</style>