<template>
  <article class="bg-white rounded-lg shadow-xl border overflow-hidden">
    <div class="h-40 bg-gray-200 flex items-center justify-center overflow-hidden">
      <img
        v-if="coverUrl"
        :src="coverUrl"
        alt="Portada del sitio"
        class="object-cover w-full h-full"
      />
        <span v-else class="flex flex-col items-center justify-center text-gray-400">
          <svg xmlns="http://www.w3.org/2000/svg" class="w-12 h-12 mb-1" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 5a2 2 0 012-2h14a2 2 0 012 2v14a2 2 0 01-2 2H5a2 2 0 01-2-2V5zm16 10l-4-4a2 2 0 00-2.828 0l-4 4m0 0l-2-2m2 2l4-4a2 2 0 012.828 0l4 4" />
          </svg>
          <span class="text-xs">Sin imagen</span>
        </span>
    </div>
    <div class="p-3 md:p-4 flex flex-col h-full">
      <h3 class="text-base md:text-lg font-semibold text-gray-800 truncate leading-tight">{{ site.nombre }}</h3>
      <p class="text-xs md:text-sm text-gray-500 mt-1 line-clamp-2 leading-tight">{{ site.descripcion_breve }}</p>
      <div class="mt-2 md:mt-3 flex items-center justify-between text-xs md:text-sm text-gray-600">
        <div class="flex items-center space-x-1 md:space-x-2 truncate">
          <span v-if="!hideCity" class="inline-block bg-indigo-50 text-indigo-700 px-1.5 py-0.5 rounded text-xs truncate max-w-20">
            {{ site.ciudad.nombre }}
          </span>
          <span v-if="!hideCity" class="text-xs">·</span>
          <span class="text-xs truncate">{{ site.provincia }}</span>
        </div>
        <div class="flex items-center space-x-1 flex-shrink-0">
          <svg class="w-3 h-3 md:w-4 md:h-4 text-yellow-400" fill="currentColor" viewBox="0 0 20 20">
            <path
              d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.286 3.967a1 1 0 00.95.69h4.173c.969 0 1.371 1.24.588 1.81l-3.374 2.455a1 1 0 00-.364 1.118l1.287 3.967c.3.921-.755 1.688-1.538 1.118L10 13.347l-3.374 2.455c-.783.57-1.838-.197-1.538-1.118l1.287-3.967a1 1 0 00-.364-1.118L2.638 9.394c-.783-.57-.38-1.81.588-1.81h4.173a1 1 0 00.95-.69L9.05 2.927z"
            />
          </svg>
          <span class="text-xs md:text-sm">
            {{ site.rating_promedio ? site.rating_promedio.toFixed(1) : '—' }}
          </span>
        </div>
      </div>
      <!-- Estado de conservación -->
      <span
        v-if="site.estado_conservacion"
        class="inline-block mt-2 px-2 py-0.5 rounded text-xs font-medium w-fit"
        :class="{
          'bg-blue-100 text-blue-700': site.estado_conservacion === 'bueno',
          'bg-yellow-100 text-yellow-700': site.estado_conservacion === 'regular',
          'bg-orange-100 text-orange-700': site.estado_conservacion === 'malo'
        }"
      >
        {{ site.estado_conservacion }}
      </span>
      <!-- Tags -->
      <div class="mt-2 flex flex-wrap gap-1 min-h-[20px] max-h-[40px] overflow-hidden">
        <span
          v-for="tag in (site.tags || site.tags_names || site.sitio_compuesto_por_tag || []).slice(0, 3)"
          :key="tag.id || tag.name || tag"
          class="bg-violet-50 text-violet-600 px-1.5 py-0.5 rounded text-xs truncate max-w-16"
        >
          {{ typeof tag === 'string' ? tag : (tag.name || tag.nombre || '') }}
        </span>
      </div>
    </div>
  </article>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { baseUrl } from '../helpers/routes.js'

const props = defineProps({
  site: {
    type: Object,
    required: true,
  },
  hideCity: {
    type: Boolean,
    default: false,
  },
})

const coverUrl = ref(null)

onMounted(async () => {
  try {
    const response = await fetch(`${baseUrl}/api/image/${props.site.id}`)
    if (response.ok) {
      const data = await response.json()
      coverUrl.value = data.url
    } else {
      coverUrl.value = null
    }
  } catch {
    coverUrl.value = null
  }
})
</script>

<style scoped>
.line-clamp-2 {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
.max-w-20 {
  max-width: 5rem;
}
.max-w-16 {
  max-width: 4rem;
}
</style>
