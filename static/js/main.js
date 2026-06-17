/* ============================================================
   WorkTracker — Main JavaScript
   ============================================================ */

// ─── Sidebar Toggle (Mobile & Desktop) ───────────────────────────────
function toggleSidebar() {
  if (window.innerWidth <= 768) {
    const sidebar = document.getElementById('sidebar');
    const overlay = document.getElementById('sidebarOverlay');
    const isOpen = sidebar.classList.contains('open');
    if (isOpen) {
      sidebar.classList.remove('open');
      overlay.style.display = 'none';
    } else {
      sidebar.classList.add('open');
      overlay.style.display = 'block';
    }
  } else {
    document.body.classList.toggle('sidebar-collapsed');
    localStorage.setItem('sidebarCollapsed', document.body.classList.contains('sidebar-collapsed'));
  }
}

// ─── Theme Toggle ──────────────────────────────────────────────────
function toggleTheme() {
  document.body.classList.toggle('light-theme');
  const isLight = document.body.classList.contains('light-theme');
  localStorage.setItem('lightTheme', isLight);
  const themeIcon = document.getElementById('themeIcon');
  if (themeIcon) {
    themeIcon.className = isLight ? 'bi bi-moon-fill' : 'bi bi-sun-fill';
  }
}

// Initialize Theme and Sidebar from LocalStorage
document.addEventListener('DOMContentLoaded', function() {
  if (localStorage.getItem('lightTheme') === 'true') {
    document.body.classList.add('light-theme');
    const themeIcon = document.getElementById('themeIcon');
    if (themeIcon) themeIcon.className = 'bi bi-moon-fill';
  }
  if (localStorage.getItem('sidebarCollapsed') === 'true' && window.innerWidth > 768) {
    document.body.classList.add('sidebar-collapsed');
  }

});

// ─── Update User Status ────────────────────────────────────
function updateStatus(newStatus) {
  fetch('/accounts/update-status/', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'X-CSRFToken': getCookie('csrftoken')
    },
    body: JSON.stringify({ status: newStatus })
  })
  .then(response => response.json())
  .then(data => {
    if (data.status === 'success') {
      const indicator = document.getElementById('statusIndicator');
      const text = document.getElementById('statusText');
      if (indicator && text) {
        text.textContent = newStatus;
        if (newStatus === 'online') indicator.style.background = 'var(--green-500)';
        else if (newStatus === 'break') indicator.style.background = 'var(--yellow-500)';
        else indicator.style.background = 'var(--navy-400)';
      }
      document.getElementById('statusDropdown').classList.remove('show');
    } else {
      alert(data.message || 'Error updating status');
    }
  });
}

function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

// Close dropdown if clicked outside
window.addEventListener('click', function(e) {
  if (!e.target.closest('.topbar-btn[title="Set Status"]') && !e.target.closest('#statusDropdown')) {
    const dropdown = document.getElementById('statusDropdown');
    if (dropdown && dropdown.classList.contains('show')) dropdown.classList.remove('show');
  }
  if (!e.target.closest('.topbar-btn[title="Notifications"]') && !e.target.closest('#notifDropdown')) {
    const notifDropdown = document.getElementById('notifDropdown');
    if (notifDropdown && notifDropdown.style.display === 'block') notifDropdown.style.display = 'none';
  }
});

// ─── Notification Dropdown ─────────────────────────────────
function toggleNotifications() {
  const dropdown = document.getElementById('notifDropdown');
  if (dropdown.style.display === 'block') {
    dropdown.style.display = 'none';
    return;
  }
  dropdown.style.display = 'block';
  
  fetch('/notifications/api/latest/')
    .then(res => res.json())
    .then(data => {
      const list = document.getElementById('notifList');
      if (data.status === 'success') {
        if (data.notifications.length === 0) {
          list.innerHTML = '<div style="text-align:center; padding:20px; font-size:12px; color:var(--navy-500);">No new notifications</div>';
        } else {
          list.innerHTML = data.notifications.map(n => `
            <div style="padding:10px; border-radius:6px; margin-bottom:4px; background:rgba(255,255,255,0.02); cursor:pointer;" onclick="markRead(${n.id}, '${n.link}')" onmouseover="this.style.background='rgba(255,255,255,0.05)'" onmouseout="this.style.background='rgba(255,255,255,0.02)'">
              <div style="font-weight:600; font-size:13px; margin-bottom:2px;">${n.title}</div>
              <div style="font-size:11px; color:var(--navy-400); margin-bottom:4px;">${n.message}</div>
              <div style="font-size:10px; color:var(--navy-500);">${n.time}</div>
            </div>
          `).join('');
        }
        const badge = document.getElementById('notifBadge');
        if (badge) {
          if (data.count > 0) {
            badge.textContent = data.count;
            badge.style.display = 'flex';
          } else {
            badge.style.display = 'none';
          }
        }
      }
    });
}

function markRead(id, link) {
  fetch(`/notifications/api/mark-read/${id}/`, {
    method: 'POST',
    headers: {
      'X-CSRFToken': getCookie('csrftoken')
    }
  }).then(() => {
    if (link && link !== 'null') window.location.href = link;
  });
}

// ─── Modal ─────────────────────────────────────────────────
function closeModal() {
  document.getElementById('empModal').classList.remove('active');
}

document.getElementById('empModal').addEventListener('click', function(e) {
  if (e.target === this) closeModal();
});

document.addEventListener('keydown', function(e) {
  if (e.key === 'Escape') closeModal();
});

// ─── Auto-dismiss alerts ───────────────────────────────────
setTimeout(function() {
  const alerts = document.getElementById('alertMessages');
  if (alerts) {
    alerts.style.transition = 'opacity 0.5s ease';
    alerts.style.opacity = '0';
    setTimeout(() => alerts && alerts.remove(), 500);
  }
}, 5000);

// ─── Active sidebar link highlighting ─────────────────────
document.addEventListener('DOMContentLoaded', function() {
  const path = window.location.pathname;
  document.querySelectorAll('.sidebar-link').forEach(link => {
    if (link.getAttribute('href') === path) {
      link.classList.add('active');
    }
  });

  // Animate stat values
  document.querySelectorAll('.stat-value').forEach(el => {
    const target = parseInt(el.textContent);
    if (!isNaN(target) && target > 0) {
      let current = 0;
      const step = Math.max(1, Math.floor(target / 30));
      const timer = setInterval(() => {
        current = Math.min(current + step, target);
        el.textContent = current;
        if (current >= target) clearInterval(timer);
      }, 30);
    }
  });
});

// ─── Confirm delete actions ────────────────────────────────
document.querySelectorAll('[data-confirm]').forEach(el => {
  el.addEventListener('click', function(e) {
    if (!confirm(this.dataset.confirm)) e.preventDefault();
  });
});

// ─── Form loading state ────────────────────────────────────
document.querySelectorAll('form').forEach(form => {
  form.addEventListener('submit', function() {
    const btn = this.querySelector('button[type="submit"]');
    if (btn && !btn.dataset.noLoad) {
      btn.disabled = true;
      const original = btn.innerHTML;
      btn.innerHTML = '<i class="bi bi-hourglass-split"></i> Saving…';
      // Re-enable after 10s as fallback
      setTimeout(() => {
        btn.disabled = false;
        btn.innerHTML = original;
      }, 10000);
    }
  });
});
