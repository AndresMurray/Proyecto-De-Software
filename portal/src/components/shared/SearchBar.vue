<template>
  <form :class="formClass" role="search" @submit.prevent="onSubmit">
    <div class="relative w-full">
      <label :for="id" class="sr-only">Buscar</label>
      <input
        :id="id"
        type="search"
        :placeholder="placeholder"
        class="w-full border border-violet-200 rounded-full py-3 px-4 pr-14 placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-violet-200 bg-white text-gray-900"
        v-model="modelValue"
        @input="onInput"
        @keyup.enter="onSubmit"
        aria-label="Buscar sitios"
      />
      <button type="submit" class="absolute right-2 top-1/2 -translate-y-1/2 bg-violet-600 hover:bg-violet-700 text-white cursor-pointer rounded-full p-3 shadow">
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-4.35-4.35M11 19a8 8 0 100-16 8 8 0 000 16z" />
        </svg>
      </button>
    </div>
  </form>
</template>



<script setup>
import { ref, watch, onBeforeUnmount } from 'vue'
const props = defineProps({
  modelValue: String,
  placeholder: {
    type: String,
    default: 'Buscar sitio, ciudad o etiqueta'
  },
  id: {
    type: String,
    default: 'search-bar'
  },
  formClass: {
    type: String,
    default: ''
  }
})
const emit = defineEmits(['update:modelValue', 'search-debounced', 'search-submit'])

const modelValue = ref(props.modelValue)

// Sync when parent changes
watch(() => props.modelValue, (v) => (modelValue.value = v))

let debounceTimer = null
const DEBOUNCE_MS = 3000 // Debounce: esperar ~3 segundos después de que el usuario deje de escribir

function scheduleDebounce() {
  if (debounceTimer) clearTimeout(debounceTimer)
  debounceTimer = setTimeout(() => {
    emit('search-debounced', modelValue.value || '')
    debounceTimer = null
  }, DEBOUNCE_MS)
}

function onInput() {
  emit('update:modelValue', modelValue.value)
  scheduleDebounce()
}

function onSubmit() {
  if (debounceTimer) {
    clearTimeout(debounceTimer)
    debounceTimer = null
  }
  emit('update:modelValue', modelValue.value)
  emit('search-debounced', modelValue.value || '')
  emit('search-submit', modelValue.value || '')
}

onBeforeUnmount(() => {
  if (debounceTimer) clearTimeout(debounceTimer)
})
</script>
