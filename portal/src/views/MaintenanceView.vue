<template>
  <div class="maintenance-container">
    <div class="maintenance-content">
      <div class="maintenance-icon">
        <svg xmlns="http://www.w3.org/2000/svg" width="120" height="120" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <circle cx="12" cy="12" r="10"></circle>
          <line x1="12" y1="8" x2="12" y2="12"></line>
          <line x1="12" y1="16" x2="12.01" y2="16"></line>
        </svg>
      </div>
      <h1 class="maintenance-title">Sistema en Mantenimiento</h1>
      <p class="maintenance-message">{{ message || 'El portal se encuentra temporalmente fuera de servicio por tareas de mantenimiento.' }}</p>
      <p class="maintenance-submessage">Por favor, intenta nuevamente más tarde.</p>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { baseUrl } from '@/helpers/routes'

const router = useRouter()
const message = ref('')
const checking = ref(false)

const checkMaintenanceMode = async () => {
  try {
    const response = await fetch(`${baseUrl}/api/feature-flags/portal_maintenance_mode`)
    const data = await response.json()
    return data
  } catch (error) {
    console.error('Error al verificar modo de mantenimiento:', error)
    return null
  }
}

const checkAgain = async () => {
  checking.value = true
  const data = await checkMaintenanceMode()
  
  if (data && !data.estado) {
    // El modo de mantenimiento está desactivado, redirigir al home
    router.push('/')
  } else if (data && data.mensaje) {
    message.value = data.mensaje
  }
  
  checking.value = false
}

onMounted(async () => {
  const data = await checkMaintenanceMode()
  if (data && data.mensaje) {
    message.value = data.mensaje
  }
})
</script>

<style scoped>
.maintenance-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 20px;
}

.maintenance-content {
  background: white;
  border-radius: 20px;
  padding: 60px 40px;
  max-width: 600px;
  width: 100%;
  text-align: center;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
}

.maintenance-icon {
  color: #667eea;
  margin-bottom: 30px;
  display: flex;
  justify-content: center;
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.6;
  }
}

.maintenance-title {
  font-size: 2.5rem;
  font-weight: 700;
  color: #2d3748;
  margin-bottom: 20px;
}

.maintenance-message {
  font-size: 1.25rem;
  color: #4a5568;
  margin-bottom: 15px;
  line-height: 1.6;
}

.maintenance-submessage {
  font-size: 1rem;
  color: #718096;
  margin-bottom: 40px;
}

.retry-button {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  padding: 15px 40px;
  border-radius: 10px;
  font-size: 1.1rem;
  font-weight: 600;
  cursor: pointer;
  transition: transform 0.2s, box-shadow 0.2s;
}

.retry-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 20px rgba(102, 126, 234, 0.4);
}

.retry-button:active {
  transform: translateY(0);
}

@media (max-width: 768px) {
  .maintenance-content {
    padding: 40px 30px;
  }

  .maintenance-title {
    font-size: 2rem;
  }

  .maintenance-message {
    font-size: 1.1rem;
  }

  .maintenance-icon svg {
    width: 80px;
    height: 80px;
  }
}
</style>
