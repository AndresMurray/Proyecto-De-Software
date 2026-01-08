import { defineStore } from 'pinia'
import { baseUrl } from '../helpers/routes'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    isAuthenticated: false,
    user: null,
    loading: true,
    // flag to ensure we verify token exactly once on app startup
    isInitialized: false,
  }),
  actions: {
    setAuth({user}) {
      console.log (user)
      this.isAuthenticated = true
      this.user = user
      localStorage.setItem('isAuthenticated', 'true')
      localStorage.setItem('user', JSON.stringify(user))
      console.log(`Usuario autenticado: ${user.email}, Nombre: ${user.nombre}, Apellido: ${user.apellido}, foto: ${user.foto}` )
    },
    clearAuth() {
      this.isAuthenticated = false
      this.user = null
      localStorage.removeItem('isAuthenticated')
      localStorage.removeItem('user')
    },

    initAuth() {
      const storedAuth = localStorage.getItem('isAuthenticated')
      const storedUser = localStorage.getItem('user')
      if (storedAuth === 'true' && storedUser) {
        this.isAuthenticated = true
        this.user = JSON.parse(storedUser)
      }
      this.loading = false
    },

    async fetchCurrentUser() {
      this.loading = true
      try {
        const res = await fetch(`${baseUrl}/api/profile/me`, {
          credentials: 'include',
        })
        if (!res.ok) {
          this.clearAuth()
          throw new Error('Unauthenticated')
        }
        const userData = await res.json()
        this.setAuth({ 
        user: {  
            email: userData.email, 
            id: userData.user_id,
            nombre: userData.nombre,
            apellido: userData.apellido,
            foto: userData.foto,
            activo: userData.activo
          }
      })
        return userData
      } finally {
        this.loading = false
      }
    },
  },
})