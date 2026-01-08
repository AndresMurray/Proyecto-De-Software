let allTags = [];
let selectedTagsArray = [];

// Función para mostrar sugerencias
function showSuggestions(searchTerm) {
  const suggestionsDiv = document.getElementById('tags-suggestions');
  
  if (searchTerm.length < 1) {
    suggestionsDiv.style.display = 'none';
    return;
  }
  
  const filteredTags = allTags.filter(tag => 
    tag.nombre.toLowerCase().includes(searchTerm.toLowerCase()) &&
    !selectedTagsArray.some(selected => selected.id === tag.id)
  );
  
  if (filteredTags.length === 0) {
    suggestionsDiv.style.display = 'none';
    return;
  }
  
  suggestionsDiv.innerHTML = filteredTags.map(tag => 
    `<div class="suggestion-item p-2 is-clickable" data-tag-id="${tag.id}" data-tag-name="${tag.nombre}">
      ${tag.nombre}
    </div>`
  ).join('');
  
  suggestionsDiv.style.display = 'block';
  
  suggestionsDiv.querySelectorAll('.suggestion-item').forEach(item => {
    item.addEventListener('click', function() {
      addTag(this.dataset.tagId, this.dataset.tagName);
    });
    
    item.addEventListener('mouseenter', function() {
      this.style.backgroundColor = '#f5f5f5';
    });
    item.addEventListener('mouseleave', function() {
      this.style.backgroundColor = '';
    });
  });
}

// Agregar un tag
function addTag(tagId, tagName) {
  if (selectedTagsArray.some(tag => tag.id === tagId)) {
    return;
  }

  selectedTagsArray.push({ id: tagId, nombre: tagName });
  
  updateSelectedTagsDisplay();
  
  document.getElementById('tags-search').value = '';
  document.getElementById('tags-suggestions').style.display = 'none';
  
  updateHiddenField();
}

// Eliminar un tag
function removeTag(tagId) {
  selectedTagsArray = selectedTagsArray.filter(tag => tag.id !== tagId);
  updateSelectedTagsDisplay();
  updateHiddenField();
}

// Función para actualizar la visualización de tags seleccionados
function updateSelectedTagsDisplay() {
  const displayDiv = document.getElementById('selected-tags-display');
  
  if (selectedTagsArray.length === 0) {
    displayDiv.innerHTML = '<span class="has-text-grey-light">No hay tags seleccionados</span>';
    return;
  }
  
  displayDiv.innerHTML = selectedTagsArray.map(tag => 
    `<span class="tag is-primary is-medium">
      ${tag.nombre}
      <button type="button" class="delete is-small ml-1" onclick="removeTag('${tag.id}')" aria-label="Eliminar ${tag.nombre}"></button>
    </span>`
  ).join('');
}

function updateHiddenField() {
  const tagIds = selectedTagsArray.map(tag => tag.id);
  document.getElementById('selected_tags').value = tagIds.join(',');
}


document.addEventListener('DOMContentLoaded', function() {
  const tagsDataDiv = document.getElementById('tags-data');
  if (tagsDataDiv) {
    try {
      allTags = JSON.parse(tagsDataDiv.dataset.allTags || '[]');
      selectedTagsArray = JSON.parse(tagsDataDiv.dataset.selectedTags || '[]');
    } catch (e) {
      console.error('Error parsing tags data:', e);
      allTags = [];
      selectedTagsArray = [];
    }
  }
  
  // Configurar event listeners
  const searchInput = document.getElementById('tags-search');
  if (searchInput) {
    searchInput.addEventListener('input', function() {
      showSuggestions(this.value);
    });
  }
  
  document.addEventListener('click', function(e) {
    if (!e.target.closest('#tags-search') && !e.target.closest('#tags-suggestions')) {
      const suggestionsDiv = document.getElementById('tags-suggestions');
      if (suggestionsDiv) {
        suggestionsDiv.style.display = 'none';
      }
    }
  });
  
  // Inicializar display
  updateSelectedTagsDisplay();
  updateHiddenField();
});

// Hacer funciones disponibles globalmente para onclick
window.removeTag = removeTag;