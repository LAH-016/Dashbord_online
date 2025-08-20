window.addEventListener('load', () => {
  // --- Inventory Dashboard Chart & Alert Logic ---
  const skus       = window.skus || [];
  const ctx        = document.getElementById('barChart').getContext('2d');
  const alertIcon  = document.getElementById('alert-icon');
  const alertModal = document.getElementById('alertModal');
  const closeModal = document.getElementById('closeModal');
  const alertText  = document.getElementById('alertText');

  if (window._barChart) window._barChart.destroy();

  const labels     = skus.map(s => s.code);
  const dataValues = skus.map(s => s.quantity);
  const thresholds = skus.map(s => s.threshold);
  const barColors  = dataValues.map((qty, i) =>
    qty < thresholds[i] ? 'red' : 'steelblue'
  );

  window._barChart = new Chart(ctx, {
    type: 'bar',
    data: {
      labels: labels,
      datasets: [{
        label: 'Quantity',
        data: dataValues,
        backgroundColor: barColors
      }]
    },
    options: {
      indexAxis: 'y',
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        x: { beginAtZero: true },
        y: { ticks: { autoSkip: false } }
      },
      plugins: {
        legend: {
          labels: {
            generateLabels: chart => [{
              text: chart.data.datasets[0].label,
              fillStyle: 'steelblue',
              strokeStyle: 'steelblue',
              hidden: false,
              datasetIndex: 0
            }]
          }
        }
      }
    }
  });

  const lows = skus.filter(s => s.quantity < s.threshold);
  alertIcon.style.display = lows.length > 0 ? 'inline' : 'none';

  alertIcon.addEventListener('click', () => {
    if (!lows.length) return;
    alertText.innerHTML = '';
    const ul = document.createElement('ul');
    lows.forEach(s => {
      const li = document.createElement('li');
      li.textContent = `${s.code} is at ${s.quantity}, below threshold ${s.threshold}`;
      ul.appendChild(li);
    });
    alertText.appendChild(ul);

    // Ensure the “Go to Kanban” link is visible when showing stock alerts:
    const goLink = document.querySelector('#alertModal .modal-content a');
    goLink.style.display = 'inline';

    alertModal.style.display = 'block';
  });

  closeModal.addEventListener('click', () => {
    alertModal.style.display = 'none';
  });

  window.addEventListener('click', e => {
    if (e.target === alertModal) {
      alertModal.style.display = 'none';
    }
  });

  // --- Lead Time Combo Chart (PT bars + WT line) ---
  const vsm    = window.vsm || [];
  const ltCtx  = document.getElementById('leadTimeChart').getContext('2d');

  if (window._ltChart) window._ltChart.destroy();

  const steps    = vsm.map(s => s.name);
  const ptValues = vsm.map(s => s.PT);
  const wtValues = vsm.map(s => s.WT);

  window._ltChart = new Chart(ltCtx, {
    data: {
      labels: steps,
      datasets: [
        {
          type: 'bar',
          label: 'PT (h)',
          data: ptValues,
          backgroundColor: 'steelblue',
          yAxisID: 'y'
        },
        {
          type: 'line',
          label: 'WT (h)',
          data: wtValues,
          borderColor: 'crimson',
          fill: false,
          tension: 0.3,
          yAxisID: 'y'
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        x: {
          title: { display: true, text: 'Process Step' }
        },
        y: {
          title: { display: true, text: 'Time (hours)' },
          beginAtZero: true
        }
      },
      plugins: {
        legend: { position: 'top' },
        title: { display: false }
      }
    }
  });

  // --- Out-of-Stock Frequency Line Chart ---
  const freqCtx = document.getElementById('freqChart').getContext('2d');
  if (window._freqChart) window._freqChart.destroy();

  const skuLabels = window.skus.map(s => s.code);
  const freqData   = window.skus.map(s => s.freq); // make sure `skus_data` contains a `freq` field

  window._freqChart = new Chart(freqCtx, {
    type: 'line',
    data: {
      labels: skuLabels,
      datasets: [{
        label: 'Out-of-Stock Frequency (%)',
        data: freqData,
        borderColor: 'orange',
        backgroundColor: 'rgba(255,165,0,0.2)',
        tension: 0.3,
        fill: true
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        x: {
          title: { display: true, text: 'SKU Code' }
        },
        y: {
          title: { display: true, text: 'Frequency (%)' },
          beginAtZero: true,
          max: 10
        }
      },
      plugins: {
        legend: { position: 'top' }
      }
    }
  });


  // --- 5S Compliance Radar Chart (Global) ---
  const comp = window.compliance || {sort:95,setinorder:95,shine:95};
  const ctxC = document.getElementById('complianceChart').getContext('2d');
  if (window._compChart) window._compChart.destroy();

  window._compChart = new Chart(ctxC, {
    type: 'radar',
    data: {
      labels: ['Sort','Set in Order','Shine'],
      datasets: [{
        label: '5S Compliance (%)',
        data: [comp.sort, comp.setinorder, comp.shine],
        backgroundColor: 'rgba(0,123,255,0.2)',
        borderColor: 'rgba(0,123,255,1)',
        pointBackgroundColor: 'rgba(0,123,255,1)'
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        r: {
          angleLines: { display: true },
          suggestedMin: 0,
          suggestedMax: 100,
          beginAtZero: true,
          ticks: { stepSize: 10 }
        }
      }
    }
  });


  // --- 5S Compliance 警告图标逻辑 ---
  const compAlert = document.getElementById('comp-alert');
  // 如果任一项低于 95，就 show
  if (
    comp.sort < 95 ||
    comp.setinorder < 95 ||
    comp.shine < 95
  ) {
    compAlert.style.display = 'inline';
  } else {
    compAlert.style.display = 'none';
  }

 // … your existing code up to the 5S click handler …

  compAlert.addEventListener('click', () => {
    const lows = [];
    if (comp.sort       < 95) lows.push(`Sort: ${comp.sort}%`);
    if (comp.setinorder < 95) lows.push(`Set in Order: ${comp.setinorder}%`);
    if (comp.shine      < 95) lows.push(`Shine: ${comp.shine}%`);

    if (lows.length === 0) return;  // nothing to show

    // build warning list
    const html = `<ul>` +
      lows.map(item => `<li>${item}</li>`).join('') +
      `</ul>`;

    const alertText  = document.getElementById('alertText');
    const goLink     = document.querySelector('#alertModal .modal-content a');
    const alertModal = document.getElementById('alertModal');

    // inject our 5S list
    alertText.innerHTML = html;

    // hide the “Go to Kanban” link
    goLink.style.display = 'none';

    // pop the modal
    alertModal.style.display = 'block';
  });

  // —— KPI Cards 警告逻辑 ——
  const k = window.kpi || {};

  // make sure these are defined higher up in your script:
  const goLink     = document.querySelector('#alertModal .modal-content a');

  // Inventory Accuracy (需 ≥96)
  const invAccEl = document.getElementById('kpi-inv-acc-alert');
  if (k.inv_accuracy < 96) invAccEl.style.display = 'inline';
  invAccEl.addEventListener('click', () => {
  // 1) 填充内容
  alertText.innerHTML = `
    <ul>
      <li>Inventory Accuracy: ${k.inv_accuracy}% &lt; 96%</li>
    </ul>`;

  // 2) 隐藏 “Go to Kanban” 链接
  goLink.style.display = 'none';

  // 3) 弹出同样的白色 modal
  alertModal.style.display = 'block';
});




  // Picking Error Rate (需 ≤9)
  const pickErrEl = document.getElementById('kpi-pick-err-alert');
  if (k.picking_error_rate > 9) pickErrEl.style.display = 'inline';
  // Picking Error Rate 警告
  pickErrEl.addEventListener('click', () => {
  alertText.innerHTML = `
    <ul>
      <li>Picking Error Rate: ${k.picking_error_rate}% &gt; 9%</li>
    </ul>`;
  goLink.style.display = 'none';
  alertModal.style.display = 'block';
  });


  // PDCA Implementation Rate (需 ≥81)
  const pdcaEl = document.getElementById('kpi-pdca-alert');
  if (k.pdca_impl_rate < 81) pdcaEl.style.display = 'inline';
  // PDCA Implementation Rate 警告
  pdcaEl.addEventListener('click', () => {
  alertText.innerHTML = `
    <ul>
      <li>PDCA Implementation Rate: ${k.pdca_impl_rate}% &lt; 81%</li>
    </ul>`;
  goLink.style.display = 'none';
  alertModal.style.display = 'block';
  });


  // Auto-Repl 警告 (需 ≥ 48%)
  const autoReplEl = document.getElementById('kpi-auto-repl-alert');
  if (k.auto_repl_acceptance_rate < 48) {
    autoReplEl.style.display = 'inline';
  }
  // Auto-Replenishment Acceptance 警告
  autoReplEl.addEventListener('click', () => {
  alertText.innerHTML = `
    <ul>
      <li>Auto-Replenishment Acceptance Rate: ${k.auto_repl_acceptance_rate}% &lt; 48%</li>
    </ul>`;
  goLink.style.display = 'none';
  alertModal.style.display = 'block';
  });


});
