import { ref } from 'vue'
import { baseUrl } from './routes.js'
import { useAuthStore } from '../stores/auth.js'

export function useReviews() {
  const auth = useAuthStore()
  const reviews = ref([])
  const loading = ref(false)
  const error = ref(null)
  const page = ref(1)
  const perPage = ref(5)
  const total = ref(0)
  const totalPages = ref(0)
  const hasUserReview = ref(false)
  const userReviewId = ref(null)

  async function checkUserReview(siteId) {
    if (!auth.isAuthenticated) {
      hasUserReview.value = false
      userReviewId.value = null
      return
    }

    try {
      const url = `${baseUrl}/api/sites/${siteId}/reviews/check`
      const resp = await fetch(url, { credentials: 'include' })
      
      if (!resp.ok) {
        hasUserReview.value = false
        userReviewId.value = null
        return
      }
      
      const body = await resp.json()
      hasUserReview.value = body.has_review || false
      userReviewId.value = body.review_id || null
    } catch (err) {
      console.error('Error checking user review:', err)
      hasUserReview.value = false
      userReviewId.value = null
    }
  }

  async function fetchReviews(siteId, p = 1, pp = 5) {
    loading.value = true
    error.value = null
    try {
      page.value = p
      perPage.value = pp
      const url = `${baseUrl}/api/sites/${siteId}/reviews?page=${p}&per_page=${pp}`
      const resp = await fetch(url, { credentials: 'include' })
      if (!resp.ok) {
        if (resp.status === 401) {
          error.value = 'Necesitas iniciar sesión para ver las reseñas.'
        } else {
          error.value = 'Error al cargar reseñas.'
        }
        reviews.value = []
        total.value = 0
        totalPages.value = 0
        return
      }
      const body = await resp.json()
      // API devuelve { meta, data }
      reviews.value = body.data || []
      total.value = body.meta?.total || reviews.value.length
      totalPages.value = body.meta?.total_pages || Math.ceil(total.value / perPage.value)
    } catch (err) {
      console.error('Error fetching reviews:', err)
      error.value = 'Error de conexión al cargar reseñas.'
    } finally {
      loading.value = false
    }
  }

  async function submitReview(siteId, { descripcion, puntuacion }) {
    if (!auth.user) {
      return { ok: false, message: 'No autenticado' }
    }

    const payload = {
      descripcion,
      puntuacion,
      id_persona: auth.user.id,
    }

    try {
      const url = `${baseUrl}/api/sites/${siteId}/reviews`
      const resp = await fetch(url, {
        method: 'POST',
        credentials: 'include',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      })

      if (resp.status === 201) {
        const data = await resp.json()
        return { ok: true, data }
      }

      const err = await resp.json().catch(() => ({}))
      return { ok: false, message: err.error || err.errors || 'Error al crear reseña' }
    } catch (e) {
      console.error('Error submitting review:', e)
      return { ok: false, message: 'Error de conexión' }
    }
  }

  async function updateReview(siteId, reviewId, { descripcion, puntuacion }) {
    if (!auth.user) {
      return { ok: false, message: 'No autenticado' }
    }

    const payload = {
      descripcion,
      puntuacion,
    }

    try {
      const url = `${baseUrl}/api/sites/${siteId}/reviews/${reviewId}`
      const resp = await fetch(url, {
        method: 'PUT',
        credentials: 'include',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      })

      if (resp.ok) {
        const data = await resp.json()
        return { ok: true, data }
      }

      const err = await resp.json().catch(() => ({}))
      return { ok: false, message: err.error || err.errors || 'Error al editar reseña' }
    } catch (e) {
      console.error('Error updating review:', e)
      return { ok: false, message: 'Error de conexión' }
    }
  }

  async function deleteReview(siteId, reviewId) {
    if (!auth.user) {
      return { ok: false, message: 'No autenticado' }
    }

    try {
      const url = `${baseUrl}/api/sites/${siteId}/reviews/${reviewId}`
      const resp = await fetch(url, {
        method: 'DELETE',
        credentials: 'include',
      })

      if (resp.ok) {
        const data = await resp.json()
        return { ok: true, data }
      }

      const err = await resp.json().catch(() => ({}))
      return { ok: false, message: err.error || err.errors || 'Error al eliminar reseña' }
    } catch (e) {
      console.error('Error deleting review:', e)
      return { ok: false, message: 'Error de conexión' }
    }
  }

  return {
    reviews,
    loading,
    error,
    page,
    perPage,
    total,
    totalPages,
    hasUserReview,
    userReviewId,
    fetchReviews,
    checkUserReview,
    submitReview,
    updateReview,
    deleteReview,
  }
}
