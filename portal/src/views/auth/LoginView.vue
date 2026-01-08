<template>
  <section class="min-h-screen flex flex-col items-center justify-center bg-white-5 py-12">
    <div class="mb-12 text-center pb-10">
      <h1 class="text-4xl font-bold text-(--color-nav-title)">Bienvenido al Portal Histórico</h1>
      <p class="text-xl text-(--color-nav-link) mt-4">
        Accede para descubrir y reseñar sitios históricos.
      </p>
    </div>
    <div class="w-full max-w-lg">
      <LoginForm />
    </div>
  </section>
</template>

<script setup>
import LoginForm from '@/components/auth/LoginForm.vue'
</script>
