// Generic UI behaviors used across every page
document.addEventListener('DOMContentLoaded', () => {
  // Hide page loader
  const loader = document.getElementById('pageLoader');
  if (loader) {
    setTimeout(() => loader.classList.add('hide'), 250);
  }

  // Dismiss flash messages
  document.querySelectorAll('.flash-close').forEach(btn => {
    btn.addEventListener('click', () => btn.closest('.flash').remove());
  });
  setTimeout(() => {
    document.querySelectorAll('.flash').forEach(f => {
      f.style.transition = 'opacity .4s, transform .4s';
      f.style.opacity = '0';
      f.style.transform = 'translateY(-10px)';
      setTimeout(() => f.remove(), 400);
    });
  }, 6000);

  // Admin sidebar toggle (mobile)
  const sideBtn = document.getElementById('sideToggle');
  if (sideBtn) {
    sideBtn.addEventListener('click', () => {
      document.querySelector('.admin-sidebar').classList.toggle('open');
    });
  }

  // Navbar instant search suggestions
  const navInput = document.getElementById('navSearch');
  const suggest = document.getElementById('searchSuggest');
  if (navInput && suggest) {
    let timer;
    navInput.addEventListener('input', () => {
      clearTimeout(timer);
      const q = navInput.value.trim();
      if (!q) { suggest.classList.remove('open'); return; }
      timer = setTimeout(async () => {
        try {
          const res = await fetch(`/api/search?q=${encodeURIComponent(q)}`);
          const data = await res.json();
          if (!data.results.length) {
            suggest.innerHTML = `<a class="muted small" style="padding:14px">No matches for "${q}"</a>`;
          } else {
            suggest.innerHTML = data.results.map(r => `
              <a href="/product/${r.slug}">
                <img src="${r.image || 'https://placehold.co/40x40'}" alt="">
                <div>
                  <strong>${r.name}</strong>
                  <div class="muted small">${r.stock > 0 ? r.stock.toFixed(0) + ' kg in stock' : 'Out of stock'}</div>
                </div>
                <span class="ss-price">₹${r.price.toFixed(0)}/kg</span>
              </a>`).join('');
          }
          suggest.classList.add('open');
        } catch (e) { /* network */ }
      }, 220);
    });
    document.addEventListener('click', e => {
      if (!suggest.contains(e.target) && e.target !== navInput) suggest.classList.remove('open');
    });
  }
});

// Global helpers
window.toast = function (msg, type = 'info') {
  const stack = document.querySelector('.flash-stack') || (() => {
    const d = document.createElement('div');
    d.className = 'flash-stack';
    document.querySelector('main.page')?.prepend(d);
    return d;
  })();
  const el = document.createElement('div');
  el.className = `flash flash-${type}`;
  el.innerHTML = `<i class="fa fa-circle-info"></i><span>${msg}</span><button class="flash-close">&times;</button>`;
  el.querySelector('.flash-close').addEventListener('click', () => el.remove());
  stack.appendChild(el);
  setTimeout(() => { el.style.opacity = '0'; setTimeout(() => el.remove(), 400); }, 4000);
};

window.updateCartBadge = function (count) {
  const badge = document.getElementById('cartBadge');
  if (badge) badge.textContent = count;
};
