// Cart page interactions: live qty updates and totals
document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.cart-row .qty-stepper').forEach(stepper => {
    const input = stepper.querySelector('.qty-input');
    const dec = stepper.querySelector('.q-dec');
    const inc = stepper.querySelector('.q-inc');
    const itemId = stepper.dataset.itemId;
    const row = stepper.closest('.cart-row');
    const step = parseFloat(input.step || 0.25);
    const min = parseFloat(input.min || 0.25);
    const max = parseFloat(input.max || 50);

    let timer;
    function commit() {
      clearTimeout(timer);
      timer = setTimeout(async () => {
        let val = parseFloat(input.value);
        if (isNaN(val) || val < min) val = min;
        if (val > max) val = max;
        input.value = +val.toFixed(2);
        try {
          const res = await fetch('/cart/update', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ item_id: itemId, quantity: val })
          });
          const data = await res.json();
          if (data.ok) {
            row.querySelector('.line-total').textContent = `₹${data.line_total.toFixed(2)}`;
            document.getElementById('sumSubtotal').textContent = `₹${data.subtotal.toFixed(2)}`;
            document.getElementById('sumDelivery').textContent = data.delivery === 0 ? 'FREE' : `₹${data.delivery.toFixed(2)}`;
            document.getElementById('sumGrand').textContent = `₹${data.grand.toFixed(2)}`;
          }
        } catch { /* ignore */ }
      }, 300);
    }

    dec.addEventListener('click', () => {
      input.value = +Math.max(min, parseFloat(input.value) - step).toFixed(2);
      commit();
    });
    inc.addEventListener('click', () => {
      input.value = +Math.min(max, parseFloat(input.value) + step).toFixed(2);
      commit();
    });
    input.addEventListener('change', commit);
  });
});
