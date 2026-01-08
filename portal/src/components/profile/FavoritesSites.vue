<script setup>
import { computed } from 'vue'
import SiteCard from '../SiteCard.vue'
import PaginationNav from '../PaginationNav.vue'

const props = defineProps({
  sites: {
    type: Array,
    required: true
  },
  currentPage: {
    type: Number,
    default: 1
  },
  sitesPerPage: {
    type: Number,
    default: 8
  }
})

const emit = defineEmits(['remove-favorite', 'update:currentPage'])

// Paginación
const totalPages = computed(() => Math.ceil(props.sites.length / props.sitesPerPage))

const paginatedSites = computed(() => {
  const start = (props.currentPage - 1) * props.sitesPerPage
  return props.sites.slice(start, start + props.sitesPerPage)
})
</script>

<template>
  <div class="bg-white rounded-lg shadow-sm md:shadow-md p-4 md:p-6">
    <h2 class="text-xl md:text-2xl font-bold mb-4 md:mb-6 pb-5 flex items-center justify-center" style="color: #f87171;">
      <svg
        class="w-5 h-5 md:w-6 md:h-6 mr-2 text-red-500"
        fill="currentColor"
        viewBox="0 0 20 20"
      >
        <path
          fill-rule="evenodd"
          d="M3.172 5.172a4 4 0 015.656 0L10 6.343l1.172-1.171a4 4 0 115.656 5.656L10 17.657l-6.828-6.829a4 4 0 010-5.656z"
          clip-rule="evenodd"
        />
      </svg>
      Mis Sitios Favoritos
    </h2>

    <!-- Lista de Favoritos -->
    <ul
      v-if="sites.length > 0"
      class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-3 md:gap-4 list-none p-0 m-0"
    >
      <li
        v-for="site in paginatedSites"
        :key="site.id"
        class="relative group"
      >
        <router-link
          :to="{ name: 'SiteDetail', params: { id: site.id }, state: { site: site } }"
          class="block focus:outline-none focus:ring-2 focus:ring-violet-300 rounded-lg"
        >
          <SiteCard :site="site" :hide-city="true" />
        </router-link>
        <!-- Botón para remover de favoritos -->
        <button
          @click.stop.prevent="emit('remove-favorite', site.id)"
          class="absolute top-2 right-2 bg-white rounded-full p-1.5 md:p-2 shadow-md md:shadow-lg md:opacity-0 md:group-hover:opacity-100 transition-opacity hover:bg-red-50 z-10 cursor-pointer"
          title="Remover de favoritos"
        >
          <svg class="w-4 h-4 md:w-5 md:h-5 text-red-500" fill="currentColor" viewBox="0 0 20 20">
            <path
              fill-rule="evenodd"
              d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z"
              clip-rule="evenodd"
            />
          </svg>
        </button>
      </li>
    </ul>

    <!-- Paginación -->
    <div v-if="totalPages > 1" class="mt-6">
      <PaginationNav
        :current-page="currentPage"
        :total-pages="totalPages"
        @update:page="$emit('update:currentPage', $event)"
      />
    </div>

    <!-- Mensaje Vacío -->
    <div v-else-if="sites.length === 0" class="text-center py-12">
      <svg
        class="w-16 h-16 mx-auto text-gray-300 mb-4"
        fill="none"
        stroke="currentColor"
        viewBox="0 0 24 24"
      >
        <path
          stroke-linecap="round"
          stroke-linejoin="round"
          stroke-width="2"
          d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z"
        />
      </svg>
      <p class="text-gray-500 text-lg">Aún no marcaste ningún sitio como favorito.</p>
    </div>
  </div>
</template>
