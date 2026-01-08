<script setup>
import SiteCard from '../SiteCard.vue'
import Carousel from './CarouselItem.vue'

defineProps({
  title: {
    type: String,
    required: true,
  },
  items: {
    type: Array,
    default: () => [],
  },
  loading: {
    type: Boolean,
    default: false,
  },
  useCarousel: {
    type: Boolean,
    default: false,
  },
  showLink: {
    type: Boolean,
    default: false,
  },
  linkText: {
    type: String,
    default: 'Ver todos ›',
  },
  sectionClass: {
    type: String,
    default: 'mb-8',
  },
})

const emit = defineEmits(['linkClick'])

function handleLinkClick() {
  emit('linkClick')
}
</script>

<style scoped>
.text-page-heading {
  color: #a78bfa;
}
.text-page-link {
  color: #7c6ca6;
}
.bg-page-btn {
  background: var(--color-background-mute, #ede9fe);
}
.text-page-btn-text {
  color: #7c6ca6;
}
</style>

<template>
  <section :class="sectionClass">
    <header class="flex items-center justify-between mb-4 pt-5">
      <h2 class="text-2xl font-semibold text-page-heading">{{ title }}</h2>
      <a
        v-if="showLink"
        class="text-sm text-page-link hover:underline cursor-pointer"
        @click="handleLinkClick"
      >
        {{ linkText }}
      </a>
    </header>

    <!-- Carousel layout -->
    <!-- If loading, show placeholders; if not loading and no items, show "No hay contenido" fallback; otherwise render carousel -->
    <Carousel
      v-if="useCarousel && loading"
      :items="Array(6).fill({})"
    >
      <template #default>
        <div class="animate-pulse bg-gray-200 rounded-lg h-40 w-full flex items-center justify-center">
          <div class="w-24 h-6 bg-gray-300 rounded mb-2"></div>
        </div>
      </template>
    </Carousel>

    <template v-else-if="useCarousel && !loading && items.length === 0">
      <ul class="list-none p-0 m-0">
        <li class="col-span-full flex justify-center pt-5">
          <button class="px-6 py-2 border rounded-full bg-page-btn text-page-btn-text">
            No hay contenido
          </button>
        </li>
      </ul>
    </template>

    <Carousel v-else-if="useCarousel && !loading" :items="items">
      <template #default="{ item }">
        <router-link
          :to="{ name: 'SiteDetail', params: { id: item.id }, state: { site: item } }"
          class="block focus:outline-none focus:ring-2 focus:ring-violet-300 rounded-lg"
          :aria-label="`Ver sitio ${item.nombre}`"
        >
          <SiteCard :site="item" />
        </router-link>
      </template>
    </Carousel>

    <!-- Grid layout -->
    <ul
      v-else
      class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4 max-w-4xl mx-auto list-none p-0 m-0"
      :class="sectionClass === 'flex-1' ? '' : 'mb-8'"
    >
      <template v-if="items.length === 0">
        <li class="col-span-full flex justify-center pt-5">
          <button class="px-6 py-2 border rounded-full bg-page-btn text-page-btn-text">
            No hay contenido
          </button>
        </li>
      </template>
      <li v-else v-for="item in items" :key="item.id">
        <router-link
          :to="{ name: 'SiteDetail', params: { id: item.id }, state: { site: item } }"
          class="block focus:outline-none focus:ring-2 focus:ring-violet-300 rounded-lg"
          :aria-label="`Ver sitio ${item.nombre}`"
        >
          <SiteCard :site="item" />
        </router-link>
      </li>
    </ul>
  </section>
</template>
