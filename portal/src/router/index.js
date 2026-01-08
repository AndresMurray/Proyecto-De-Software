import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'
import { checkMaintenanceMode } from '@/helpers/maintenanceCheck'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: HomeView,
    },
    {
      path: '/login',
      name: 'login',
      component: () => import('../views/auth/LoginView.vue'),
    },
    {
      path: '/auth/callback',
      name: 'auth-callback',
      component: () => import('../views/auth/CallbackView.vue'),
    },
    {
      path: '/sitios',
      name: 'Sites',
      component: () => import('../views/SitesView.vue'),
      props: route => ({ 
        sites: route.state?.sites || [],
        favorites: route.state?.favorites || []
      }),
    },
    {
      path: '/sitios/:id',
      name: 'SiteDetail',
      component: () => import('../views/SiteDetailView.vue'),
      props: route => ({ 
        siteFromState: route.state?.site || null,
        favoritesFromState: route.state?.favorites || [],
        siteId: route.params.id 
      }),
    },
    {
      path: '/perfil',
      name: 'Profile',
      component: () => import('../views/ProfileView.vue'),
    },
    {
      path: '/mantenimiento',
      name: 'maintenance',
      component: () => import('../views/MaintenanceView.vue'),
    },
  ],
})

// Guard global para verificar modo de mantenimiento
router.beforeEach(async (to, from, next) => {
  // No verificar si ya estamos en la página de mantenimiento
  if (to.name === 'maintenance') {
    next()
    return
  }

  // Verificar el estado del flag de mantenimiento
  const { isActive } = await checkMaintenanceMode()

  if (isActive) {
    // Redirigir a la página de mantenimiento
    next({ name: 'maintenance' })
  } else {
    // Continuar con la navegación normal
    next()
  }
})

export default router
