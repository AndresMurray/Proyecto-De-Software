<template>
  <footer
    class="bg-(--color-footer-bg) border-t border-(--color-footer-border) text-(--color-footer-text)"
  >
    <nav class="max-w-7xl mx-auto px-4 py-8 text-sm">
      <div class="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div class="text-center md:text-left">
          © {{ year }} Portal Público de sitios — Todos los derechos reservados
        </div>
      </div>
    </nav>
  </footer>
</template>

<script setup>
const year = new Date().getFullYear()
</script>
