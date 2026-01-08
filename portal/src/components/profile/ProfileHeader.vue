<script setup>
defineProps({
  userData: {
    type: Object,
    required: true
  },
  reviewsCount: {
    type: Number,
    default: 0
  },
  favoritesCount: {
    type: Number,
    default: 0
  }
})

const emit = defineEmits(['edit-profile'])
</script>

<template>
  <div class="bg-linear-to-r from-indigo-50 to-purple-50 rounded-xl md:rounded-2xl shadow-lg md:shadow-xl p-4 md:p-6 lg:p-8 border border-indigo-100 lg:sticky lg:top-8">
    <div class="flex flex-col items-center text-center space-y-4 md:space-y-5 lg:space-y-6">
      <!-- Avatar con botón de subir foto -->
      <div class="relative group">
        <!-- Mostrar foto si existe, sino mostrar avatar por defecto -->
        <div v-if="userData.foto" class="w-24 h-24 md:w-28 md:h-28 lg:w-32 lg:h-32 rounded-full overflow-hidden shadow-md md:shadow-lg ring-2 md:ring-4 ring-white">
          <img 
            :src="userData.foto" 
            :alt="`Foto de ${userData.nombre}`"
            class="w-full h-full object-cover"
          />
        </div>
        <div v-else class="w-24 h-24 md:w-28 md:h-28 lg:w-32 lg:h-32 bg-linear-to-br from-indigo-400 to-purple-500 rounded-full flex items-center justify-center shadow-md md:shadow-lg ring-2 md:ring-4 ring-white">
          <svg
            class="w-12 h-12 md:w-14 md:h-14 lg:w-16 lg:h-16 text-white"
            fill="currentColor"
            viewBox="0 0 20 20"
            xmlns="http://www.w3.org/2000/svg"
          >
            <path
              fill-rule="evenodd"
              d="M10 9a3 3 0 100-6 3 3 0 000 6zm-7 9a7 7 0 1114 0H3z"
              clip-rule="evenodd"
            />
          </svg>
        </div>
      </div>
      
      <!-- Información del Usuario -->
      <div class="space-y-2 md:space-y-3 w-full">
        <h1 class="text-xl md:text-2xl lg:text-3xl font-bold bg-linear-to-r from-indigo-600 to-purple-600 bg-clip-text text-transparent">
          {{ userData.nombre }} {{ userData.apellido }}
        </h1>
        <div class="flex items-center justify-center space-x-2 text-gray-600">
          <svg class="w-4 h-4 md:w-5 md:h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path
              stroke-linecap="round"
              stroke-linejoin="round"
              stroke-width="2"
              d="M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"
            />
          </svg>
          <p class="text-sm md:text-base break-all">{{ userData.email }}</p>
        </div>
        
        <!-- Estadísticas con tarjetas -->
        <div class="flex justify-center gap-2 md:gap-3 mt-4 md:mt-6 pb-5">
          <div class="bg-white rounded-lg md:rounded-xl px-2 py-2 md:px-3 md:py-2 shadow-sm md:shadow-md border border-indigo-100 hover:shadow-lg transition-shadow flex-1">
            <div class="flex flex-col items-center space-y-1">
              <svg class="w-3 h-3 md:w-4 md:h-4 text-yellow-500" fill="currentColor" viewBox="0 0 20 20">
                <path
                  d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.286 3.967a1 1 0 00.95.69h4.173c.969 0 1.371 1.24.588 1.81l-3.374 2.455a1 1 0 00-.364 1.118l1.287 3.967c.3.921-.755 1.688-1.538 1.118L10 13.347l-3.374 2.455c-.783.57-1.838-.197-1.538-1.118l1.287-3.967a1 1 0 00-.364-1.118L2.638 9.394c-.783-.57-.38-1.81.588-1.81h4.173a1 1 0 00.95-.69L9.05 2.927z"
                />
              </svg>
              <div class="text-center">
                <p class="text-base md:text-lg font-bold text-gray-900">{{ reviewsCount }}</p>
                <p class="text-xs text-gray-500">Reseñas</p>
              </div>
            </div>
          </div>
          
          <div class="w-px bg-gray-200"></div>
          
          <div class="bg-white rounded-lg md:rounded-xl px-2 py-2 md:px-3 md:py-2 shadow-sm md:shadow-md border border-indigo-100 hover:shadow-lg transition-shadow flex-1">
            <div class="flex flex-col items-center space-y-1">
              <svg class="w-3 h-3 md:w-4 md:h-4 text-red-500" fill="currentColor" viewBox="0 0 20 20">
                <path
                  fill-rule="evenodd"
                  d="M3.172 5.172a4 4 0 015.656 0L10 6.343l1.172-1.171a4 4 0 115.656 5.656L10 17.657l-6.828-6.829a4 4 0 010-5.656z"
                  clip-rule="evenodd"
                />
              </svg>
              <div class="text-center">
                <p class="text-base md:text-lg font-bold text-gray-900">{{ favoritesCount }}</p>
                <p class="text-xs text-gray-500">Favoritos</p>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      <!-- Botón Editar Perfil -->
      <button
        class="mt-4 md:mt-6 inline-flex px-4 py-2.5 md:px-6 md:py-3 pt-3 rounded-full bg-(--color-nav-accent) hover:bg-(--color-nav-accent-dark) text-white text-sm md:text-base font-semibold shadow-md md:shadow-lg hover:shadow-xl transition-all transform hover:scale-105 items-center justify-center gap-2 cursor-pointer"
        @click="emit('edit-profile')"
      >
        <svg class="w-4 h-4 md:w-5 md:h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
        </svg>
        Editar perfil
      </button>
    </div>
  </div>
</template>
