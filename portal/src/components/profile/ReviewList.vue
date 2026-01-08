<template>
  <div class="bg-white rounded-lg shadow-sm md:shadow-md p-4 md:p-6">
    <h2 class="text-xl md:text-2xl font-bold pb-5 mb-4 md:mb-6 flex items-center justify-center" style="color: #a78bfa;">
      <svg
        class="w-5 h-5 md:w-6 md:h-6 mr-2"
        style="color: #a78bfa;"
        fill="none"
        stroke="currentColor"
        viewBox="0 0 24 24"
      >
        <path
          stroke-linecap="round"
          stroke-linejoin="round"
          stroke-width="2"
          d="M15.232 5.232l3.536 3.536m-2.036-5.036a2.5 2.5 0 113.536 3.536L6.5 21.036H3v-3.572L16.732 3.732z"
        />
      </svg>
      Mis Reseñas
    </h2>

    <!-- Mensaje de reseñas deshabilitadas -->
    <div v-if="!reviewsEnabled" class="bg-amber-50 border border-amber-200 rounded-lg p-3 md:p-4 mb-4 md:mb-6">
      <div class="flex items-start gap-3">
        <svg class="w-5 h-5 text-amber-500 mt-0.5 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"/>
        </svg>
        <div class="text-sm text-amber-800">
          Las reseñas están temporalmente deshabilitadas. No es posible editar reseñas en este momento.
        </div>
      </div>
    </div>

    <!-- Lista de Reseñas -->
    <div v-if="reviews.length > 0">
      <div class="space-y-4">
        <ReviewCard
          v-for="review in paginatedReviews"
          :key="review.id"
          :review="review"
          :is-editing="editingReviewId === review.id"
          :reviews-enabled="reviewsEnabled"
          @edit="handleEdit"
          @delete="handleDelete"
          @save="handleSave"
          @cancel="handleCancel"
        />
      </div>

      <div v-if="totalPages > 1" class="mt-6">
        <PaginationNav
          :current-page="currentPage"
          :total-pages="totalPages"
          @update:page="$emit('update:currentPage', $event)"
        />
      </div>
    </div>

    <!-- Mensaje Vacío -->
    <div v-else class="text-center py-12">
      <svg
        class="w-16 h-16 mx-auto text-gray-300 mb-4"
        fill="none"
        stroke="currentColor"
        viewBox="0 0 24 24"
      >
        <path
          stroke-linecap="round"
          stroke-linejoin="round"
          stroke-width="2"
          d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z"
        />
      </svg>
      <p class="text-gray-500 text-lg">Aún no escribiste reseñas.</p>
    </div>

    <!-- Modal de confirmación de eliminación -->
    <DeleteReviewModal
      :is-open="showDeleteModal"
      :review="reviewToDelete"
      @close="closeDeleteModal"
      @confirm="confirmDelete"
    />
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import ReviewCard from './ReviewCard.vue'
import DeleteReviewModal from './DeleteReviewModal.vue'
import PaginationNav from '../PaginationNav.vue'

const props = defineProps({
  reviews: {
    type: Array,
    required: true
  },
  currentPage: {
    type: Number,
    default: 1
  },
  reviewsPerPage: {
    type: Number,
    default: 5
  },
  reviewsEnabled: {
    type: Boolean,
    default: true
  }
})

const emit = defineEmits(['update:currentPage', 'edit-review', 'delete-review'])

// Estado de edición
const editingReviewId = ref(null)

// Estado del modal de eliminación
const showDeleteModal = ref(false)
const reviewToDelete = ref(null)

// Paginación
const totalPages = computed(() => Math.ceil(props.reviews.length / props.reviewsPerPage))

const paginatedReviews = computed(() => {
  const start = (props.currentPage - 1) * props.reviewsPerPage
  return props.reviews.slice(start, start + props.reviewsPerPage)
})

// Handlers
const handleEdit = (review) => {
  editingReviewId.value = review.id
}

const handleCancel = () => {
  editingReviewId.value = null
}

const handleSave = (editData) => {
  emit('edit-review', editingReviewId.value, editData)
  editingReviewId.value = null
}

const handleDelete = (review) => {
  reviewToDelete.value = review
  showDeleteModal.value = true
}

const closeDeleteModal = () => {
  showDeleteModal.value = false
  reviewToDelete.value = null
}

const confirmDelete = () => {
  emit('delete-review', reviewToDelete.value)
  closeDeleteModal()
}
</script>
