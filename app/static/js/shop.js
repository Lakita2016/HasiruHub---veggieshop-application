// Shop dashboard + product card interactions
document.addEventListener('DOMContentLoaded', () => {
  // Qty steppers on product cards / detail
  document.querySelectorAll('.qty-stepper').forEach(stepper => {
    const input = stepper.querySelector('.qty-input');
    const dec = stepper.querySelector('.q-dec');
    const inc = stepper.querySelector('.q-inc');
    const step = parseFloat(input.step || 0.5);
    const min = parseFloat(input.min || 0.5);
    const max = parseFloat(input.max || 50);

    dec?.addEventListener('click', () => {
      const v = Math.max(min, (parseFloat(input.value) || 0) - step);
      input.value = +v.toFixed(2);
    });
    inc?.addEventListener('click', () => {
      const v = Math.min(max, (parseFloat(input.value) || 0) + step);
      input.value = +v.toFixed(2);
    });
  });

  // Add to cart
  document.querySelectorAll('.btn-cart').forEach(btn => {
    btn.addEventListener('click', async () => {
      const card = btn.closest('.product-card, .product-detail, .pd-body');
      const productId = btn.dataset.productId;
      const qtyInput = card?.querySelector('.qty-input');
      const qty = qtyInput ? parseFloat(qtyInput.value) : 1;

      btn.disabled = true;
      const original = btn.innerHTML;
      btn.innerHTML = '<i class="fa fa-spinner fa-spin"></i>';

      try {
        const res = await fetch('/cart/add', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', 'X-Requested-With': 'fetch' },
          body: JSON.stringify({ product_id: productId, quantity: qty }),
        });
        const data = await res.json();
        if (data.ok) {
          window.toast(data.message, 'success');
          window.updateCartBadge(data.cart_count);
          btn.innerHTML = '<i class="fa fa-check"></i>';
          setTimeout(() => { btn.innerHTML = original; btn.disabled = false; }, 900);
        } else {
          window.toast(data.message || 'Error', 'danger');
          btn.innerHTML = original; btn.disabled = false;
        }
      } catch (e) {
        window.toast('Network error', 'danger');
        btn.innerHTML = original; btn.disabled = false;
      }
    });
  });

  // Buy now: add + redirect to checkout
  document.querySelectorAll('.btn-buy').forEach(btn => {
    btn.addEventListener('click', async () => {
      const card = btn.closest('.product-card, .product-detail, .pd-body');
      const productId = btn.dataset.productId;
      const qtyInput = card?.querySelector('.qty-input');
      const qty = qtyInput ? parseFloat(qtyInput.value) : 1;
      btn.disabled = true;
      btn.innerHTML = '<i class="fa fa-spinner fa-spin"></i>';
      try {
        const res = await fetch('/cart/add', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', 'X-Requested-With': 'fetch' },
          body: JSON.stringify({ product_id: productId, quantity: qty }),
        });
        const data = await res.json();
        if (data.ok) {
          window.location = '/checkout';
        } else {
          window.toast(data.message || 'Error', 'danger');
          btn.disabled = false;
          btn.innerHTML = 'Buy now <i class="fa fa-bolt"></i>';
        }
      } catch {
        btn.disabled = false;
        btn.innerHTML = 'Buy now <i class="fa fa-bolt"></i>';
      }
    });
  });

  // Sort dropdown -> reload with sort param
  const sortSel = document.getElementById('sortSelect');
  if (sortSel) {
    sortSel.addEventListener('change', () => {
      const url = new URL(window.location.href);
      url.searchParams.set('sort', sortSel.value);
      window.location = url.toString();
    });
  }
});
