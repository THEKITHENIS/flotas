/**
 * Main JavaScript - Funcionalidad común
 */

// Función para mostrar mensajes al usuario
function showMessage(message, type = 'info') {
    const modal = document.getElementById('modal-message');
    const modalBody = document.getElementById('modal-body');

    const icons = {
        'success': 'fa-check-circle',
        'error': 'fa-times-circle',
        'warning': 'fa-exclamation-triangle',
        'info': 'fa-info-circle'
    };

    const colors = {
        'success': '#10b981',
        'error': '#ef4444',
        'warning': '#f59e0b',
        'info': '#3b82f6'
    };

    modalBody.innerHTML = `
        <div style="text-align: center; padding: 2rem;">
            <i class="fas ${icons[type]}" style="font-size: 3rem; color: ${colors[type]}; margin-bottom: 1rem;"></i>
            <p style="font-size: 1.1rem;">${message}</p>
        </div>
    `;

    modal.style.display = 'flex';

    // Auto-cerrar después de 3 segundos
    setTimeout(() => {
        modal.style.display = 'none';
    }, 3000);
}

// Cerrar modal al hacer clic en la X o fuera del modal
document.addEventListener('DOMContentLoaded', function() {
    const modal = document.getElementById('modal-message');
    const closeBtn = modal?.querySelector('.modal-close');

    if (closeBtn) {
        closeBtn.onclick = function() {
            modal.style.display = 'none';
        };
    }

    if (modal) {
        window.onclick = function(event) {
            if (event.target === modal) {
                modal.style.display = 'none';
            }
        };
    }
});

// Toggle sidebar en móvil
const sidebarToggle = document.getElementById('sidebar-toggle');
const sidebar = document.querySelector('.sidebar');

if (sidebarToggle && sidebar) {
    sidebarToggle.addEventListener('click', function() {
        sidebar.classList.toggle('show');
    });
}

// Formatear números
function formatNumber(num, decimals = 0) {
    if (num === null || num === undefined) return '-';
    return new Intl.NumberFormat('es-ES', {
        minimumFractionDigits: decimals,
        maximumFractionDigits: decimals
    }).format(num);
}

// Formatear fecha
function formatDate(dateString) {
    if (!dateString) return '-';
    const date = new Date(dateString);
    return date.toLocaleDateString('es-ES', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    });
}

// Formatear fecha y hora
function formatDateTime(dateString) {
    if (!dateString) return '-';
    const date = new Date(dateString);
    return date.toLocaleString('es-ES', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit'
    });
}

// Debounce para búsquedas
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Validar formulario
function validateForm(formId) {
    const form = document.getElementById(formId);
    if (!form) return false;

    const inputs = form.querySelectorAll('input[required], select[required], textarea[required]');
    let isValid = true;

    inputs.forEach(input => {
        if (!input.value.trim()) {
            input.style.borderColor = '#ef4444';
            isValid = false;
        } else {
            input.style.borderColor = '#e5e7eb';
        }
    });

    return isValid;
}

// Copiar al portapapeles
function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(() => {
        showMessage('Copiado al portapapeles', 'success');
    }).catch(() => {
        showMessage('Error al copiar', 'error');
    });
}

// Descargar JSON
function downloadJSON(data, filename) {
    const json = JSON.stringify(data, null, 2);
    const blob = new Blob([json], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    link.click();
    URL.revokeObjectURL(url);
}

// Configuración global de DataTables
if (typeof $.fn.dataTable !== 'undefined') {
    $.extend(true, $.fn.dataTable.defaults, {
        language: {
            url: '//cdn.datatables.net/plug-ins/1.13.6/i18n/es-ES.json'
        },
        pageLength: 25,
        responsive: true,
        dom: '<"top"lf>rt<"bottom"ip><"clear">'
    });
}

// Manejo de errores global
window.addEventListener('unhandledrejection', function(event) {
    console.error('Unhandled promise rejection:', event.reason);
    showMessage('Ha ocurrido un error inesperado', 'error');
});

// Prevenir envío múltiple de formularios
document.addEventListener('submit', function(e) {
    const btn = e.target.querySelector('button[type="submit"]');
    if (btn && !btn.disabled) {
        btn.disabled = true;
        btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Procesando...';

        setTimeout(() => {
            btn.disabled = false;
            const originalText = btn.getAttribute('data-original-text') || 'Guardar';
            btn.innerHTML = originalText;
        }, 3000);
    }
});

// Cargar estado de la aplicación
async function checkAppStatus() {
    try {
        const response = await fetch('/api/info');
        const result = await response.json();
        console.log('App info:', result);
    } catch (error) {
        console.error('Error checking app status:', error);
    }
}

// Inicializar
document.addEventListener('DOMContentLoaded', function() {
    checkAppStatus();

    // Añadir clase a enlaces externos
    document.querySelectorAll('a[href^="http"]').forEach(link => {
        link.setAttribute('target', '_blank');
        link.setAttribute('rel', 'noopener noreferrer');
    });
});

// Exportar funciones globales
window.showMessage = showMessage;
window.formatNumber = formatNumber;
window.formatDate = formatDate;
window.formatDateTime = formatDateTime;
window.debounce = debounce;
window.validateForm = validateForm;
window.copyToClipboard = copyToClipboard;
window.downloadJSON = downloadJSON;
