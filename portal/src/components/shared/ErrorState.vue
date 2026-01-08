<script setup>
defineProps({
  message: {
    type: String,
    default: 'Ha ocurrido un error.'
  }
})

const emit = defineEmits(['retry'])
</script>

<template>
  <div class="max-w-2xl mx-auto">
    <div class="bg-red-50 border border-red-200 rounded-lg p-6 text-center">
      <svg class="w-12 h-12 text-red-500 mx-auto mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
      </svg>
      <p class="text-red-800 text-lg mb-4">{{ message }}</p>
      <button @click="emit('retry')" class="px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 transition">
        Intentar nuevamente
      </button>
    </div>
  </div>
</template>
