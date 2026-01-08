import { baseUrl } from './routes'

/**
 * Verifica si el portal está en modo de mantenimiento
 * @returns {Promise<{isActive: boolean, message: string}>}
 */
export async function checkMaintenanceMode() {
  try {
    const response = await fetch(`${baseUrl}/api/feature-flags/portal_maintenance_mode`)
    
    if (!response.ok) {
      throw new Error('Error al obtener el estado del flag')
    }
    
    const data = await response.json()
    
    return {
      isActive: data.estado === true,
      message: data.mensaje || 'El portal se encuentra en mantenimiento.'
    }
  } catch (error) {
    console.error('Error al verificar modo de mantenimiento:', error)
    // En caso de error, asumimos que NO está en mantenimiento para no bloquear acceso
    return {
      isActive: false,
      message: ''
    }
  }
}

/**
 * Verifica si las reseñas están habilitadas
 * @returns {Promise<{isEnabled: boolean}>}
 */
export async function checkReviewsEnabled() {
  try {
    const response = await fetch(`${baseUrl}/api/feature-flags/reviews_enabled`)
    
    if (!response.ok) {
      throw new Error('Error al obtener el estado del flag')
    }
    
    const data = await response.json()
    
    return {
      isEnabled: data.estado === true
    }
  } catch (error) {
    console.error('Error al verificar estado de reseñas:', error)
    // En caso de error, asumimos que están habilitadas para no bloquear funcionalidad
    return {
      isEnabled: true
    }
  }
}
