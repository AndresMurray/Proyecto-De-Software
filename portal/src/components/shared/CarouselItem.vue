<template>
  <!-- CarouselSites.vue -->
  <div class="relative w-full overflow-hidden flex items-center pt-5">
    <button
      v-if="showNav && canPrev"
      class="bg-violet-900 text-white border-none rounded-full w-10 h-10 text-2xl cursor-pointer shadow left-0 absolute z-10 flex items-center justify-center"
      @click="prev"
      aria-label="Anterior"
    >
      ‹
    </button>
      <div
        class="flex w-full"
        :style="trackStyle"
      >
      <div
        v-for="(item, idx) in items"
        :key="item.id || idx"
        class="flex-1 min-w-0 px-2"
        :style="slideStyle"
      >
        <slot :item="item" />
      </div>
    </div>
    <button
      v-if="showNav && canNext"
      class="bg-violet-900 text-white border-none rounded-full w-10 h-10 text-2xl cursor-pointer shadow right-0 absolute z-10 flex items-center justify-center"
      @click="next"
      aria-label="Siguiente"
    >
      ›
    </button>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
const props = defineProps({
  items: { type: Array, required: true },
  slidesToShow: { type: Number, default: 1 },
  showNav: { type: Boolean, default: true },
})
const current = ref(0)
const slides = ref(props.slidesToShow)

function updateSlides() {
  let target
  if (window.innerWidth >= 1024) target = 4
  else if (window.innerWidth >= 768) target = 3
  else if (window.innerWidth >= 640) target = 2
  else target = 1
  // Do not show more slides than items available
  slides.value = Math.min(target, Math.max(props.items.length, 1))
}
onMounted(() => {
  updateSlides()
  window.addEventListener('resize', updateSlides)
})
import { onUnmounted } from 'vue'
onUnmounted(() => {
  window.removeEventListener('resize', updateSlides)
})
watch(
  () => props.items,
  () => {
  // Reset position and re-evaluate slides when items change
  current.value = 0
  updateSlides()
  },
)

watch(slides, () => {
  // Clamp current index if slides per view changed
  if (current.value > maxIndex.value) current.value = maxIndex.value
})

const canPrev = computed(() => current.value > 0)
const maxIndex = computed(() => Math.max(props.items.length - slides.value, 0))
const canNext = computed(() => current.value < maxIndex.value)

function prev() {
  current.value = Math.max(current.value - 1, 0)
}
function next() {
  current.value = Math.min(current.value + 1, maxIndex.value)
}

const trackStyle = computed(() => {
  return {
    transform: `translate3d(-${(100 / slides.value) * current.value}%, 0, 0)`,
    width: `${(props.items.length * 100) / slides.value}%`,
    display: 'flex',
    transition: 'transform 300ms cubic-bezier(.4,0,.2,1)',
    WebkitTransition: 'transform 300ms cubic-bezier(.4,0,.2,1)',
    willChange: 'transform',
    WebkitTransform: `translate3d(-${(100 / slides.value) * current.value}%, 0, 0)`,
    backfaceVisibility: 'hidden',
  }
})
const slideStyle = computed(() => {
  return {
    width: `${100 / slides.value}%`,
    flex: `0 0 ${100 / slides.value}%`,
    boxSizing: 'border-box',
  }
})
</script>
