
function setupAutocomplete(inputId, suggestionsId, dataList) {
    const input = document.getElementById(inputId);
    const suggestionsBox = document.getElementById(suggestionsId);
    if (!input || !suggestionsBox || !Array.isArray(dataList)) return;

    function showSuggestions(value) {
        suggestionsBox.innerHTML = '';
        let filtered;
        if (value.length === 0) {
            // Mostrar las primeras 5 opciones si no hay texto
            filtered = dataList.slice(0, 5);
        } else {
            filtered = dataList.filter(item => item.toLowerCase().includes(value)).slice(0, 5);
        }
        if (filtered.length === 0) {
            suggestionsBox.style.display = 'none';
            return;
        }
        filtered.forEach(item => {
            const div = document.createElement('div');
            div.className = 'autocomplete-suggestion';
            div.textContent = item;
            div.style.cursor = 'pointer';
            div.onclick = function () {
                input.value = item;
                suggestionsBox.style.display = 'none';
            };
            suggestionsBox.appendChild(div);
        });
        suggestionsBox.style.display = 'block';
    }

    input.addEventListener('input', function () {
        const value = input.value.trim().toLowerCase();
        showSuggestions(value);
    });

    // Mostrar sugerencias al enfocar el input
    input.addEventListener('focus', function () {
        const value = input.value.trim().toLowerCase();
        showSuggestions(value);
    });

    // Ocultar sugerencias al perder foco
    input.addEventListener('blur', function () {
        setTimeout(() => { suggestionsBox.style.display = 'none'; }, 150);
    });
}

document.addEventListener('DOMContentLoaded', function () {
    setupAutocomplete('tags-input', 'tags-suggestions', window.availableTags || []);
    setupAutocomplete('categorias-input', 'categorias-suggestions', window.availableCategorias || []);

    // Validación antes de enviar el formulario
    const form = document.getElementById('filtros-form');
    if (form) {
        form.addEventListener('submit', function (e) {
            const tagsInput = document.getElementById('tags-input');
            const categoriasInput = document.getElementById('categorias-input');
            const tagsList = window.availableTags || [];
            const categoriasList = window.availableCategorias || [];
            let valid = true;
            let msg = '';
            if (tagsInput && tagsInput.value.trim() && !tagsList.includes(tagsInput.value.trim())) {
                valid = false;
                msg += 'El tag ingresado no es válido.\n';
            }
            if (categoriasInput && categoriasInput.value.trim() && !categoriasList.includes(categoriasInput.value.trim())) {
                valid = false;
                msg += 'La categoría ingresada no es válida.';
            }
            if (!valid) {
                alert(msg);
                e.preventDefault();
            }
        });
    }
});
