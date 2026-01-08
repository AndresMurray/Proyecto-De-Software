<script setup>
import { onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const auth = useAuthStore()
const route = useRoute()

onMounted(async () => {
  try {
    // Hidratar sesión desde backend (usa cookie HttpOnly)
    await auth.fetchCurrentUser()

    let rawNext = route.query.next
    if (Array.isArray(rawNext)) rawNext = rawNext[0]
    let nextPath = '/'
    if (rawNext) {
      try {
        nextPath = decodeURIComponent(String(rawNext))
      } catch {
        nextPath = String(rawNext)
      }
    }

    router.replace(nextPath)
  } catch {
    // Si falla la hidratación, mandar al login/landing
    console.log('Error during auth callback, redirecting to login')
    router.replace({ name: 'login' })
  }
})
</script>

<template>
  <section class="section">
    <div class="container">
      <p>Completando autenticación...</p>
    </div>
  </section>
  
</template>
