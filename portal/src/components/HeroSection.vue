<template>
  <section class="mb-8">
    <article class="rounded-lg p-8 shadow-xl border border-violet-100 bg-white">
      <div class="flex flex-col lg:flex-row lg:items-center lg:justify-between">
        <div>
          <h1 class="text-2xl sm:text-3xl lg:text-4xl font-bold text-hero-title">
            Grupo 12 - Portal público
          </h1>
          <p class="text-hero-sub mt-2">Descubre sitios históricos, reseñas y fotos.</p>
        </div>
        <SearchBar
          v-model="searchValue"
          id="home-search"
          formClass="mt-4 sm:mt-0 sm:w-1/2"
          @search-debounced="onSearchDebounced"
          @search-submit="onSearchSubmit"
        />
      </div>
    </article>
  </section>
</template>

<script setup>
import SearchBar from './shared/SearchBar.vue'
import { ref, watch } from 'vue'
import { useRouter } from 'vue-router'
const props = defineProps({
  modelValue: String,
})
const emit = defineEmits(['update:modelValue'])
const searchValue = ref(props.modelValue || '')
const router = useRouter()

watch(searchValue, (val) => emit('update:modelValue', val))

function onSearchDebounced(value) {
  const q = (value || '').trim()
  if (!q) return
  router.push({ name: 'Sites', query: { q, from: 'search' } })
}

function onSearchSubmit(value) {
  const q = (value || '').trim()
  if (!q) return
  router.push({ name: 'Sites', query: { q, from: 'search' } })
}
</script>

<style scoped>
.text-hero-title {
  color: var(--color-nav-title, #2c3e50);
}
.text-hero-sub {
  color: var(--color-nav-sub, #666);
}
/* Reduce hero typography and spacing on small screens */
@media (max-width: 640px) {
  .text-hero-title {
    font-size: 1.25rem; /* approx text-xl */
  }
  .text-hero-sub {
    font-size: 0.9rem;
  }
  section.mb-8 > article {
    padding: 1rem; /* reduce padding on small screens */
  }
}
</style>
