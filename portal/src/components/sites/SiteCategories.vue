<script setup>
defineProps({
  site: {
    type: Object,
    required: true,
  },
})
</script>

<template>
  <article class="bg-white rounded-xl shadow-lg p-6">
    <header class="mb-6">
      <h2 class="text-lg sm:text-xl font-semibold text-gray-900 flex items-center">
        <div class="bg-violet-100 p-2 rounded-lg mr-3">
          <svg class="w-5 h-5 text-violet-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 7h.01M7 3h5c.512 0 1.024.195 1.414.586l7 7a2 2 0 010 2.828l-7 7a2 2 0 01-2.828 0l-7-7A1.994 1.994 0 013 12V7a4 4 0 014-4z" />
          </svg>
        </div>
        Categorías y Tags
      </h2>
    </header>

    <main class="space-y-6">
      <!-- Categories -->
      <section v-if="site.categorias && site.categorias.length > 0">
        <header class="mb-3">
          <h3 class="font-semibold text-gray-700 flex items-center">
            <svg class="w-4 h-4 mr-2 text-violet-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
            </svg>
            Categorías
          </h3>
        </header>
        <div class="flex flex-wrap gap-2">
          <span 
            v-for="categoria in site.categorias" 
            :key="categoria"
            class="inline-flex items-center px-4 py-2 rounded-full text-sm font-semibold bg-violet-100 text-violet-800 border-2 border-violet-200 shadow-sm hover:bg-violet-200 transition-colors"
          >
            <svg class="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
            </svg>
            {{ categoria }}
          </span>
        </div>
      </section>

      <!-- Tags -->
      <section v-if="site.tags && site.tags.length > 0">
        <header class="mb-3">
          <h3 class="font-semibold text-gray-700 flex items-center">
            <svg class="w-4 h-4 mr-2 text-blue-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 7h.01M7 3h5c.512 0 1.024.195 1.414.586l7 7a2 2 0 010 2.828l-7 7a2 2 0 01-2.828 0l-7-7A1.994 1.994 0 013 12V7a4 4 0 014-4z" />
            </svg>
            Tags
          </h3>
        </header>
        <div class="flex flex-wrap gap-2">
          <span 
            v-for="tag in site.tags" 
            :key="tag.id || tag"
            class="inline-flex items-center px-3 py-1 rounded-lg text-xs font-medium bg-gray-100 text-gray-700 border border-gray-200 hover:bg-gray-200 hover:border-gray-300 transition-all duration-150"
          >
            <svg class="w-3 h-3 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 7h.01M7 3h5c.512 0 1.024.195 1.414.586l7 7a2 2 0 010 2.828l-7 7a2 2 0 01-2.828 0l-7-7A1.994 1.994 0 013 12V7a4 4 0 014-4z" />
            </svg>
            {{ typeof tag === 'object' ? tag.nombre || tag.name : tag }}
          </span>
        </div>
      </section>

            <!-- No categories or tags -->
      <section v-if="(!site.categorias || site.categorias.length === 0) && (!site.tags || site.tags.length === 0)" class="text-center py-8">
        <div class="bg-gray-50 rounded-lg p-6">
          <svg class="w-16 h-16 mx-auto text-gray-300 mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1" d="M7 7h.01M7 3h5c.512 0 1.024.195 1.414.586l7 7a2 2 0 010 2.828l-7 7a2 2 0 01-2.828 0l-7-7A1.994 1.994 0 013 12V7a4 4 0 014-4z" />
          </svg>
          <p class="text-gray-500 text-sm font-medium">No hay categorías o tags asignados</p>
        </div>
      </section>

      <!-- Statistics -->
      <section v-if="(site.categorias && site.categorias.length > 0) || (site.tags && site.tags.length > 0)" class="bg-gray-50 rounded-lg p-4 border-t border-gray-200">
        <div class="grid grid-cols-2 gap-4">
          <div class="text-center">
            <data class="text-2xl sm:text-3xl font-bold text-violet-600" :value="site.categorias?.length || 0">{{ site.categorias?.length || 0 }}</data>
            <div class="text-gray-500 font-medium text-sm">Categorías</div>
          </div>
          <div class="text-center">
            <data class="text-2xl sm:text-3xl font-bold text-blue-600" :value="site.tags?.length || 0">{{ site.tags?.length || 0 }}</data>
            <div class="text-gray-500 font-medium text-sm">Tags</div>
          </div>
        </div>
      </section>

      <!-- Statistics -->
      <section v-if="(site.categorias && site.categorias.length > 0) || (site.tags && site.tags.length > 0)" class="bg-gray-50 rounded-lg p-4 border-t border-gray-200">
        <div class="grid grid-cols-2 gap-4">
          <div class="text-center">
            <div class="text-2xl sm:text-3xl font-bold text-violet-600">{{ site.categorias?.length || 0 }}</div>
            <div class="text-gray-500 font-medium text-sm">Categorías</div>
          </div>
          <div class="text-center">
            <div class="text-2xl sm:text-3xl font-bold text-blue-600">{{ site.tags?.length || 0 }}</div>
            <div class="text-gray-500 font-medium text-sm">Tags</div>
          </div>
        </div>
      </section>
    </main>
  </article>
</template>

<style scoped>
/* Estilos específicos del componente */
</style>