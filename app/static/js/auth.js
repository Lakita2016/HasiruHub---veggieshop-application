// Auth: show/hide password, basic client-side validation, strength meter
document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.pw-toggle').forEach(btn => {
    btn.addEventListener('click', () => {
      const id = btn.dataset.target;
      const input = document.getElementById(id);
      if (!input) return;
      const showing = input.type === 'text';
      input.type = showing ? 'password' : 'text';
      btn.querySelector('i').className = showing ? 'fa fa-eye' : 'fa fa-eye-slash';
    });
  });

  const pw = document.getElementById('password');
  const bar = document.getElementById('pwBar');
  if (pw && bar) {
    pw.addEventListener('input', () => {
      const score = strength(pw.value);
      const pct = (score / 4) * 100;
      bar.style.width = pct + '%';
      bar.style.background = ['#ef4444', '#f97316', '#facc15', '#84cc16', '#16a34a'][score];
    });
  }

  const form = document.getElementById('registerForm');
  form?.addEventListener('submit', (e) => {
    const p = form.password.value, c = form.confirm_password.value;
    if (p !== c) {
      e.preventDefault();
      window.toast('Passwords do not match.', 'danger');
    }
  });

  function strength(pw) {
    let s = 0;
    if (pw.length >= 8) s++;
    if (/[A-Z]/.test(pw)) s++;
    if (/[a-z]/.test(pw)) s++;
    if (/\d/.test(pw)) s++;
    if (/[^A-Za-z0-9]/.test(pw)) s = Math.min(4, s + 1);
    return Math.min(4, s);
  }
});
