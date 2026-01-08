/**
 * Módulo para manejo de carga de múltiples imágenes
 * @author Grupo 12
 * @version 1.0.0
 */

class ImageUploadManager {
  constructor(config = {}) {
    this.MAX_FILE_SIZE = config.maxFileSize || 5 * 1024 * 1024; // 5 MB
    this.MAX_IMAGES = config.maxImages || 10;
    this.ALLOWED_TYPES = config.allowedTypes || ['image/jpeg', 'image/jpg', 'image/png', 'image/webp'];
    this.ALLOWED_EXTENSIONS = config.allowedExtensions || ['jpg', 'jpeg', 'png', 'webp'];
    
    this.selectedFiles = [];
    this.existingImagesCount = config.existingImagesCount || 0;
    
    this.inputElement = null;
    this.fileNameDisplay = null;
    this.countDisplay = null;
    this.sizeDisplay = null;
    this.previewContainer = null;
    this.previewGrid = null;
    this.hiddenInputsContainer = null;
    
    this.init();
  }

  /**
   * Inicializa las referencias del DOM
   */
  init() {
    this.inputElement = document.getElementById('imagenes');
    this.fileNameDisplay = document.getElementById('file-name');
    this.countDisplay = document.getElementById('images-count');
    this.sizeDisplay = document.getElementById('total-size');
    this.previewContainer = document.getElementById('images-preview-container');
    this.previewGrid = document.getElementById('images-preview');
    
    // Crear contenedor para inputs ocultos
    this.hiddenInputsContainer = document.getElementById('hidden-inputs-container');
    if (!this.hiddenInputsContainer) {
      this.hiddenInputsContainer = document.createElement('div');
      this.hiddenInputsContainer.id = 'hidden-inputs-container';
      this.hiddenInputsContainer.style.display = 'none';
      this.inputElement?.parentNode?.appendChild(this.hiddenInputsContainer);
    }
    
    if (!this.inputElement) {
      console.error('ImageUploadManager: Input element not found');
      return;
    }
  }

  /**
   * Maneja la selección de archivos
   * @param {HTMLInputElement} input - El input file
   */
  handleFileSelect(input) {
    const newFiles = Array.from(input.files);
    
    if (newFiles.length === 0) {
      return;
    }
    
    // Calcular cuántas imágenes más se pueden agregar
    const available = this.MAX_IMAGES - this.selectedFiles.length - this.existingImagesCount;
    
    if (available <= 0) {
      alert(
        `No puede agregar más imágenes. Límite alcanzado: ${this.MAX_IMAGES} imágenes.` +
        (this.existingImagesCount > 0 ? `\nYa tiene ${this.existingImagesCount} imagen(es) existente(s).` : '')
      );
      input.value = '';
      return;
    }
    
    // Si se seleccionaron más archivos de los permitidos, solo tomar los primeros
    let filesToProcess = newFiles;
    if (newFiles.length > available) {
      filesToProcess = newFiles.slice(0, available);
      alert(
        `Solo se pueden agregar ${available} imagen(es) más. Se procesarán solo las primeras ${available} de las ${newFiles.length} seleccionadas.\n` +
        `Límite: ${this.MAX_IMAGES} imágenes totales.` +
        (this.existingImagesCount > 0 ? `\nYa tiene ${this.existingImagesCount} imagen(es) existente(s).` : '')
      );
    }
    
    const { validFiles, errors } = this.validateFiles(filesToProcess);
    
    if (errors.length > 0) {
      alert('Algunos archivos no se pudieron agregar:\n\n' + errors.join('\n\n'));
    }
    
    if (validFiles.length > 0) {
      this.selectedFiles = this.selectedFiles.concat(validFiles);
      this.updateHiddenInputs();
      this.updateUI();
    }
    
    input.value = '';
  }

  /**
   * Valida los archivos seleccionados
   * @param {File[]} files - Archivos a validar
   * @returns {{validFiles: File[], errors: string[]}}
   */
  validateFiles(files) {
    const validFiles = [];
    const errors = [];
    
    files.forEach((file) => {
      const isDuplicate = this.selectedFiles.some(
        f => f.name === file.name && f.size === file.size
      );
      
      if (isDuplicate) {
        errors.push(`"${file.name}": Ya está seleccionado.`);
        return;
      }
      
      const fileExtension = file.name.split('.').pop().toLowerCase();
      if (!this.ALLOWED_EXTENSIONS.includes(fileExtension)) {
        errors.push(`"${file.name}": Extensión no permitida. Use ${this.ALLOWED_EXTENSIONS.join(', ').toUpperCase()}.`);
        return;
      }
      
      if (!this.ALLOWED_TYPES.includes(file.type)) {
        errors.push(`"${file.name}": Tipo de archivo no permitido.`);
        return;
      }
      
      if (file.size > this.MAX_FILE_SIZE) {
        const fileSizeMB = (file.size / 1024 / 1024).toFixed(2);
        errors.push(`"${file.name}": Excede los ${this.MAX_FILE_SIZE / 1024 / 1024} MB (tamaño: ${fileSizeMB} MB).`);
        return;
      }
      
      validFiles.push(file);
    });
    
    return { validFiles, errors };
  }

  /**
   * Actualiza los inputs ocultos con los archivos seleccionados
   */
  updateHiddenInputs() {
    // Limpiar inputs anteriores
    this.hiddenInputsContainer.innerHTML = '';
    
    // Si no hay archivos seleccionados, restaurar el input original
    if (this.selectedFiles.length === 0) {
      this.inputElement.setAttribute('name', 'imagenes');
      return;
    }
    
    // Remover el atributo name del input original para que no se envíe
    // pero NO lo deshabilitamos para permitir múltiples selecciones
    this.inputElement.removeAttribute('name');
    
    // Crear un input hidden por cada archivo
    this.selectedFiles.forEach((file, index) => {
      const dt = new DataTransfer();
      dt.items.add(file);
      
      const hiddenInput = document.createElement('input');
      hiddenInput.type = 'file';
      hiddenInput.name = 'imagenes';
      hiddenInput.style.display = 'none';
      hiddenInput.files = dt.files;
      hiddenInput.dataset.imageIndex = index;
      
      this.hiddenInputsContainer.appendChild(hiddenInput);
    });
  }

  /**
   * Actualiza toda la UI
   */
  updateUI() {
    const totalSize = this.selectedFiles.reduce((sum, file) => sum + file.size, 0);
    this.updateFileInfo(totalSize);
    this.showPreviews();
  }

  /**
   * Actualiza la información de los archivos
   * @param {number} totalSize - Tamaño total en bytes
   */
  updateFileInfo(totalSize) {
    const filesCount = this.selectedFiles.length;
    
    if (filesCount === 0) {
      this.fileNameDisplay.textContent = 'Ningún archivo seleccionado';
    } else if (filesCount === 1) {
      this.fileNameDisplay.textContent = this.selectedFiles[0].name;
    } else {
      this.fileNameDisplay.textContent = `${filesCount} archivos seleccionados`;
    }
    
    // Mostrar contador con total incluyendo imágenes existentes
    const totalImages = filesCount + this.existingImagesCount;
    if (this.existingImagesCount > 0) {
      this.countDisplay.textContent = `${filesCount} nueva(s) | Total: ${totalImages}/${this.MAX_IMAGES}`;
    } else {
      this.countDisplay.textContent = `${filesCount}/${this.MAX_IMAGES}`;
    }
    
    const sizeInKB = (totalSize / 1024).toFixed(2);
    const sizeInMB = (totalSize / 1024 / 1024).toFixed(2);
    this.sizeDisplay.textContent = totalSize > 1024 * 1024 ? `${sizeInMB} MB` : `${sizeInKB} KB`;
  }

  /**
   * Muestra las previsualizaciones de las imágenes
   */
  showPreviews() {
    // Guardar los valores actuales de los campos antes de regenerar
    const savedValues = this.saveCurrentValues();
    
    this.previewGrid.innerHTML = '';
    
    if (this.selectedFiles.length === 0) {
      this.previewContainer.style.display = 'none';
      return;
    }
    
    this.selectedFiles.forEach((file, index) => {
      const reader = new FileReader();
      reader.onload = (e) => {
        this.createPreviewCard(e.target.result, file, index, savedValues[index]);
      };
      reader.readAsDataURL(file);
    });
    
    this.previewContainer.style.display = 'block';
  }
  
  /**
   * Guarda los valores actuales de los campos de metadata
   * @returns {Array} Array con los valores de cada imagen
   */
  saveCurrentValues() {
    const values = [];
    this.selectedFiles.forEach((file, index) => {
      const tituloInput = document.querySelector(`input[name="imagen_titulo_${index}"]`);
      const descripcionTextarea = document.querySelector(`textarea[name="imagen_descripcion_${index}"]`);
      const portadaCheckbox = document.querySelector(`input[name="imagen_portada_${index}"]`);
      
      values[index] = {
        titulo: tituloInput ? tituloInput.value : '',
        descripcion: descripcionTextarea ? descripcionTextarea.value : '',
        esPortada: portadaCheckbox ? portadaCheckbox.checked : false
      };
    });
    return values;
  }

  /**
   * Crea una tarjeta de previsualización
   * @param {string} dataURL - URL de datos de la imagen
   * @param {File} file - Archivo original
   * @param {number} index - Índice del archivo
   * @param {Object} savedValues - Valores guardados previamente
   */
  createPreviewCard(dataURL, file, index, savedValues = null) {
    const fileSizeKB = (file.size / 1024).toFixed(2);
    
    // Usar valores guardados si existen
    const titulo = savedValues ? savedValues.titulo : '';
    const descripcion = savedValues ? savedValues.descripcion : '';
    const esPortada = savedValues ? savedValues.esPortada : false;
    
    const cardHTML = `
      <div class="column is-half" id="preview-${index}">
        <div class="card">
          <div class="card-image">
            <figure class="image is-16by9">
              <img src="${dataURL}" 
                   alt="${this.escapeHtml(titulo) || 'Vista previa de imagen ' + (index + 1)}" 
                   id="preview-image-${index}"
                   style="object-fit: cover;">
            </figure>
            <button type="button" class="delete" 
                    style="position:absolute; top:5px; right:5px; z-index:10;"
                    onclick="imageUploadManager.removeImage(${index})"
                    title="Eliminar esta imagen"
                    aria-label="Eliminar imagen ${index + 1}"></button>
            <span class="tag is-light" style="position:absolute; bottom:5px; left:5px; z-index:5;">
              ${fileSizeKB} KB
            </span>
          </div>
          <div class="card-content p-3">
            <div class="field">
              <label class="label is-small">Título <span class="has-text-danger">*</span></label>
              <div class="control">
                <input type="text" 
                       name="imagen_titulo_${index}" 
                       class="input is-small" 
                       placeholder="Ej: Vista frontal del edificio"
                       required
                       maxlength="100"
                       value="${this.escapeHtml(titulo)}"
                       oninput="imageUploadManager.updateImageAlt(${index}, this.value)">
              </div>
            </div>
            
            <div class="field">
              <label class="label is-small">Descripción</label>
              <div class="control">
                <textarea name="imagen_descripcion_${index}" 
                          class="textarea is-small" 
                          placeholder="Descripción opcional de la imagen"
                          maxlength="255"
                          rows="2">${this.escapeHtml(descripcion)}</textarea>
              </div>
            </div>
            
            <div class="field">
              <div class="control">
                <label class="checkbox">
                  <input type="checkbox" 
                         name="imagen_portada_${index}"
                         ${esPortada ? 'checked' : ''}
                         onchange="imageUploadManager.handlePortadaChange(${index}, this)">
                  Usar como portada
                </label>
              </div>
            </div>
            
            <p class="is-size-7 has-text-grey truncate" title="${this.escapeHtml(file.name)}">
              <strong>Archivo:</strong> ${this.escapeHtml(file.name)}
            </p>
          </div>
        </div>
      </div>
    `;
    
    this.previewGrid.insertAdjacentHTML('beforeend', cardHTML);
  }

  /**
   * Maneja el cambio de portada asegurando que solo haya una
   * @param {number} index - Índice de la imagen
   * @param {HTMLInputElement} checkbox - Checkbox que disparó el evento
   */
  handlePortadaChange(index, checkbox) {
    if (checkbox.checked) {
      // Desmarcar todos los demás checkboxes de portada
      const allPortadaCheckboxes = document.querySelectorAll('input[name^="imagen_portada_"]');
      allPortadaCheckboxes.forEach((cb, idx) => {
        if (idx !== index) {
          cb.checked = false;
        }
      });
    }
  }

  /**
   * Elimina una imagen de la selección
   * @param {number} index - Índice del archivo a eliminar
   */
  removeImage(index) {
    this.selectedFiles.splice(index, 1);
    
    if (this.selectedFiles.length === 0) {
      this.reset();
    } else {
      this.updateHiddenInputs();
      this.updateUI();
    }
  }

  /**
   * Actualiza el atributo alt de una imagen cuando se modifica su título
   * @param {number} index - Índice de la imagen
   * @param {string} newTitle - Nuevo título para el alt
   */
  updateImageAlt(index, newTitle) {
    const img = document.getElementById(`preview-image-${index}`);
    if (img) {
      img.alt = newTitle.trim() || `Vista previa de imagen ${index + 1}`;
    }
  }

  /**
   * Resetea el componente a su estado inicial
   */
  reset() {
    this.fileNameDisplay.textContent = 'Ningún archivo seleccionado';
    this.previewContainer.style.display = 'none';
    this.previewGrid.innerHTML = '';
    this.countDisplay.textContent = '0';
    this.sizeDisplay.textContent = '0 KB';
    this.selectedFiles = [];
    this.hiddenInputsContainer.innerHTML = '';
    this.inputElement.value = '';
    
    // Restaurar el atributo name del input original
    this.inputElement.setAttribute('name', 'imagenes');
  }

  /**
   * Escapa HTML para prevenir XSS
   * @param {string} text - Texto a escapar
   * @returns {string}
   */
  escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
  }
}

// Inicializar el gestor cuando el DOM esté listo
let imageUploadManager;

document.addEventListener('DOMContentLoaded', function() {
  const existingImagesCount = parseInt(
    document.querySelector('[data-existing-images-count]')?.dataset.existingImagesCount || '0'
  );
  
  imageUploadManager = new ImageUploadManager({
    existingImagesCount: existingImagesCount
  });
});

/**
 * Función global para manejar el cambio de archivos
 * (llamada desde el atributo onchange del input)
 * @param {HTMLInputElement} input
 */
function handleMultipleImageUpload(input) {
  if (imageUploadManager) {
    imageUploadManager.handleFileSelect(input);
  }
}