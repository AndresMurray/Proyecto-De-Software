<script setup>
import { ref, watch } from 'vue'

const props = defineProps({
  isOpen: {
    type: Boolean,
    required: true
  },
  userData: {
    type: Object,
    required: true
  }
})

const emit = defineEmits(['close', 'save'])

// Datos locales del formulario
const formData = ref({
  nombre: '',
  apellido: ''
})

// Estados
const loading = ref(false)
const errors = ref([])

// Observar cambios en userData para actualizar el formulario
watch(() => props.userData, (newData) => {
  if (newData) {
    formData.value = {
      nombre: newData.nombre || '',
      apellido: newData.apellido || ''
    }
  }
}, { immediate: true })

// Cerrar modal
const closeModal = () => {
  if (!loading.value) {
    errors.value = []
    emit('close')
  }
}

// Guardar cambios
const saveChanges = async () => {
  // Limpiar errores previos
  errors.value = []

  // Validaciones de nombre
  if (!formData.value.nombre.trim()) {
    errors.value.push('El nombre es obligatorio')
  } else {
    if (formData.value.nombre.trim().length < 2) {
      errors.value.push('El nombre debe tener al menos 2 caracteres')
    }
    if (/\d/.test(formData.value.nombre)) {
      errors.value.push('El nombre no debe contener números')
    }
  }
  
  // Validaciones de apellido
  if (!formData.value.apellido.trim()) {
    errors.value.push('El apellido es obligatorio')
  } else {
    if (formData.value.apellido.trim().length < 2) {
      errors.value.push('El apellido debe tener al menos 2 caracteres')
    }
    if (/\d/.test(formData.value.apellido)) {
      errors.value.push('El apellido no debe contener números')
    }
  }

  // Si hay errores, no continuar
  if (errors.value.length > 0) {
    return
  }

  loading.value = true

  try {
    // Emitir evento con los datos actualizados
    await emit('save', {
      nombre: formData.value.nombre.trim(),
      apellido: formData.value.apellido.trim()
    })
    // Si llegamos aquí, el guardado fue exitoso
    loading.value = false
  } catch (err) {
    errors.value.push(err?.message || 'Error al guardar los cambios. Por favor, intenta nuevamente.')
    loading.value = false
  }
}

// Cerrar modal con tecla Escape
const handleKeydown = (e) => {
  if (e.key === 'Escape' && !loading.value) {
    closeModal()
  }
}
</script>

<template>
  <!-- Overlay oscuro -->
  <Teleport to="body">
    <Transition name="fade">
      <div
        v-if="isOpen"
        class="fixed inset-0 z-50 flex items-center justify-center bg-transparent backdrop-blur-sm p-3 md:p-4"
        @click.self="closeModal"
        @keydown="handleKeydown"
      >
        <!-- Modal -->
        <Transition name="scale">
          <div
            v-if="isOpen"
            class="bg-linear-to-br from-indigo-50 to-purple-50 rounded-2xl md:rounded-3xl shadow-xl md:shadow-2xl w-full max-w-md transform transition-all border border-indigo-100"
            role="dialog"
            aria-modal="true"
            aria-labelledby="modal-title"
          >
            <!-- Header -->
            <div class="flex items-center justify-between p-4 md:p-6 border-b border-indigo-200 bg-white bg-opacity-50 rounded-t-2xl md:rounded-t-3xl backdrop-blur-sm">
              <h2 id="modal-title" class="text-xl md:text-2xl font-bold bg-linear-to-r from-indigo-600 to-purple-600 bg-clip-text text-transparent">
                Editar Perfil
              </h2>
              <button
                @click="closeModal"
                :disabled="loading"
                class="cursor-pointer text-gray-400 hover:text-indigo-600 transition-colors disabled:opacity-50 disabled:cursor-not-allowed hover:bg-indigo-50 rounded-full p-1"
                aria-label="Cerrar modal"
              >
                <svg class="w-5 h-5 md:w-6 md:h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path
                    stroke-linecap="round"
                    stroke-linejoin="round"
                    stroke-width="2"
                    d="M6 18L18 6M6 6l12 12"
                  />
                </svg>
              </button>
            </div>

            <!-- Body -->
            <div class="p-4 md:p-6 space-y-4 md:space-y-5">
              <!-- Mensajes de error -->
              <div v-if="errors.length > 0" class="bg-red-50 border border-red-200 rounded-lg md:rounded-xl p-3 md:p-4 shadow-sm">
                <div class="flex items-start space-x-2 md:space-x-3">
                  <svg class="w-5 h-5 md:w-6 md:h-6 text-red-500 shrink-0 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
                    <path
                      fill-rule="evenodd"
                      d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z"
                      clip-rule="evenodd"
                    />
                  </svg>
                  <div class="flex-1">
                    <ul class="space-y-1">
                      <li v-for="(error, index) in errors" :key="index" class="text-xs md:text-sm text-red-800 font-medium">
                        • {{ error }}
                      </li>
                    </ul>
                  </div>
                </div>
              </div>

              <!-- Campo Nombre -->
              <div class="flex flex-col md:flex-row md:items-center gap-2 md:gap-4 pb-3">
                <label for="nombre" class="text-base md:text-lg font-bold text-gray-800 md:w-28 shrink-0">
                  Nombre <span class="text-red-600 text-lg md:text-xl">*</span>
                </label>
                <input
                  id="nombre"
                  v-model="formData.nombre"
                  type="text"
                  :disabled="loading"
                  class="flex-1 px-3 py-2 md:px-4 md:py-3 text-sm md:text-base bg-white border border-indigo-200 rounded-lg md:rounded-xl focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 transition disabled:bg-gray-100 disabled:cursor-not-allowed shadow-sm hover:border-indigo-300"
                  placeholder="Ingresa tu nombre"
                  required
                />
              </div>

              <!-- Campo Apellido -->
              <div class="flex flex-col md:flex-row md:items-center gap-2 md:gap-4">
                <label for="apellido" class="text-base md:text-lg font-bold text-gray-800 md:w-28 shrink-0">
                  Apellido <span class="text-red-600 text-lg md:text-xl">*</span>
                </label>
                <input
                  id="apellido"
                  v-model="formData.apellido"
                  type="text"
                  :disabled="loading"
                  class="flex-1 px-3 py-2 md:px-4 md:py-3 text-sm md:text-base bg-white border border-indigo-200 rounded-lg md:rounded-xl focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 transition disabled:bg-gray-100 disabled:cursor-not-allowed shadow-sm hover:border-indigo-300"
                  placeholder="Ingresa tu apellido"
                  required
                />
              </div>
            </div>

            <!-- Footer -->
            <div class="flex flex-col-reverse sm:flex-row sm:items-center sm:justify-end gap-2 sm:gap-3 p-4 md:p-6 border-t border-indigo-200 bg-white bg-opacity-50 rounded-b-2xl md:rounded-b-3xl backdrop-blur-sm">
              <button
                @click="closeModal"
                :disabled="loading"
                class="cursor-pointer w-full sm:w-auto px-4 py-2 md:px-6 md:py-2.5 text-sm md:text-base border-2 border-indigo-200 rounded-full text-gray-700 font-semibold hover:bg-indigo-50 hover:border-indigo-300 transition-all disabled:opacity-50 disabled:cursor-not-allowed shadow-sm"
              >
                Cancelar
              </button>
              <button
                @click="saveChanges"
                :disabled="loading"
                class="cursor-pointer w-full sm:w-auto px-4 py-2 md:px-6 md:py-2.5 text-sm md:text-base bg-linear-to-r from-indigo-600 to-purple-600 text-white rounded-full font-semibold hover:from-indigo-700 hover:to-purple-700 transition-all disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center space-x-2 shadow-lg hover:shadow-xl transform hover:scale-105"
              >
                <svg
                  v-if="loading"
                  class="animate-spin h-4 w-4 md:h-5 md:w-5"
                  xmlns="http://www.w3.org/2000/svg"
                  fill="none"
                  viewBox="0 0 24 24"
                >
                  <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                  <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
                <span>{{ loading ? 'Guardando...' : 'Guardar cambios' }}</span>
              </button>
            </div>
          </div>
        </Transition>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped>
/* Transición para el overlay */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

/* Transición para el modal */
.scale-enter-active,
.scale-leave-active {
  transition: all 0.3s ease;
}

.scale-enter-from,
.scale-leave-to {
  opacity: 0;
  transform: scale(0.95);
}
</style>
