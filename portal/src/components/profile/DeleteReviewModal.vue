<template>
  <div v-if="isOpen" class="fixed inset-0 z-50 flex items-center justify-center bg-black bg-opacity-30">
    <div class="bg-white rounded-xl shadow-lg p-6 max-w-sm w-full border border-red-200">
      <div class="flex items-center mb-4">
        <svg class="w-8 h-8 text-red-500 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
        </svg>
        <h3 class="text-lg font-semibold text-red-700">Confirmar eliminación</h3>
      </div>
      <p class="text-gray-700 mb-6">
        ¿Estás seguro de que deseas eliminar la reseña de 
        <span class="font-bold">{{ review?.sitio }}</span>? 
        Esta acción no se puede deshacer.
      </p>
      <div class="flex gap-3 justify-end">
        <button 
          @click="$emit('close')" 
          class="px-4 py-2 rounded-lg bg-gray-100 text-gray-700 hover:bg-gray-200"
        >
          Cancelar
        </button>
        <button 
          @click="$emit('confirm')" 
          class="px-4 py-2 rounded-lg bg-red-600 text-white hover:bg-red-700"
        >
          Eliminar
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
defineProps({
  isOpen: {
    type: Boolean,
    default: false
  },
  review: {
    type: Object,
    default: null
  }
})

defineEmits(['close', 'confirm'])
</script>
