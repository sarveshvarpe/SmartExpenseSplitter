// Global App State & Utilities
const token = localStorage.getItem('token');
const userStr = localStorage.getItem('user');
let currentUser = userStr ? JSON.parse(userStr) : null;

// UI Helpers
const ui = {
    showLoader: () => {
        const loader = document.getElementById('global-loader');
        if (loader) loader.classList.add('show');
    },
    hideLoader: () => {
        const loader = document.getElementById('global-loader');
        if (loader) loader.classList.remove('show');
    },
    showToast: (title, message, type = 'success') => {
        const toastEl = document.getElementById('liveToast');
        if (!toastEl) return alert(message);

        const toast = new bootstrap.Toast(toastEl);
        document.getElementById('toast-title').textContent = title;
        document.getElementById('toast-body').textContent = message;

        const icon = document.getElementById('toast-icon');
        icon.className = 'fas me-2 ';

        const header = toastEl.querySelector('.toast-header');
        header.className = 'toast-header text-white ';

        if (type === 'success') {
            header.classList.add('bg-success');
            icon.classList.add('fa-check-circle');
        } else if (type === 'error' || type === 'danger') {
            header.classList.add('bg-danger');
            icon.classList.add('fa-exclamation-circle');
        } else if (type === 'info') {
            header.classList.add('bg-primary');
            icon.classList.add('fa-info-circle');
        } else {
            header.classList.add('bg-secondary');
        }

        toast.show();
    }
};

// API Wrapper
async function apiFetch(url, options = {}, silent = false) {
    if (!silent) ui.showLoader();

    if (!options.headers) options.headers = {};
    if (token) options.headers['Authorization'] = `Bearer ${token}`;

    // Auto attach content type JSON if not FormData
    if (!(options.body instanceof FormData)) {
        options.headers['Content-Type'] = 'application/json';
    }

    try {
        const response = await fetch(url, options);
        const data = await response.json();

        if (!response.ok) {
            if (response.status === 401 && !url.includes('/login')) {
                localStorage.removeItem('token');
                window.location.href = '/login';
            }
            throw new Error(data.message || 'API request failed');
        }

        if (!silent) ui.hideLoader();
        return data;
    } catch (error) {
        if (!silent) ui.hideLoader();
        console.error('API Error:', error);
        throw error;
    }
}

// Initialization and Auth Routing
document.addEventListener('DOMContentLoaded', () => {
    const publicPages = ['/login', '/signup', '/'];
    const currentPath = window.location.pathname;

    // Handle unauthenticated state
    if (!token && !publicPages.includes(currentPath)) {
        window.location.href = '/login';
    }

    // Handle authenticated state jumping off public pages
    if (token && (currentPath === '/login' || currentPath === '/signup' || currentPath === '/')) {
        window.location.href = '/dashboard';
    }

    // Setup Navigation Active States
    document.querySelectorAll('.nav-link').forEach(link => {
        if (link.getAttribute('href') === currentPath) {
            link.classList.add('active');
        }
    });

    // Logout
    const logoutBtn = document.getElementById('logout-btn');
    if (logoutBtn) {
        logoutBtn.addEventListener('click', (e) => {
            e.preventDefault();
            localStorage.removeItem('token');
            localStorage.removeItem('user');
            window.location.href = '/login';
        });
    }
});

// Format Indian Currency Helper
function formatCurrency(amount) {
    return new Intl.NumberFormat('en-IN', {
        style: 'currency',
        currency: 'INR',
        minimumFractionDigits: 0
    }).format(amount);
}
