(() => {
  'use strict';

  const DATA = window.DATA_N31;
  if (!DATA) {
    document.body.innerHTML = '<main style="padding:2rem;color:white">No se encontró data_n31.js</main>';
    return;
  }

  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));
  const pct = (v, digits = 2) => `${Number(v).toFixed(digits)}%`;
  const probPct = (v, digits = 2) => `${(Number(v) * 100).toFixed(digits)}%`;
  const num = (v, digits = 2) => Number(v).toFixed(digits);
  const esc = (value) => String(value)
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#039;');

  const slides = $$('.slide');
  let current = 0;

  const speakerNotes = [
    'Portada: presentar equipo, docente y corte oficial n = 31.',
    'Explicar que el pipeline parte del CSV real y que cada transformación quedó auditada por ID.',
    'Leer primero los KPI; luego mostrar que la mediana no cambia en el análisis de sensibilidad.',
    'Hacer clic paso a paso: A, B, intersección, unión y finalmente Bayes.',
    'Mover el slider: la pendiente es positiva, pero p = 0.821; por tanto es exploratoria.',
    'Comparar curva geométrica contra media corregida por smearing; mencionar R² log y p = 0.0232.',
    'Alt + Tab hacia RStudio/Shiny. Cerrar con limitaciones y repositorio.'
  ];

  function initNavigation() {
    const dots = $('#slide-dots');
    slides.forEach((slide, index) => {
      const btn = document.createElement('button');
      btn.className = 'dot';
      btn.type = 'button';
      btn.textContent = String(index + 1);
      btn.title = slide.dataset.title || `Lámina ${index + 1}`;
      btn.addEventListener('click', (event) => {
        event.stopPropagation();
        goTo(index);
      });
      dots.appendChild(btn);
    });

    $('#prev-slide').addEventListener('click', (event) => {
      event.stopPropagation();
      goTo(current - 1);
    });
    $('#next-slide').addEventListener('click', (event) => {
      event.stopPropagation();
      goTo(current + 1);
    });

    document.addEventListener('keydown', (event) => {
      const key = event.key;
      if (key === 'n' || key === 'N') {
        toggleNotesUi();
        return;
      }
      if (['ArrowRight', 'ArrowDown', 'PageDown', ' '].includes(key)) {
        event.preventDefault();
        goTo(current + 1);
      } else if (['ArrowLeft', 'ArrowUp', 'PageUp'].includes(key)) {
        event.preventDefault();
        goTo(current - 1);
      } else if (key === 'Home') {
        goTo(0);
      } else if (key === 'End') {
        goTo(slides.length - 1);
      }
    });

    $('#deck').addEventListener('click', (event) => {
      if (event.target.closest('button, input, a, summary, details, canvas, label, select, textarea, .bottom-nav, .notes-panel, .notes-toggle, .svg-chart, .chart-box, .matrix-table')) return;
      goTo(current + 1);
    });

    updateNav();
  }

  function goTo(index) {
    current = Math.max(0, Math.min(slides.length - 1, index));
    slides.forEach((slide, i) => slide.classList.toggle('active', i === current));
    updateNav();
  }

  function updateNav() {
    $$('.dot').forEach((dot, i) => dot.classList.toggle('active', i === current));
    $('#current-slide').textContent = String(current + 1);
    $('#progress-fill').style.width = `${((current + 1) / slides.length) * 100}%`;
    $('#speaker-note').textContent = speakerNotes[current] || '';
  }

  let timerRemaining = 300;
  let timerId = null;

  function fmtTimer() {
    const m = Math.floor(timerRemaining / 60);
    const s = timerRemaining % 60;
    return `${m}:${String(s).padStart(2, '0')}`;
  }

  function updateTimer() {
    $('#timer').textContent = fmtTimer();
    $('#notes-toggle').textContent = fmtTimer();
  }

  function toggleTimer() {
    if (timerId) {
      clearInterval(timerId);
      timerId = null;
      $('#timer-toggle').textContent = 'Iniciar';
      return;
    }
    $('#timer-toggle').textContent = 'Pausar';
    timerId = setInterval(() => {
      timerRemaining = Math.max(0, timerRemaining - 1);
      updateTimer();
      if (timerRemaining === 0) {
        clearInterval(timerId);
        timerId = null;
        $('#timer-toggle').textContent = 'Iniciar';
      }
    }, 1000);
  }

  function toggleNotesUi() {
    document.body.classList.toggle('notes-ui-hidden');
  }

  function toggleNotesPanel() {
    $('#notes-panel').classList.toggle('hidden');
  }

  function initNotes() {
    updateTimer();
    $('#notes-toggle').addEventListener('click', (event) => {
      event.stopPropagation();
      toggleNotesPanel();
    });
    $('#timer-toggle').addEventListener('click', (event) => {
      event.stopPropagation();
      toggleTimer();
    });
    $('#timer-reset').addEventListener('click', (event) => {
      event.stopPropagation();
      clearInterval(timerId);
      timerId = null;
      timerRemaining = 300;
      $('#timer-toggle').textContent = 'Iniciar';
      updateTimer();
    });
  }

  function initMetadata() {
    $('#kpi-n').textContent = DATA.meta.n;
    $('#kpi-vars').textContent = DATA.meta.variables;
    $('#kpi-micro').textContent = pct(DATA.kpis.micro_bus);
    $('#kpi-insat').textContent = pct(DATA.kpis.insatisfaccion);
    $('#kpi-trafico').textContent = pct(DATA.kpis.trafico_alto_muy_alto);
  }

  function renderCleaning() {
    const highlights = $('#cleaning-highlights');
    const focusIds = new Set([31, 21, 23, 9, 25]);
    const focusRows = DATA.limpieza.filter((row) => focusIds.has(Number(row.id)) && row.estado !== 'CONFIRMAR');
    const alerts = DATA.pendientes;
    highlights.innerHTML = [
      ...focusRows.map((row) => `<span class="clean-chip">ID ${row.id} · ${esc(row.variable)}: “${esc(row.original)}” → <b>${esc(row.usado)}</b></span>`),
      ...alerts.map((row) => `<span class="clean-chip alert">Alerta ID ${row.id}: “${esc(row.original)}” min · confirmar</span>`)
    ].join('');

    const cols = ['id', 'variable', 'original', 'usado', 'estado', 'motivo'];
    $('#cleaning-table').innerHTML = `
      <thead><tr>${cols.map((c) => `<th>${c}</th>`).join('')}</tr></thead>
      <tbody>${DATA.limpieza.map((row) => `<tr>${cols.map((c) => `<td>${esc(row[c])}</td>`).join('')}</tr>`).join('')}</tbody>
    `;
  }

  function chartOptions(yTitle) {
    return {
      responsive: true,
      maintainAspectRatio: false,
      animation: { duration: 500 },
      plugins: {
        legend: { display: false },
        tooltip: {
          backgroundColor: 'rgba(4,12,24,0.94)',
          borderColor: 'rgba(0,212,255,0.35)',
          borderWidth: 1,
          titleColor: '#eef7ff',
          bodyColor: '#c8dcec'
        }
      },
      scales: {
        x: {
          ticks: { color: '#9fb7cf', font: { size: 11, weight: 700 } },
          grid: { color: 'rgba(148,197,255,0.08)' }
        },
        y: {
          beginAtZero: true,
          title: { display: true, text: yTitle, color: '#9fb7cf' },
          ticks: { color: '#9fb7cf', precision: 0 },
          grid: { color: 'rgba(148,197,255,0.1)' }
        }
      }
    };
  }

  function fallbackBarChart(container, rows, color) {
    const width = 620;
    const height = 260;
    const m = { l: 42, r: 12, t: 15, b: 48 };
    const maxY = Math.max(...rows.map((r) => Number(r.fi))) * 1.14;
    const xStep = (width - m.l - m.r) / rows.length;
    const y = (v) => height - m.b - (v / maxY) * (height - m.t - m.b);
    const bars = rows.map((r, i) => {
      const x = m.l + i * xStep + 4;
      const bw = xStep - 8;
      const yy = y(Number(r.fi));
      return `
        <rect x="${x}" y="${yy}" width="${bw}" height="${height - m.b - yy}" rx="7" fill="${color}" opacity="0.82"></rect>
        <text x="${x + bw / 2}" y="${yy - 6}" fill="#eef7ff" font-size="13" font-weight="800" text-anchor="middle">${r.fi}</text>
        <text x="${x + bw / 2}" y="${height - 26}" fill="#9fb7cf" font-size="11" font-weight="700" text-anchor="middle">${esc(r.intervalo)}</text>
      `;
    }).join('');
    const grid = [0, 0.25, 0.5, 0.75, 1].map((t) => {
      const val = maxY * t;
      const yy = y(val);
      return `<line x1="${m.l}" x2="${width - m.r}" y1="${yy}" y2="${yy}" stroke="rgba(148,197,255,0.13)"/><text x="${m.l - 8}" y="${yy + 4}" fill="#9fb7cf" font-size="11" text-anchor="end">${Math.round(val)}</text>`;
    }).join('');
    container.innerHTML = `<svg class="fallback-chart" viewBox="0 0 ${width} ${height}" role="img">${grid}${bars}<line x1="${m.l}" x2="${width - m.r}" y1="${height - m.b}" y2="${height - m.b}" stroke="rgba(238,247,255,0.35)"/></svg>`;
  }

  function initHistograms() {
    const configs = [
      ['histTiempo', DATA.intervalos.tiempo_min, 'rgba(0, 212, 255, 0.82)', 'Frecuencia'],
      ['histGasto', DATA.intervalos.gasto_bs, 'rgba(139, 92, 246, 0.86)', 'Frecuencia']
    ];
    configs.forEach(([id, rows, color, yTitle]) => {
      const canvas = document.getElementById(id);
      const box = canvas.parentElement;
      if (window.Chart) {
        new Chart(canvas, {
          type: 'bar',
          data: {
            labels: rows.map((r) => r.intervalo),
            datasets: [{
              data: rows.map((r) => Number(r.fi)),
              backgroundColor: color,
              borderColor: color.replace('0.82', '1').replace('0.86', '1'),
              borderWidth: 1,
              borderRadius: 8,
              maxBarThickness: 54
            }]
          },
          options: chartOptions(yTitle)
        });
      } else {
        canvas.remove();
        fallbackBarChart(box, rows, color.includes('139') ? '#8b5cf6' : '#00d4ff');
      }
    });
  }

  function initSensitivity() {
    const media = $('#sens-media');
    const mediana = $('#sens-mediana');
    const render = (key) => {
      const s = DATA.sensibilidad_tiempo[key];
      media.textContent = `${num(s.media)} min`;
      mediana.textContent = `${num(s.mediana)} min`;
      $$('.switch-btn').forEach((btn) => btn.classList.toggle('active', btn.dataset.sens === key));
    };
    $$('.switch-btn').forEach((btn) => btn.addEventListener('click', (event) => {
      event.stopPropagation();
      render(btn.dataset.sens);
    }));
    render('completo');
  }

  function buildMatrixData() {
    const rows = DATA.tablas.transporte_tardanza;
    const cats = ['Micro o bus', 'Trufi', 'Moto propia', 'Otro'];
    const values = {};
    rows.forEach((r) => {
      const key = `${r.transporte}|${r.tarde}`;
      values[key] = Number(r.Freq);
    });
    return cats.map((cat) => {
      const si = values[`${cat}|Si`] || 0;
      const no = values[`${cat}|No`] || 0;
      return { cat, si, no, total: si + no };
    });
  }

  function initProbability() {
    const matrix = buildMatrixData();
    const total = matrix.reduce((acc, row) => acc + row.total, 0);
    const totalSi = matrix.reduce((acc, row) => acc + row.si, 0);
    const totalNo = matrix.reduce((acc, row) => acc + row.no, 0);
    const cell = (count, rowCat, col) => `
      <td class="cell-hover" data-transporte="${esc(rowCat)}" data-tarde="${col}">
        <strong>${count}</strong><small>${pct((count / total) * 100, 1)} del total</small>
      </td>`;
    const rowHtml = matrix.map((row) => `
      <tr>
        <th class="rowhead" data-rowhead="${esc(row.cat)}">${esc(row.cat)}</th>
        ${cell(row.si, row.cat, 'Si')}
        ${cell(row.no, row.cat, 'No')}
        <td data-rowtotal="${esc(row.cat)}"><strong>${row.total}</strong><small>${pct((row.total / total) * 100, 1)}</small></td>
      </tr>`).join('');
    $('#contingency-matrix').innerHTML = `
      <table class="matrix-table">
        <thead><tr><th>Transporte</th><th>Tarde: Sí</th><th>Tarde: No</th><th>Total</th></tr></thead>
        <tbody>${rowHtml}</tbody>
        <tfoot><tr>
          <th class="rowhead">Total</th>
          <td data-coltotal="Si"><strong>${totalSi}</strong><small>${pct((totalSi / total) * 100, 1)}</small></td>
          <td data-coltotal="No"><strong>${totalNo}</strong><small>${pct((totalNo / total) * 100, 1)}</small></td>
          <td><strong>${total}</strong><small>100%</small></td>
        </tr></tfoot>
      </table>`;

    const p = DATA.probabilidades;
    const steps = [
      { id: 'pa', label: 'P(A)', value: p['P(A): tarde'].porcentaje, explain: 'A: reportó tardanza. Numerador: toda la columna Sí.' },
      { id: 'pb', label: 'P(B)', value: p['P(B): micro'].porcentaje, explain: 'B: usa micro o bus. Numerador: toda la fila Micro o bus.' },
      { id: 'pab', label: 'P(A ∩ B)', value: p['P(A y B)'].porcentaje, explain: 'Intersección: tardanza y micro/bus en la misma respuesta.' },
      { id: 'paub', label: 'P(A ∪ B)', value: p['P(A o B)'].porcentaje, explain: 'Unión: tardanza, micro/bus o ambos; se descuenta la intersección.' },
      { id: 'pagivenb', label: 'P(A | B)', value: p['P(A dado B)'].porcentaje, explain: 'Entre quienes usan micro/bus, proporción que reportó tardanza.' },
      { id: 'bgivena', label: 'P(B | A)', value: p['P(B dado A)'].porcentaje, explain: 'Entre quienes reportaron tardanza, proporción que usa micro/bus.' }
    ];
    $('#prob-buttons').innerHTML = steps.map((step) => `<button type="button" class="prob-step" data-step="${step.id}">${step.label}</button>`).join('');
    $$('.prob-step').forEach((btn) => btn.addEventListener('click', (event) => {
      event.stopPropagation();
      renderProbStep(btn.dataset.step, steps);
    }));

    $('#bayes-check').textContent = `P(A | B) = ${probPct(DATA.comprobaciones['Bayes: P(A dado B)'])}; además P(B | A) = ${p['P(B dado A)'].porcentaje.toFixed(2)}%.`;
    renderProbStep('pa', steps);
  }

  function clearMatrixHits() {
    $$('.matrix-table td, .matrix-table th').forEach((el) => el.classList.remove('hit', 'hit-warm'));
  }

  function markMatrix(selector, cls = 'hit') {
    $$(selector).forEach((el) => el.classList.add(cls));
  }

  function renderProbStep(stepId, steps) {
    const step = steps.find((s) => s.id === stepId);
    clearMatrixHits();
    $$('.prob-step').forEach((btn) => btn.classList.toggle('active', btn.dataset.step === stepId));
    $('#prob-label').textContent = step.label;
    $('#prob-value').textContent = pct(step.value);
    $('#prob-explain').textContent = step.explain;

    if (stepId === 'pa') {
      markMatrix('[data-tarde="Si"], [data-coltotal="Si"]');
    } else if (stepId === 'pb') {
      markMatrix('[data-transporte="Micro o bus"], [data-rowtotal="Micro o bus"], [data-rowhead="Micro o bus"]');
    } else if (stepId === 'pab') {
      markMatrix('[data-transporte="Micro o bus"][data-tarde="Si"]');
    } else if (stepId === 'paub') {
      markMatrix('[data-tarde="Si"], [data-transporte="Micro o bus"]');
    } else if (stepId === 'pagivenb') {
      markMatrix('[data-transporte="Micro o bus"], [data-rowtotal="Micro o bus"]', 'hit-warm');
      markMatrix('[data-transporte="Micro o bus"][data-tarde="Si"]');
    } else if (stepId === 'bgivena') {
      markMatrix('[data-tarde="Si"], [data-coltotal="Si"]', 'hit-warm');
      markMatrix('[data-transporte="Micro o bus"][data-tarde="Si"]');
    }
  }

  function svgBase(width, height, content) {
    return `<svg viewBox="0 0 ${width} ${height}" role="img" aria-label="Gráfico estadístico">${content}</svg>`;
  }

  function axisGrid({ xTicks, yTicks, xScale, yScale, width, height, m, xLabel, yLabel, yFormat = (v) => v }) {
    const xg = xTicks.map((t) => `
      <line x1="${xScale(t)}" x2="${xScale(t)}" y1="${m.t}" y2="${height - m.b}" stroke="rgba(148,197,255,0.09)"/>
      <text x="${xScale(t)}" y="${height - m.b + 22}" fill="#9fb7cf" font-size="12" text-anchor="middle">${t}</text>`).join('');
    const yg = yTicks.map((t) => `
      <line x1="${m.l}" x2="${width - m.r}" y1="${yScale(t)}" y2="${yScale(t)}" stroke="rgba(148,197,255,0.11)"/>
      <text x="${m.l - 9}" y="${yScale(t) + 4}" fill="#9fb7cf" font-size="12" text-anchor="end">${yFormat(t)}</text>`).join('');
    return `${xg}${yg}
      <line x1="${m.l}" x2="${width - m.r}" y1="${height - m.b}" y2="${height - m.b}" stroke="rgba(238,247,255,0.38)"/>
      <line x1="${m.l}" x2="${m.l}" y1="${m.t}" y2="${height - m.b}" stroke="rgba(238,247,255,0.24)"/>
      <text x="${width - m.r}" y="${height - 8}" fill="#c5d9eb" font-size="13" font-weight="800" text-anchor="end">${xLabel}</text>
      <text x="${m.l}" y="18" fill="#c5d9eb" font-size="13" font-weight="800">${yLabel}</text>`;
  }

  function linePath(points, xScale, yScale) {
    return points.map((p, i) => `${i === 0 ? 'M' : 'L'} ${xScale(p.x).toFixed(2)} ${yScale(p.y).toFixed(2)}`).join(' ');
  }

  function logisticProbability(x) {
    const c = DATA.logistica.coeficientes;
    const eta = c.intercepto + c.pendiente * (x / 10);
    return 1 / (1 + Math.exp(-eta));
  }

  function initLogistic() {
    const width = 900;
    const height = 430;
    const m = { l: 62, r: 26, t: 34, b: 48 };
    const xScale = (x) => m.l + (x / 120) * (width - m.l - m.r);
    const yScale = (p) => height - m.b - ((p + 0.055) / 1.11) * (height - m.t - m.b);
    const curve = DATA.logistica.curva.map((r) => ({ x: r.x, y: r.p }));
    const pts = DATA.logistica.puntos.map((p) => {
      const jitter = ((((p.id * 37) % 17) - 8) / 8) * 0.018;
      const yy = p.y + jitter;
      return `<circle cx="${xScale(p.x)}" cy="${yScale(yy)}" r="5.5" fill="${p.y ? '#00d4ff' : '#ff4fd8'}" opacity="0.84" stroke="#06101f" stroke-width="1.4"><title>ID ${p.id}: ${p.x} min · observado ${p.y ? 'Sí' : 'No'}</title></circle>`;
    }).join('');
    const grid = axisGrid({
      xTicks: [0, 20, 40, 60, 80, 100, 120],
      yTicks: [0, 0.25, 0.5, 0.75, 1],
      xScale, yScale, width, height, m,
      xLabel: 'Tiempo de ida (min)', yLabel: 'P(tardanza = Sí)',
      yFormat: (v) => `${Math.round(v * 100)}%`
    });
    $('#logistic-chart').innerHTML = svgBase(width, height, `
      ${grid}
      <path d="${linePath(curve, xScale, yScale)}" fill="none" stroke="#00d4ff" stroke-width="4.5" stroke-linecap="round"/>
      ${pts}
      <line id="log-cursor" x1="0" x2="0" y1="${m.t}" y2="${height - m.b}" stroke="#ffc857" stroke-width="2.5" stroke-dasharray="7 6"/>
      <circle id="log-marker" r="8" fill="#ffc857" stroke="#06101f" stroke-width="2.5"/>
      <g transform="translate(${width - 270},${m.t + 8})" font-size="12" fill="#c5d9eb">
        <circle cx="0" cy="0" r="5" fill="#00d4ff"/><text x="10" y="4">Sí observado</text>
        <circle cx="105" cy="0" r="5" fill="#ff4fd8"/><text x="115" y="4">No observado</text>
        <line x1="205" x2="228" y1="0" y2="0" stroke="#00d4ff" stroke-width="4"/><text x="234" y="4">logit</text>
      </g>
    `);

    const slider = $('#log-slider');
    const update = () => {
      const x = Number(slider.value);
      const p = logisticProbability(x);
      $('#log-x-label').textContent = `${x} min`;
      $('#log-pred').textContent = probPct(p);
      $('#log-cursor').setAttribute('x1', xScale(x));
      $('#log-cursor').setAttribute('x2', xScale(x));
      $('#log-marker').setAttribute('cx', xScale(x));
      $('#log-marker').setAttribute('cy', yScale(p));
    };
    slider.addEventListener('input', update);
    update();

    const c = DATA.logistica.coeficientes;
    $('#log-equation').innerHTML = `log(p / (1 − p)) = ${num(c.intercepto, 5)} + ${num(c.pendiente, 5)} · X<br><small>X = tiempo de ida / 10</small>`;
    $('#log-or-text').textContent = `OR = ${num(c.razon_odds, 5)} por cada 10 min adicionales; las odds apenas cambian en esta muestra.`;
    $('#log-pnote').textContent = `Pendiente p = ${num(c.p_pendiente, 3)}; efecto no significativo. Lectura estrictamente exploratoria, no causal.`;
  }

  function expPredictions(x) {
    const c = DATA.exponencial.coeficientes;
    const geo = Math.exp(c.intercepto + c.pendiente * (x / 10));
    return { geo, corr: geo * DATA.exponencial.smearing };
  }

  function initExponential() {
    const width = 900;
    const height = 430;
    const m = { l: 66, r: 26, t: 34, b: 48 };
    const maxY = Math.max(
      ...DATA.exponencial.puntos.map((p) => p.y),
      ...DATA.exponencial.curva.map((p) => p.corregida)
    ) * 1.12;
    const xScale = (x) => m.l + (x / 120) * (width - m.l - m.r);
    const yScale = (y) => height - m.b - (y / maxY) * (height - m.t - m.b);
    const curveGeo = DATA.exponencial.curva.map((r) => ({ x: r.x, y: r.geometrica }));
    const curveCorr = DATA.exponencial.curva.map((r) => ({ x: r.x, y: r.corregida }));
    const pts = DATA.exponencial.puntos.map((p) => `<circle cx="${xScale(p.x)}" cy="${yScale(p.y)}" r="5.3" fill="#8b5cf6" opacity="0.82" stroke="#06101f" stroke-width="1.3"><title>ID ${p.id}: ${p.x} min · Bs ${p.y}</title></circle>`).join('');
    const yStep = Math.ceil((maxY / 5) / 10) * 10;
    const yTicks = Array.from({ length: Math.floor(maxY / yStep) + 1 }, (_, i) => i * yStep);
    const grid = axisGrid({
      xTicks: [0, 20, 40, 60, 80, 100, 120],
      yTicks,
      xScale, yScale, width, height, m,
      xLabel: 'Tiempo de ida (min)', yLabel: 'Gasto semanal (Bs)',
      yFormat: (v) => `${v}`
    });
    $('#exponential-chart').innerHTML = svgBase(width, height, `
      ${grid}
      <path d="${linePath(curveCorr, xScale, yScale)}" fill="none" stroke="#ffc857" stroke-width="4.2" stroke-linecap="round"/>
      <path d="${linePath(curveGeo, xScale, yScale)}" fill="none" stroke="#00d4ff" stroke-width="4.2" stroke-linecap="round"/>
      ${pts}
      <line id="exp-cursor" x1="0" x2="0" y1="${m.t}" y2="${height - m.b}" stroke="#eef7ff" stroke-width="2.4" stroke-dasharray="7 6" opacity="0.9"/>
      <circle id="exp-marker-geo" r="7.5" fill="#00d4ff" stroke="#06101f" stroke-width="2.4"/>
      <circle id="exp-marker-corr" r="7.5" fill="#ffc857" stroke="#06101f" stroke-width="2.4"/>
      <g transform="translate(${width - 338},${m.t + 8})" font-size="12" fill="#c5d9eb">
        <circle cx="0" cy="0" r="5" fill="#8b5cf6"/><text x="10" y="4">Observado</text>
        <line x1="92" x2="115" y1="0" y2="0" stroke="#00d4ff" stroke-width="4"/><text x="121" y="4">Geométrica</text>
        <line x1="210" x2="233" y1="0" y2="0" stroke="#ffc857" stroke-width="4"/><text x="239" y="4">Media corregida</text>
      </g>
    `);

    const slider = $('#exp-slider');
    const update = () => {
      const x = Number(slider.value);
      const pred = expPredictions(x);
      $('#exp-x-label').textContent = `${x} min`;
      $('#exp-pred-geo').textContent = `Bs ${num(pred.geo)}`;
      $('#exp-pred-corr').textContent = `Bs ${num(pred.corr)}`;
      $('#exp-cursor').setAttribute('x1', xScale(x));
      $('#exp-cursor').setAttribute('x2', xScale(x));
      $('#exp-marker-geo').setAttribute('cx', xScale(x));
      $('#exp-marker-geo').setAttribute('cy', yScale(pred.geo));
      $('#exp-marker-corr').setAttribute('cx', xScale(x));
      $('#exp-marker-corr').setAttribute('cy', yScale(pred.corr));
    };
    slider.addEventListener('input', update);
    update();

    const c = DATA.exponencial.coeficientes;
    $('#exp-equation').innerHTML = `ŷ geométrica = exp(${num(c.intercepto, 5)} + ${num(c.pendiente, 5)} · X)<br><small>X = tiempo/10 · smearing = ${num(DATA.exponencial.smearing, 4)}</small>`;
    $('#exp-change-text').textContent = `Cada 10 min adicionales se asocian con +${num(DATA.exponencial.cambio_10min_porcentaje)}% de gasto geométrico estimado.`;
    $('#exp-pnote').textContent = `R² log = ${num(DATA.exponencial.r2_log, 4)}; pendiente p = ${num(c.p_pendiente, 4)}. Exploratorio: revisar residuos antes de generalizar.`;
  }

  function initVideoCierre() {
    if (!DATA.meta.video_cierre) return;
    const box = $('.video-placeholder');
    box.innerHTML = '<video controls preload="metadata" src="video_cierre.mp4">Tu navegador no puede reproducir el video.</video>';
  }

  function init() {
    initNavigation();
    initNotes();
    initMetadata();
    renderCleaning();
    initHistograms();
    initSensitivity();
    initProbability();
    initLogistic();
    initExponential();
    initVideoCierre();
  }

  init();
})();
