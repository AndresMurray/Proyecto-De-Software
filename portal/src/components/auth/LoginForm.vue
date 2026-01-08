<template>
  <div v-if="!userStore.isAuthenticated">
    <form class="pt-10 bg-violet-100 rounded-2xl shadow-2xl max-w-xl mx-auto p-12 flex flex-col gap-10 border border-(--color-nav-border)" @submit.prevent="handleSubmit">
      <fieldset class="flex flex-col gap-8">
        <legend class="text-3xl font-bold text-center text-(--color-nav-title) mb-6">Iniciar sesión</legend>
        <section>
          <label for="email" class="block text-base text-(--color-nav-link) mb-2">Correo electrónico</label>
          <input id="email" type="email" required autocomplete="email"
            v-model="email"
            class="border-2 border-(--color-nav-accent) rounded-full px-5 py-3 text-lg w-full focus:outline-none focus:ring-4 focus:ring-(--color-nav-accent) bg-white text-gray-900 placeholder-gray-400 transition" placeholder="ejemplo@email.com" />
        </section>
        <section>
          <label for="password" class="block text-base text-(--color-nav-link) mb-2">Contraseña</label>
          <div class="relative">
            <input :type="showPassword ? 'text' : 'password'" id="password" required autocomplete="current-password"
              v-model="password"
              class="border-2 border-(--color-nav-accent) rounded-full px-5 py-3 text-lg w-full focus:outline-none focus:ring-4 focus:ring-(--color-nav-accent) bg-white text-gray-900 placeholder-gray-400 transition" placeholder="••••••••" />
            <button type="button" @click="showPassword = !showPassword"
              class="absolute right-4 top-1/2 -translate-y-1/2 text-(--color-nav-link) hover:text-(--color-nav-accent) text-2xl focus:outline-none">
              <svg v-if="!showPassword" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor" class="w-7 h-7">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.477 0 8.268 2.943 9.542 7-1.274 4.057-5.065 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
              </svg>
              <svg v-else xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor" class="w-7 h-7">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13.875 18.825A10.05 10.05 0 0112 19c-4.477 0-8.268-2.943-9.542-7a9.956 9.956 0 012.442-4.362M6.634 6.634A9.953 9.953 0 0112 5c4.477 0 8.268 2.943 9.542 7a9.96 9.96 0 01-4.21 5.442M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 3l18 18" />
              </svg>
            </button>
          </div>
        </section>
        <button type="submit"
          class="w-full py-4 rounded-full bg-(--color-nav-accent) hover:bg-(--color-nav-accent-dark) text-white text-xl font-bold shadow-lg cursor-pointer transition">Acceder</button>
      </fieldset>
    </form>

    <div class="max-w-xl mx-auto mt-6 flex flex-col items-center">
      <div class="flex items-center w-full my-4">
        <div class="flex-1 border-t border-(--color-nav-border)"></div>
        <span class="px-3 text-(--color-nav-link) text-sm">o</span>
        <div class="flex-1 border-t border-(--color-nav-border)"></div>
      </div>
      <button type="button" @click="continueWithGoogle"
        class="w-full py-4 rounded-full bg-white border-2 border-(--color-nav-accent) text-(--color-nav-accent) hover:bg-(--color-nav-accent) hover:text-white text-xl font-bold shadow-lg transition">
        Continuar con Google
      </button>
    </div>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { baseUrl } from '../../helpers/routes.js'
import { useAuthStore } from '../../stores/auth.js'
import { useRouter } from 'vue-router'
const showPassword = ref(false)
const email = ref("")
const password = ref("")
const userStore = useAuthStore()
const router = useRouter()

onMounted(() => {
  if (userStore.isAuthenticated) {
    router.replace({ name: 'home' })
  }
})
async function handleSubmit() {
  try {
    const res = await fetch(baseUrl + '/api/auth', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      credentials: 'include',
      body: JSON.stringify({ user: email.value, password: password.value })
    })
    const data = await res.json()
    if (res.ok && data.email) {
      userStore.setAuth({ 
        email: data.email, 
        id: data.id,
        nombre: data.nombre,
        apellido: data.apellido,
        foto: data.foto
      })
      router.push({ name: 'Home' })
    } else {
      alert(data.error || 'Error de autenticación')
    }
  } catch (error) {
      console.log(error)
  }
}

function continueWithGoogle() {
  window.location.href = `${baseUrl}/auth/login?next=/`
}
</script>


