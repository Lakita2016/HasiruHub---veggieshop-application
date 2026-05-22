// Dark / light mode toggle with persistence
(function () {
  const KEY = 'veggie-theme';
  const root = document.documentElement;
  const saved = localStorage.getItem(KEY) ||
    (window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
  root.setAttribute('data-theme', saved);

  function apply(theme) {
    root.setAttribute('data-theme', theme);
    localStorage.setItem(KEY, theme);
    document.querySelectorAll('.theme-toggle i').forEach(i => {
      i.className = theme === 'dark' ? 'fa fa-sun' : 'fa fa-moon';
    });
  }

  document.addEventListener('DOMContentLoaded', () => {
    apply(saved);
    document.querySelectorAll('.theme-toggle').forEach(btn => {
      btn.addEventListener('click', () => {
        const cur = root.getAttribute('data-theme');
        apply(cur === 'dark' ? 'light' : 'dark');
      });
    });
  });
})();
