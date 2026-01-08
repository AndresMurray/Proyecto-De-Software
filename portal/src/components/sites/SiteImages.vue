<template>
    <article class="bg-white rounded-xl shadow-lg p-6 sm:p-8">
    <header class="mb-6">
      <h2 class="text-xl sm:text-2xl font-semibold text-gray-900 flex items-center">
        <svg class="w-6 h-6 mr-3 text-violet-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 7h18M3 12h18M3 17h18" />
        </svg>
        Imágenes del Sitio
      </h2>
      <p class="mt-1 text-sm text-gray-500">Galería de imágenes. Usa las flechas o las miniaturas para navegar.</p>
    </header>
  <div class="site-images">
    <div v-if="loading" class="py-6 text-center text-gray-500">Cargando imágenes…</div>
    <div v-else-if="error" class="py-6 text-center text-red-600">{{ error }}</div>

    <div v-else>
      <div v-if="currentImage" class="relative">
        <div class="w-full bg-slate-50 rounded-md overflow-hidden flex items-center justify-center" style="min-height: 300px">
          <img
            :src="currentImage.url"
            :alt="currentImage.descripcion ?? currentImage.titulo ?? 'Imagen del sitio'"
            class="w-full h-full max-h-[70vh] object-contain bg-white"
          />
        </div>

        <button
          v-if="orderedImages.length > 1"
          type="button"
          @click="prev"
          class="absolute left-3 top-1/2 -translate-y-1/2 bg-white text-slate-700 rounded-full p-2 shadow-md border hover:scale-105 transition"
          aria-label="Anterior"
        >
          <span class="text-2xl">‹</span>
        </button>
        <button
          v-if="orderedImages.length > 1"
          type="button"
          @click="next"
          class="absolute right-3 top-1/2 -translate-y-1/2 bg-white text-slate-700 rounded-full p-2 shadow-md border hover:scale-105 transition"
          aria-label="Siguiente"
        >
          <span class="text-2xl">›</span>
        </button>

        <div class="mt-3 flex items-center justify-between">
          <div class="text-sm text-slate-600">{{ currentImage.title ?? currentImage.alt ?? '' }}</div>
          <div class="text-sm text-slate-600">{{ currentIndex + 1 }} / {{ orderedImages.length }}</div>
        </div>

        <!-- Thumbnails -->
        <div v-if="orderedImages.length > 1" class="mt-4 overflow-x-auto">
          <div class="flex gap-3 items-center">
            <button
              v-for="(img, idx) in orderedImages"
              :key="img.id ?? img.url ?? idx"
              @click="currentIndex = idx"
              :class="['rounded-md overflow-hidden border', currentIndex === idx ? 'ring-2 ring-violet-500 border-transparent' : 'border-gray-100']"
            >
              <img :src="img.url" class="w-24 h-16 object-cover" />
            </button>
          </div>
        </div>
      </div>

      <div v-if="!currentImage" class="py-6 text-center text-gray-400">No hay imágenes para este sitio.</div>
    </div>
  </div>
</article>
</template>

<script setup>
import { ref, onMounted, watch, computed } from 'vue'
import { baseUrl } from '../../helpers/routes.js'

const props = defineProps({
  siteId: { type: [String, Number], default: 1 }
})

const images = ref([])
const loading = ref(false)
const error = ref('')

const orderedImages = computed(() => {
  const list = images.value
  if (list.length <= 1) return list

  const isCover = (it) => {
    const v = it?.es_portada
    return Boolean(v)
  }

  const idx = list.findIndex(isCover)
  if (idx > 0) {
    const cover = list[idx]
    const rest = list.filter((_, i) => i !== idx)
    return [cover, ...rest]
  }
  return list
})

const currentIndex = ref(0)
const currentImage = computed(() => orderedImages.value[currentIndex.value])

async function fetchImages() {
  loading.value = true
  error.value = ''
  try {
    const response = await fetch(`${baseUrl}/api/images/${props.siteId}`)
    const payload = await response.json()
    images.value = payload.data
    currentIndex.value = 0
  } catch (e) {
    console.error(e)
    error.value = 'No se pudieron cargar las imágenes.'
    images.value = []
  } finally {
    loading.value = false
  }
}

onMounted(fetchImages)
watch(
  () => props.siteId,
  () => {
    currentIndex.value = 0
    fetchImages()
  }
)

function next() {
  const total = orderedImages.value.length
  if (total <= 1) return
  currentIndex.value = (currentIndex.value + 1) % total
}

function prev() {
  const total = orderedImages.value.length
  if (total <= 1) return
  currentIndex.value = (currentIndex.value - 1 + total) % total
}
</script>
