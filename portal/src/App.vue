<script setup>
import { RouterView } from 'vue-router'
import Navbar from './components/shared/NavbarItem.vue'
import Footer from './components/shared/FooterItem.vue'
import { onMounted } from 'vue'
import { useAuthStore } from './stores/auth.js'

onMounted(() => {
  useAuthStore().initAuth()
})
</script>

<template>
  <div id="app" class="min-h-screen flex flex-col bg-gray-50">
    <Navbar />

    <main class="flex-1">
      <RouterView />
    </main>

    <Footer />
  </div>
</template>

<style>
html,
body,
#app {
  height: 100%;
  margin: 0;
  padding: 0;
}
</style>
