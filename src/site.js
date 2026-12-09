// Site-wide behavior: mobile menu. Scheduling/email integrations come later.
(() => {
  const btn = document.querySelector('.s-menu-btn');
  const drawer = document.getElementById('site-drawer');
  if (btn && drawer) {
    btn.addEventListener('click', () => {
      const open = btn.getAttribute('aria-expanded') === 'true';
      btn.setAttribute('aria-expanded', String(!open));
      btn.textContent = open ? 'Menu' : 'Close';
      drawer.hidden = open;
    });
  }
  document.querySelectorAll('[data-year]').forEach(el => { el.textContent = new Date().getFullYear(); });
})();
