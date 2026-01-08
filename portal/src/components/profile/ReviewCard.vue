<template>
  <div class="border rounded-lg p-3 md:p-4 hover:bg-gray-50 transition-colors">
    <!-- Modo visualización -->
    <div v-if="!isEditing">
      <div class="flex flex-col md:flex-row md:items-start md:justify-between mb-2 gap-2">
        <div class="flex-1">
          <h3 class="font-semibold text-gray-900 text-sm md:text-base">{{ review.sitio }}</h3>
          <div class="flex items-center mt-1">
            <div class="flex text-yellow-400">
              <svg
                v-for="star in 5"
                :key="star"
                class="w-3 h-3 md:w-4 md:h-4"
                :class="star <= review.puntuacion ? 'text-yellow-400' : 'text-gray-300'"
                fill="currentColor"
                viewBox="0 0 20 20"
              >
                <path
                  d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.286 3.967a1 1 0 00.95.69h4.173c.969 0 1.371 1.24.588 1.81l-3.374 2.455a1 1 0 00-.364 1.118l1.287 3.967c.3.921-.755 1.688-1.538 1.118L10 13.347l-3.374 2.455c-.783.57-1.838-.197-1.538-1.118l1.287-3.967a1 1 0 00-.364-1.118L2.638 9.394c-.783-.57-.38-1.81.588-1.81h4.173a1 1 0 00.95-.69L9.05 2.927z"
                />
              </svg>
            </div>
            <span class="ml-2 text-xs md:text-sm text-gray-500">{{ review.created_at }}</span>
          </div>
        </div>
        <div class="flex items-center gap-2 self-start md:self-auto">
          <span
            class="px-3 py-1 text-xs rounded-full"
            :class="{
              'bg-green-100 text-green-800': review.estado === 'Aprobada',
              'bg-yellow-100 text-yellow-800': review.estado === 'Pendiente',
              'bg-red-100 text-red-800': review.estado === 'Rechazada'
            }"
          >
            {{ review.estado }}
          </span>
        </div>
      </div>
      <p class="text-gray-700 text-sm md:text-base mt-2 mb-3">{{ review.descripcion }}</p>
      
      <!-- Botones de acción -->
      <div class="flex flex-col sm:flex-row gap-2 sm:justify-end">
        <button
          v-if="canEdit"
          @click="$emit('edit', review)"
          class="px-3 py-1.5 text-xs md:text-sm bg-indigo-50 text-indigo-700 rounded-lg hover:bg-indigo-100 transition-colors flex items-center justify-center gap-1"
        >
          <svg class="w-3 h-3 md:w-4 md:h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
          </svg>
          Editar
        </button>
        <button
          v-if="canDelete"
          @click="$emit('delete', review)"
          class="px-3 py-1.5 text-xs md:text-sm bg-red-50 text-red-700 rounded-lg hover:bg-red-100 transition-colors flex items-center justify-center gap-1"
        >
          <svg class="w-3 h-3 md:w-4 md:h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
          </svg>
          Eliminar
        </button>
      </div>
    </div>
    
    <!-- Modo edición -->
    <div v-else class="space-y-3">
      <div class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-1">
        <h3 class="font-semibold text-gray-900 text-sm md:text-base">{{ review.sitio }}</h3>
        <span class="text-xs md:text-sm text-gray-500">{{ review.created_at }}</span>
      </div>
      
      <!-- Campo de puntuación -->
      <div>
        <label class="block text-xs md:text-sm font-medium text-gray-700 mb-1">Puntuación</label>
        <div class="flex gap-1 md:gap-2">
          <button
            v-for="star in 5"
            :key="star"
            @click="updatePuntuacion(star)"
            type="button"
            class="focus:outline-none"
          >
            <svg
              class="w-6 h-6 md:w-8 md:h-8 transition-colors"
              :class="star <= editData.puntuacion ? 'text-yellow-400' : 'text-gray-300'"
              fill="currentColor"
              viewBox="0 0 20 20"
            >
              <path
                d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.286 3.967a1 1 0 00.95.69h4.173c.969 0 1.371 1.24.588 1.81l-3.374 2.455a1 1 0 00-.364 1.118l1.287 3.967c.3.921-.755 1.688-1.538 1.118L10 13.347l-3.374 2.455c-.783.57-1.838-.197-1.538-1.118l1.287-3.967a1 1 0 00-.364-1.118L2.638 9.394c-.783-.57-.38-1.81.588-1.81h4.173a1 1 0 00.95-.69L9.05 2.927z"
              />
            </svg>
          </button>
        </div>
      </div>
      
      <!-- Campo de descripción -->
      <div>
        <label class="block text-xs md:text-sm font-medium text-gray-700 mb-1">Descripción</label>
        <textarea
          v-model="editData.descripcion"
          rows="3"
          class="w-full px-2 py-2 md:px-3 text-sm md:text-base border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
          placeholder="Escribe tu opinión..."
        ></textarea>
      </div>
      
      <!-- Botones de acción -->
      <div class="flex flex-col sm:flex-row gap-2 sm:justify-end">
        <button
          @click="$emit('cancel')"
          class="px-4 py-2 text-xs md:text-sm bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 transition-colors"
        >
          Cancelar
        </button>
        <button
          @click="$emit('save', editData)"
          class="px-4 py-2 text-xs md:text-sm bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors"
        >
          Guardar
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, ref, watch } from 'vue'

const props = defineProps({
  review: {
    type: Object,
    required: true
  },
  isEditing: {
    type: Boolean,
    default: false
  },
  reviewsEnabled: {
    type: Boolean,
    default: true
  }
})

defineEmits(['edit', 'delete', 'save', 'cancel'])

// Lógica de permisos
const canEdit = computed(() => props.review.estado === 'Aprobada' && props.reviewsEnabled)
const canDelete = computed(() => 
  (props.review.estado === 'Aprobada' || 
  props.review.estado === 'Pendiente' || 
  props.review.estado === 'Rechazada')
)

// Datos de edición
const editData = ref({
  descripcion: props.review.descripcion,
  puntuacion: props.review.puntuacion
})

// Actualizar editData cuando cambia el review
watch(() => props.review, (newReview) => {
  editData.value = {
    descripcion: newReview.descripcion,
    puntuacion: newReview.puntuacion
  }
}, { deep: true })

const updatePuntuacion = (value) => {
  editData.value.puntuacion = value
}
</script>
