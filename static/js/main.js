// LibraFlow main.js

document.addEventListener('DOMContentLoaded', function () {
  // Show flash messages with animation
  var flashes = document.querySelectorAll('.flash');
  flashes.forEach(function (el) {
    requestAnimationFrame(function () {
      el.classList.add('show');
    });
  });

  // Flash dismiss buttons
  function dismiss(el) {
    el.style.opacity = '0';
    el.style.transform = 'translateY(-8px)';
    setTimeout(function () {
      el.remove();
    }, 250);
  }

  document.querySelectorAll('.flash-close').forEach(function (btn) {
    btn.addEventListener('click', function () {
      dismiss(btn.closest('.flash'));
    });
  });

  // Auto-dismiss success/info flashes after 4.5s
  setTimeout(function () {
    document.querySelectorAll('.flash').forEach(function (el) {
      if (el.classList.contains('alert-success') || el.classList.contains('alert-info')) {
        dismiss(el);
      }
    });
  }, 4500);

  // Mobile sidebar toggle
  var toggle = document.getElementById('menu-toggle');
  var sidebar = document.getElementById('sidebar');
  var overlay = document.getElementById('sidebar-overlay');

  function openSidebar() {
    if (sidebar) sidebar.classList.remove('-translate-x-full');
    if (overlay) overlay.classList.remove('hidden');
    document.body.style.overflow = 'hidden';
  }
  function closeSidebar() {
    if (sidebar) sidebar.classList.add('-translate-x-full');
    if (overlay) overlay.classList.add('hidden');
    document.body.style.overflow = '';
  }

  if (toggle) toggle.addEventListener('click', openSidebar);
  if (overlay) overlay.addEventListener('click', closeSidebar);
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') closeSidebar();
  });

  // Password show/hide toggle (used on login + any password field)
  document.querySelectorAll('[data-password-toggle]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var target = document.getElementById(btn.dataset.passwordToggle);
      var show = btn.querySelector('[data-icon-show]');
      var hide = btn.querySelector('[data-icon-hide]');
      if (target && target.type === 'password') {
        target.type = 'text';
        if (show) show.classList.remove('hidden');
        if (hide) hide.classList.add('hidden');
      } else if (target) {
        target.type = 'password';
        if (show) show.classList.add('hidden');
        if (hide) hide.classList.remove('hidden');
      }
    });
  });

  // Delete confirmation forms
  document.querySelectorAll('form[data-confirm]').forEach(function (form) {
    form.addEventListener('submit', function (e) {
      if (!window.confirm(form.dataset.confirm)) {
        e.preventDefault();
      }
    });
  });
});