// ==================== LAYOUT SWITCHER ====================

/**
 * Switch between navbar and sidebar layout
 */
async function switchLayout(layoutType) {
    try {
        const response = await fetch('/user/api/switch-layout', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ layout_type: layoutType })
        });
        
        const data = await response.json();
        
        if (data.success) {
            // Reload page to apply new layout
            window.location.reload();
        } else {
            alert('Không thể chuyển đổi giao diện: ' + data.message);
        }
    } catch (error) {
        console.error('Error switching layout:', error);
        alert('Đã xảy ra lỗi khi chuyển đổi giao diện');
    }
}

/**
 * Toggle sidebar collapse/expand
 */
async function toggleSidebar() {
    const sidebar = document.getElementById('sidebar');
    const body = document.body;
    
    body.classList.toggle('sidebar-collapsed');
    
    // Save preference to backend
    try {
        await fetch('/user/api/toggle-sidebar', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            }
        });
    } catch (error) {
        console.error('Error toggling sidebar:', error);
    }
}

/**
 * Toggle theme between light and dark
 */
async function toggleTheme() {
    const html = document.documentElement;
    const currentTheme = html.getAttribute('data-bs-theme') || 'light';
    const newTheme = currentTheme === 'light' ? 'dark' : 'light';
    
    html.setAttribute('data-bs-theme', newTheme);
    
    // Update icon
    const themeIcon = document.getElementById('themeIcon');
    if (themeIcon) {
        themeIcon.className = newTheme === 'light' ? 'bi bi-moon-stars' : 'bi bi-sun';
    }
    
    // Save preference to backend
    try {
        await fetch('/user/api/switch-theme', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ theme: newTheme })
        });
    } catch (error) {
        console.error('Error switching theme:', error);
    }
}

/**
 * Initialize theme icon on page load
 */
document.addEventListener('DOMContentLoaded', function() {
    const html = document.documentElement;
    const currentTheme = html.getAttribute('data-bs-theme') || 'light';
    const themeIcon = document.getElementById('themeIcon');
    
    if (themeIcon) {
        themeIcon.className = currentTheme === 'light' ? 'bi bi-moon-stars' : 'bi bi-sun';
    }
    
    // Auto-hide sidebar on mobile
    if (window.innerWidth < 992) {
        const sidebar = document.getElementById('sidebar');
        if (sidebar) {
            sidebar.classList.remove('show');
        }
    }
});

/**
 * Show/hide sidebar on mobile
 */
function toggleMobileSidebar() {
    const sidebar = document.getElementById('sidebar');
    if (sidebar) {
        sidebar.classList.toggle('show');
    }
}

// Close sidebar when clicking outside on mobile
document.addEventListener('click', function(event) {
    if (window.innerWidth < 992) {
        const sidebar = document.getElementById('sidebar');
        const toggleBtn = event.target.closest('.sidebar-toggle');
        
        if (sidebar && !sidebar.contains(event.target) && !toggleBtn) {
            sidebar.classList.remove('show');
        }
    }
});
