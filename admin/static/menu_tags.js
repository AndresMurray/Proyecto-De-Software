function initModalHandlers() {
  const modal = document.getElementById('delete-modal');
  const modalClose = document.getElementById('modal-close');
  const confirmBtn = document.getElementById('confirm-delete');
  const cancelBtn = document.getElementById('cancel-delete');
  const tagNameDisplay = document.getElementById('tag-name-display');
  const modalMotivo = document.getElementById('modal-motivo');
  const modalMotivoContainer = document.getElementById('modal-motivo-container');
  let currentForm = null;
  let currentAction = null;

 
  // buttons that trigger confirmation modal. Keeps backward compatibility with existing
  // `.delete-btn` elements used for tags and allows using the same modal for other actions
  // by adding `data-action="approve|reject|delete"` and `data-tag-id` / `data-tag-name`.
  document.querySelectorAll('.delete-btn').forEach(btn => {
    btn.addEventListener('click', function() {
      const tagId = this.dataset.tagId; // identifier used to find the corresponding form
      const tagName = this.dataset.tagName || '';
      const action = this.dataset.action || 'delete';

      // find the form by convention: id="delete-form-<tagId>"
      currentForm = document.getElementById(`delete-form-${tagId}`);

      // set the item name in the modal
      tagNameDisplay.textContent = tagName;

      // adjust modal title and confirm button label depending on action
      const titleEl = modal.querySelector('.modal-card-title span:last-child');
      if (titleEl) {
        if (action === 'approve') titleEl.textContent = 'Confirmar aprobación';
        else if (action === 'reject') titleEl.textContent = 'Confirmar rechazo';
        else titleEl.textContent = 'Confirmar eliminación';
      }

  if (confirmBtn) {
        // set icon + text
        if (action === 'approve') {
          confirmBtn.innerHTML = '<span class="icon"><i class="fas fa-check"></i></span><span>Sí, aprobar</span>';
          confirmBtn.classList.remove('is-danger');
          confirmBtn.classList.add('is-success');
        } else if (action === 'reject') {
          confirmBtn.innerHTML = '<span class="icon"><i class="fas fa-times"></i></span><span>Sí, rechazar</span>';
          confirmBtn.classList.remove('is-danger');
          confirmBtn.classList.add('is-warning');
        } else {
          confirmBtn.innerHTML = '<span class="icon"><i class="fas fa-trash"></i></span><span>Sí, eliminar</span>';
          confirmBtn.classList.remove('is-warning','is-success');
          confirmBtn.classList.add('is-danger');
        }
      }

      // if action is reject, show motivo textarea inside modal, otherwise hide it
      currentAction = action;
      if (modalMotivoContainer && modalMotivo) {
        if (action === 'reject') {
          modalMotivoContainer.style.display = 'block';
          modalMotivo.value = '';
        } else {
          modalMotivoContainer.style.display = 'none';
          modalMotivo.value = '';
        }
      }

      modal.classList.add('is-active');
      document.body.classList.add('is-clipped');
    });
  });

  
  function closeModal() {
    modal.classList.remove('is-active');
    document.body.classList.remove('is-clipped');
    currentForm = null;
  }

  
  modalClose.addEventListener('click', closeModal);
  cancelBtn.addEventListener('click', closeModal);
  
  
  modal.querySelector('.modal-background').addEventListener('click', closeModal);

  
  confirmBtn.addEventListener('click', function() {
    if (currentForm) {
      // if current action is reject, copy motivo from modal to hidden input in the form
      if (currentAction === 'reject' && modalMotivo) {
        const motivoInput = currentForm.querySelector('input[name="motivo"]');
        if (motivoInput) {
          motivoInput.value = modalMotivo.value || '';
        } else {
          // if no hidden input, create one
          const input = document.createElement('input');
          input.type = 'hidden';
          input.name = 'motivo';
          input.value = modalMotivo.value || '';
          currentForm.appendChild(input);
        }
      }
      currentForm.submit();
    }
  });

  
  document.addEventListener('keydown', function(e) {
    if (e.key === 'Escape' && modal.classList.contains('is-active')) {
      closeModal();
    }
  });
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', initModalHandlers);
} else {
  initModalHandlers();
}
