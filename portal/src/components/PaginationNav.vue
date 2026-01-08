<template>
  <nav class="flex pt-5 justify-center items-center gap-2 mt-6" aria-label="Paginación">
    <button
      :disabled="currentPage === 1"
      @click="$emit('update:page', currentPage - 1)"
      class="px-3 py-1 rounded bg-(--color-nav-accent) cursor-pointer text-white disabled:opacity-50"
    >
      Anterior
    </button>
    <span v-for="page in totalPages" :key="page">
      <button
        @click="$emit('update:page', page)"
        :class="[
          'px-3 py-1 rounded cursor-pointer',
          page === currentPage
            ? 'bg-(--color-nav-accent-dark) text-white'
            : 'bg-white text-(--color-nav-accent)',
        ]"
      >
        {{ page }}
      </button>
    </span>
    <button
      :disabled="currentPage === totalPages"
      @click="$emit('update:page', currentPage + 1)"
      class="px-3 py-1 rounded cursor-pointer bg-(--color-nav-accent) text-white disabled:opacity-50"
    >
      Siguiente
    </button>
  </nav>
</template>

<script setup>
import { defineProps } from 'vue'

defineProps({
  currentPage: { type: Number, required: true },
  totalPages: { type: Number, required: true },
})
</script>
