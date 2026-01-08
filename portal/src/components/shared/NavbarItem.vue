<template>
  <header class="relative bg-(--color-nav-bg) border-b border-(--color-nav-border) text-(--color-nav-text)">
    <nav class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
      <div class="flex items-center h-16">
        <!-- Brand -->
        <div class="flex items-center space-x-3">
          <a class="text-2xl font-bold text-(--color-nav-title)" href="/"
            >Proyecto Portal público - Grupo 12</a
          >
        </div>
        
        <button
          class="sm:hidden ml-auto p-2 rounded-md text-(--color-nav-link) hover:bg-(--color-nav-hover)"
          type="button"
          aria-label="Toggle menu"
          @click="showMenu = !showMenu"
        >
          <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16M4 18h16"></path>
          </svg>
        </button>
        <!-- Actions -->
        <ul class="hidden sm:flex items-center gap-6 list-none m-0 p-0 shrink-0 px-2 ml-8">
          <li v-if="!isAuthenticated">
            <a
              class="text-sm text-(--color-nav-link) hover:text-(--color-nav-accent) px-3 py-2 rounded transition"
              :href="`${baseUrl}/auth/login`"
              >Iniciar sesión con Google</a
            >
          </li>
          <li v-else>
            <span class="flex items-center gap-3">
              <img :src="user.foto" alt="avatar" class="w-9 h-9 rounded-full shadow border-2 border-(--color-nav-accent)" />
              <span class="text-base font-semibold text-(--color-nav-title) max-w-[140px] truncate sm:inline hidden">{{ user?.email }}</span>
              <button class="px-3 py-1 rounded-full bg-red-100 hover:bg-red-200 cursor-pointer text-red-600 text-xs font-semibold shadow transition" @click="handleLogout">
                Cerrar sesión
              </button>
              <button v-if="!isProfilePage" class="px-3 py-1 rounded-full cursor-pointer bg-(--color-nav-accent) hover:bg-(--color-nav-accent-dark) text-white text-xs font-semibold shadow transition" @click="goToProfile">
                Ver perfil
              </button>
            </span>
          </li>
        </ul>
      </div>
    </nav>

  <!-- Mobile menu -->
   <nav
    id="mobile-menu"
    v-show="showMenu"
    class="sm:hidden absolute left-0 right-0 top-full w-full z-60 border-t border-(--color-nav-border) bg-white shadow-xl ring-1 ring-black/5 backdrop-blur-sm rounded-b-md cursor-pointer"
  >
    <ul class="flex flex-col gap-3 px-4 py-4 pb-3 list-none m-0">
        <li v-if="!isAuthenticated">
          <a
            class="block w-full py-3 px-4 rounded-lg shadow hover:shadow-lg hover:bg-(--color-nav-hover) text-(--color-nav-link) text-base font-medium transition focus:outline-none focus:ring-2 focus:ring-(--color-nav-accent) cursor-pointer"
            :href="`${baseUrl}/auth/login`"
            >Iniciar sesión con Google</a
          >
        </li>
        <li v-else>
          <span class="flex items-center gap-3 cursor-pointer">
            <img :src="user.foto" alt="avatar" class="w-9 h-9 rounded-full shadow border-2 border-(--color-nav-accent)" />
            <span class="text-base font-semibold text-(--color-nav-title) max-w-[140px] truncate sm:inline hidden">{{ user?.email }}</span>
            <button class="px-3 py-1 rounded-full bg-red-100 hover:bg-red-200 cursor-pointer text-red-600 text-xs font-semibold shadow transition" @click="handleLogout">
              Cerrar sesión
            </button>
            <button v-if="!isProfilePage" class="px-3 py-1 rounded-full bg-(--color-nav-accent) hover:bg-(--color-nav-accent-dark) text-white text-xs font-semibold shadow transition" @click="goToProfile">
              Ver perfil
            </button>
          </span>
        </li>
      </ul>
    </nav>
  </header>
</template>

<script setup>
import { ref , computed} from 'vue'
import { useRouter , useRoute} from 'vue-router'
import SearchBar from './SearchBar.vue'
import { useAuthStore } from '../../stores/auth.js'
import { storeToRefs } from 'pinia'
import { baseUrl } from '../../helpers/routes.js'
import { checkForExpiredToken } from '../../helpers/helperToken.js'
import {onMounted } from 'vue'

onMounted(() => {
  checkForExpiredToken()
})
const showMenu = ref(false)
const searchValue = ref('')
const auth = useAuthStore()
const router = useRouter()
const route = useRoute()
const { isAuthenticated, user } = storeToRefs(auth)

const isProfilePage = computed(() => route.name === 'Profile')
const goToProfile = () => {
  console.log('🟢 BOTÓN VER PERFIL CLICKEADO')
  console.log('Route name actual:', route.name)
  console.log('Intentando navegar a Profile...')
  router.push({ name: 'Profile' })
  console.log('Comando router.push ejecutado')
}



const handleLogout = async () => {
  console.log('🔴 BOTÓN LOGOUT CLICKEADO')
  console.log('🔥 LOGOUT INICIADO')
  
  try {
    const logoutUrl = `${baseUrl}/api/logout`
    console.log('Haciendo logout a:', logoutUrl)
    
    const response = await fetch(logoutUrl, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      credentials: 'include', // Para enviar las cookies
    })
    if (response.ok) {
      const data = await response.json()
      console.log('Logout exitoso:', data.message)
      // Solo limpiar en caso de éxito
      console.log('Limpiando estado local...')
      auth.clearAuth()
      // Redirigir al home si estamos en la página de perfil
      if (route.name === 'Profile') {
        console.log('Redirigiendo al Home...')  
        router.push({ name: 'home' })
      }
    } else {
      console.error('Error en logout:', response.status, response.statusText)
    }
  } catch (error) {
    console.error('Error en logout:', error)
  }
}
</script>

<style scoped>
/* Only keep minimal custom styles if needed */
</style>
