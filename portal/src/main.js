import './assets/main.css'

import { createApp } from 'vue'
import { createPinia } from 'pinia'

import App from './App.vue'
import router from './router'
import { useAuthStore } from './stores/auth.js'

const app = createApp(App)

app.use(router)

// Verificar token una sola vez en el arranque antes de montar la app
const pinia = createPinia()
app.use(pinia)
const auth = useAuthStore();

(async () => {
	// Inicializamos desde storage (sin bloquear, para tener estado inmediato)
	auth.initAuth()
	// Montamos la app inmediatamente para buena UX
	app.mount('#app')
})()
