// Admin dashboard charts
document.addEventListener('DOMContentLoaded', async () => {
  const palette = {
    green: '#16a34a',
    orange: '#f97316',
    yellow: '#facc15',
    blue: '#3b82f6',
    pink: '#ec4899',
    purple: '#8b5cf6',
  };

  const isDark = () => document.documentElement.getAttribute('data-theme') === 'dark';
  const textColor = () => isDark() ? '#cbd5e1' : '#475569';

  const salesEl = document.getElementById('salesChart');
  if (salesEl) {
    try {
      const res = await fetch('/admin/analytics/sales-data');
      const data = await res.json();
      new Chart(salesEl, {
        type: 'line',
        data: {
          labels: data.labels.map(d => new Date(d).toLocaleDateString('en-IN', { day: 'numeric', month: 'short' })),
          datasets: [
            {
              label: 'Revenue (₹)',
              data: data.revenue,
              borderColor: palette.green,
              backgroundColor: (ctx) => {
                const chart = ctx.chart;
                const { ctx: c, chartArea } = chart;
                if (!chartArea) return 'rgba(22,163,74,.2)';
                const g = c.createLinearGradient(0, chartArea.top, 0, chartArea.bottom);
                g.addColorStop(0, 'rgba(22,163,74,.45)');
                g.addColorStop(1, 'rgba(22,163,74,0)');
                return g;
              },
              fill: true,
              tension: .35,
              borderWidth: 3,
              pointRadius: 4,
              pointBackgroundColor: '#fff',
              pointBorderColor: palette.green,
              pointBorderWidth: 2,
            },
            {
              label: 'Orders',
              data: data.orders,
              borderColor: palette.orange,
              borderDash: [6, 4],
              fill: false,
              tension: .35,
              borderWidth: 2,
              pointRadius: 3,
              yAxisID: 'y1',
            },
          ],
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          interaction: { mode: 'index', intersect: false },
          plugins: { legend: { labels: { color: textColor() } } },
          scales: {
            x: { ticks: { color: textColor() }, grid: { display: false } },
            y: { ticks: { color: textColor() }, grid: { color: 'rgba(148,163,184,.15)' } },
            y1: { position: 'right', ticks: { color: textColor() }, grid: { display: false } },
          },
        },
      });
    } catch (e) { console.warn('sales chart failed', e); }
  }

  const topEl = document.getElementById('topChart');
  if (topEl) {
    try {
      const res = await fetch('/admin/analytics/top-products');
      const data = await res.json();
      new Chart(topEl, {
        type: 'doughnut',
        data: {
          labels: data.labels,
          datasets: [{
            data: data.values,
            backgroundColor: [
              palette.green, palette.orange, palette.yellow,
              palette.blue, palette.pink, palette.purple,
              '#10b981', '#ef4444',
            ],
            borderWidth: 0,
          }],
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: { legend: { position: 'bottom', labels: { color: textColor(), padding: 10, boxWidth: 12 } } },
          cutout: '60%',
        },
      });
    } catch (e) { console.warn('top chart failed', e); }
  }
});
