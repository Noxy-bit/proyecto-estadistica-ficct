(() => {
  const D = window.DATA_N31;
  if (!D) return;

  const NS = "http://www.w3.org/2000/svg";
  const slides = Array.from(document.querySelectorAll(".slide"));
  const dotsEl = document.getElementById("slide-dots");
  const countEl = document.getElementById("current-slide");
  const progressEl = document.getElementById("progress-fill");
  const prevBtn = document.getElementById("prev-slide");
  const nextBtn = document.getElementById("next-slide");

  let current = 0;

  function svgEl(tag, attrs = {}, text = null) {
    const el = document.createElementNS(NS, tag);
    for (const [k, v] of Object.entries(attrs)) {
      el.setAttribute(k, String(v));
    }
    if (text !== null) el.textContent = text;
    return el;
  }

  function animateBars(slide) {
    slide.querySelectorAll(".bar-fill").forEach((bar) => {
      const target = bar.dataset.width || "0";
      bar.style.width = "0%";
      requestAnimationFrame(() => {
        requestAnimationFrame(() => {
          bar.style.width = `${target}%`;
        });
      });
    });
  }

  function goTo(idx) {
    const next = Math.max(0, Math.min(slides.length - 1, idx));
    slides.forEach((s, i) => s.classList.toggle("active", i === next));
    dotsEl.querySelectorAll(".nav-dot").forEach((d, i) => d.classList.toggle("active", i === next));
    current = next;
    countEl.textContent = String(next + 1);
    progressEl.style.width = `${((next + 1) / slides.length) * 100}%`;
    animateBars(slides[next]);
  }

  function initNav() {
    slides.forEach((_, i) => {
      const btn = document.createElement("button");
      btn.className = "nav-dot" + (i === 0 ? " active" : "");
      btn.textContent = String(i + 1);
      btn.setAttribute("aria-label", `Ir a lámina ${i + 1}`);
      btn.addEventListener("click", () => goTo(i));
      dotsEl.appendChild(btn);
    });
    prevBtn.addEventListener("click", () => goTo(current - 1));
    nextBtn.addEventListener("click", () => goTo(current + 1));
    document.addEventListener("keydown", (e) => {
      if (e.target && e.target.tagName === "INPUT") return;
      if (e.key === "ArrowRight" || e.key === "PageDown" || e.key === " ") {
        e.preventDefault();
        goTo(current + 1);
      } else if (e.key === "ArrowLeft" || e.key === "PageUp") {
        e.preventDefault();
        goTo(current - 1);
      } else if (e.key === "Home") {
        goTo(0);
      } else if (e.key === "End") {
        goTo(slides.length - 1);
      }
    });
  }

  // ---------- LÁMINA 2: AUDITORÍA ----------
  function initAudit() {
    document.getElementById("audit-n").textContent = String(D.meta.n);
    document.getElementById("audit-vars").textContent = String(D.meta.variables);
  }

  // ---------- LÁMINA 3: DESCRIPTIVA + SWITCH ----------
  let histMediaLine = null;
  let histMediaLabel = null;
  let histScaleX = null;

  function initDescriptiva() {
    document.getElementById("kpi-micro").textContent = `${D.kpis.micro_bus.toFixed(2)}%`;
    document.getElementById("kpi-insat").textContent = `${D.kpis.insatisfaccion.toFixed(2)}%`;

    const wrap = document.getElementById("hist-tiempo");
    const W = 680, H = 320;
    const pad = { l: 46, r: 22, t: 28, b: 44 };
    const pw = W - pad.l - pad.r;
    const ph = H - pad.t - pad.b;

    const bins = D.intervalos.tiempo_min;
    const xMin = bins[0].Li;
    const xMax = bins[bins.length - 1].Ls;
    const yMax = Math.max(...bins.map((b) => b.fi)) + 3.5;

    const sx = (x) => pad.l + ((x - xMin) / (xMax - xMin)) * pw;
    const sy = (y) => pad.t + ph - (y / yMax) * ph;
    histScaleX = sx;

    const svg = svgEl("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": "Histograma tiempo de ida" });

    // Grid horizontal
    for (let y = 0; y <= yMax; y += 3) {
      const py = sy(y);
      svg.appendChild(svgEl("line", { x1: pad.l, x2: W - pad.r, y1: py, y2: py, stroke: "#E2DDD4", "stroke-width": 1 }));
      svg.appendChild(svgEl("text", { x: pad.l - 10, y: py + 4, "text-anchor": "end", fill: "#666B70", "font-size": 12 }, String(y)));
    }

    // Barras del histograma
    bins.forEach((b) => {
      const bx = sx(b.Li) + 3;
      const bw = Math.max(8, sx(b.Ls) - sx(b.Li) - 6);
      const bh = (b.fi / yMax) * ph;
      const by = sy(b.fi);
      svg.appendChild(svgEl("rect", {
        x: bx, y: by, width: bw, height: bh, rx: 5,
        fill: "#2F343A", opacity: "0.86"
      }));
      svg.appendChild(svgEl("text", {
        x: bx + bw / 2, y: by - 6, "text-anchor": "middle",
        fill: "#232629", "font-size": 12, "font-weight": 700
      }, String(b.fi)));
      svg.appendChild(svgEl("text", {
        x: sx(b.Li), y: H - 18, "text-anchor": "middle",
        fill: "#666B70", "font-size": 12
      }, String(b.Li)));
    });
    svg.appendChild(svgEl("text", {
      x: sx(xMax), y: H - 18, "text-anchor": "middle", fill: "#666B70", "font-size": 12
    }, String(xMax)));
    svg.appendChild(svgEl("text", {
      x: pad.l + pw / 2, y: H - 2, "text-anchor": "middle", fill: "#666B70", "font-size": 12
    }, "Minutos de ida"));

    // Línea mediana fija (45.00 min)
    const mxMed = sx(D.sensibilidad_tiempo.completo.mediana);
    svg.appendChild(svgEl("line", {
      x1: mxMed, x2: mxMed, y1: pad.t, y2: pad.t + ph,
      stroke: "#232629", "stroke-width": 2.2, "stroke-dasharray": "5 4"
    }));
    svg.appendChild(svgEl("text", {
      x: mxMed + 6, y: pad.t + 14, fill: "#232629", "font-size": 12, "font-weight": 700
    }, "Med 45.0"));

    // Línea media móvil (43.15 <-> 46.02)
    const mxMean = sx(D.sensibilidad_tiempo.completo.media);
    histMediaLine = svgEl("line", {
      x1: mxMean, x2: mxMean, y1: pad.t, y2: pad.t + ph,
      stroke: "#B86B4B", "stroke-width": 2.6
    });
    histMediaLabel = svgEl("text", {
      x: mxMean - 6, y: pad.t + 30, "text-anchor": "end",
      fill: "#B86B4B", "font-size": 12, "font-weight": 700
    }, "Media 43.15");
    svg.appendChild(histMediaLine);
    svg.appendChild(histMediaLabel);

    wrap.replaceChildren(svg);

    // Switch interactivo n=31 vs n=29
    const buttons = document.querySelectorAll(".seg-btn");
    const setMode = (key) => {
      const s = D.sensibilidad_tiempo[key];
      buttons.forEach((b) => b.classList.toggle("active", b.dataset.sens === key));
      document.getElementById("sens-media").textContent = `${s.media.toFixed(2)} min`;
      document.getElementById("sens-mediana").textContent = `${s.mediana.toFixed(2)} min`;
      document.getElementById("sens-de").textContent = `${s.desviacion.toFixed(2)}`;
      if (histMediaLine && histScaleX) {
        const nx = histScaleX(s.media);
        histMediaLine.setAttribute("x1", String(nx));
        histMediaLine.setAttribute("x2", String(nx));
        histMediaLabel.setAttribute("x", String(key === "completo" ? nx - 6 : nx + 6));
        histMediaLabel.setAttribute("text-anchor", key === "completo" ? "end" : "start");
        histMediaLabel.textContent = `Media ${s.media.toFixed(2)}`;
      }
    };
    buttons.forEach((b) => b.addEventListener("click", () => setMode(b.dataset.sens)));
    setMode("completo");
  }

  // ---------- LÁMINA 4: PROBABILIDADES Y BAYES ----------
  function initProbabilidades() {
    const rowsOrder = ["Micro o bus", "Trufi", "Moto propia", "Otro"];
    const matrixMap = {};
    rowsOrder.forEach((r) => { matrixMap[r] = { Si: 0, No: 0 }; });
    D.tablas.transporte_tardanza.forEach((item) => {
      if (matrixMap[item.transporte]) {
        matrixMap[item.transporte][item.tarde] = item.Freq;
      }
    });

    const wrap = document.getElementById("contingency-matrix");
    const table = document.createElement("table");
    table.className = "matrix-table";
    table.innerHTML = `
      <thead>
        <tr>
          <th>Transporte</th>
          <th>Tardanza (Sí)</th>
          <th>Sin tardanza (No)</th>
          <th>Total</th>
        </tr>
      </thead>
      <tbody></tbody>
    `;
    const tbody = table.querySelector("tbody");
    rowsOrder.forEach((tr) => {
      const si = matrixMap[tr].Si;
      const no = matrixMap[tr].No;
      const tot = si + no;
      const row = document.createElement("tr");
      row.innerHTML = `
        <td class="row-label">${tr}</td>
        <td data-tr="${tr}" data-tarde="Si">${si}</td>
        <td data-tr="${tr}" data-tarde="No">${no}</td>
        <td class="row-total" data-tr="${tr}" data-tarde="Total">${tot}</td>
      `;
      tbody.appendChild(row);
    });
    wrap.replaceChildren(table);

    const steps = [
      {
        key: "P(A): tarde",
        short: "P(A)",
        label: "P(A) · Tardanza en el mes",
        explain: "22 de 31 encuestados reportaron tardanza.",
        matchNum: (tr, td) => td === "Si",
        matchDen: (tr, td) => td === "Si" || td === "No"
      },
      {
        key: "P(B): micro",
        short: "P(B)",
        label: "P(B) · Uso de micro o bus",
        explain: "28 de 31 encuestados se movilizan en micro o bus.",
        matchNum: (tr, td) => tr === "Micro o bus" && (td === "Si" || td === "No"),
        matchDen: (tr, td) => td === "Si" || td === "No"
      },
      {
        key: "P(A dado B)",
        short: "P(A | B)",
        label: "P(A | B) · Tardanza dado micro",
        explain: "21 de 28 estudiantes en micro reportaron tardanza.",
        matchNum: (tr, td) => tr === "Micro o bus" && td === "Si",
        matchDen: (tr, td) => tr === "Micro o bus" && td === "No"
      },
      {
        key: "P(B dado A)",
        short: "P(B | A)",
        label: "P(B | A) · Micro dado tardanza",
        explain: "21 de 22 tardanzas ocurrieron en micro o bus.",
        matchNum: (tr, td) => tr === "Micro o bus" && td === "Si",
        matchDen: (tr, td) => tr !== "Micro o bus" && td === "Si"
      }
    ];

    const btnWrap = document.getElementById("prob-buttons");
    const cells = Array.from(table.querySelectorAll("td[data-tr]"));

    function selectStep(idx) {
      const st = steps[idx];
      const pObj = D.probabilidades[st.key];
      btnWrap.querySelectorAll(".prob-btn").forEach((b, i) => b.classList.toggle("active", i === idx));
      document.getElementById("prob-label").textContent = st.label;
      document.getElementById("prob-value").textContent = `${pObj.porcentaje.toFixed(2)}%`;
      document.getElementById("prob-explain").textContent = st.explain;

      cells.forEach((cell) => {
        cell.classList.remove("hl-num", "hl-den");
        const tr = cell.dataset.tr;
        const td = cell.dataset.tarde;
        if (st.matchNum(tr, td)) cell.classList.add("hl-num");
        else if (st.matchDen(tr, td)) cell.classList.add("hl-den");
      });
    }

    steps.forEach((st, idx) => {
      const pObj = D.probabilidades[st.key];
      const btn = document.createElement("button");
      btn.className = "prob-btn";
      btn.innerHTML = `<span>${st.short}</span><strong>${pObj.porcentaje.toFixed(2)}%</strong>`;
      btn.addEventListener("click", () => selectStep(idx));
      btnWrap.appendChild(btn);
    });

    // Clic directo sobre la matriz también selecciona evento relevante
    cells.forEach((cell) => {
      cell.style.cursor = "pointer";
      cell.addEventListener("click", () => {
        const tr = cell.dataset.tr;
        const td = cell.dataset.tarde;
        if (tr === "Micro o bus" && td === "Si") selectStep(2);
        else if (tr === "Micro o bus") selectStep(1);
        else if (td === "Si") selectStep(0);
        else selectStep(3);
      });
    });

    selectStep(2); // Inicia destacando P(A|B) = 75.00%
  }

  // ---------- LÁMINA 5: LOGÍSTICA ----------
  function initLogistica() {
    const wrap = document.getElementById("logistic-chart");
    const coef = D.logistica.coeficientes;
    const predict = (x) => 1 / (1 + Math.exp(-(coef.intercepto + coef.pendiente * (x / 10))));

    const W = 680, H = 310;
    const pad = { l: 52, r: 22, t: 20, b: 42 };
    const pw = W - pad.l - pad.r;
    const ph = H - pad.t - pad.b;
    const sx = (x) => pad.l + ((x - 1) / 119) * pw;
    const sy = (p) => pad.t + ph - p * ph;

    const svg = svgEl("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": "Regresión logística" });

    [0, 0.25, 0.5, 0.75, 1].forEach((p) => {
      const py = sy(p);
      svg.appendChild(svgEl("line", { x1: pad.l, x2: W - pad.r, y1: py, y2: py, stroke: "#E2DDD4", "stroke-width": 1 }));
      svg.appendChild(svgEl("text", { x: pad.l - 10, y: py + 4, "text-anchor": "end", fill: "#666B70", "font-size": 12 }, `${Math.round(p * 100)}%`));
    });

    [1, 30, 60, 90, 120].forEach((m) => {
      svg.appendChild(svgEl("text", { x: sx(m), y: H - 16, "text-anchor": "middle", fill: "#666B70", "font-size": 12 }, `${m}m`));
    });

    // Curva logística
    let dPath = "";
    for (let x = 1; x <= 120; x += 1) {
      const px = sx(x).toFixed(2), py = sy(predict(x)).toFixed(2);
      dPath += (x === 1 ? `M ${px} ${py}` : ` L ${px} ${py}`);
    }
    svg.appendChild(svgEl("path", { d: dPath, fill: "none", stroke: "#2F343A", "stroke-width": 3 }));

    // Puntos reales (jitter determinístico leve para evitar superposición)
    D.logistica.puntos.forEach((pt, idx) => {
      const jitter = ((idx % 5) - 2) * 0.014;
      const pyVal = Math.max(0.02, Math.min(0.98, pt.y === 1 ? 0.94 + jitter : 0.06 + jitter));
      svg.appendChild(svgEl("circle", {
        cx: sx(pt.x), cy: sy(pyVal), r: 4.5,
        fill: pt.y === 1 ? "#2F343A" : "#FFFFFF",
        stroke: "#2F343A", "stroke-width": 1.6, opacity: "0.75"
      }));
    });

    const vLine = svgEl("line", { x1: sx(45), x2: sx(45), y1: pad.t, y2: pad.t + ph, stroke: "#B86B4B", "stroke-width": 1.6, "stroke-dasharray": "4 4" });
    const dot = svgEl("circle", { cx: sx(45), cy: sy(predict(45)), r: 7, fill: "#B86B4B", stroke: "#FFFFFF", "stroke-width": 2.2 });
    svg.appendChild(vLine);
    svg.appendChild(dot);

    wrap.replaceChildren(svg);

    document.getElementById("log-p").textContent = coef.p_pendiente.toFixed(3);
    document.getElementById("log-or").textContent = coef.razon_odds.toFixed(3);

    const slider = document.getElementById("log-slider");
    const update = () => {
      const x = Number(slider.value);
      const p = predict(x);
      document.getElementById("log-x-label").textContent = `${x} min`;
      document.getElementById("log-pred").textContent = `${(p * 100).toFixed(2)}%`;
      document.getElementById("log-sub").textContent = `a ${x} min de viaje`;
      const cx = sx(x), cy = sy(p);
      vLine.setAttribute("x1", String(cx));
      vLine.setAttribute("x2", String(cx));
      dot.setAttribute("cx", String(cx));
      dot.setAttribute("cy", String(cy));
    };
    slider.addEventListener("input", update);
    update();
  }

  // ---------- LÁMINA 6: EXPONENCIAL ----------
  function initExponencial() {
    const wrap = document.getElementById("exponential-chart");
    const coef = D.exponencial.coeficientes;
    const sm = D.exponencial.smearing;
    const geo = (x) => Math.exp(coef.intercepto + coef.pendiente * (x / 10));
    const corr = (x) => geo(x) * sm;

    const W = 680, H = 310;
    const pad = { l: 52, r: 22, t: 20, b: 42 };
    const pw = W - pad.l - pad.r;
    const ph = H - pad.t - pad.b;
    const yMax = 80;
    const sx = (x) => pad.l + ((x - 1) / 119) * pw;
    const sy = (y) => pad.t + ph - (y / yMax) * ph;

    const svg = svgEl("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": "Regresión exponencial" });

    [0, 20, 40, 60, 80].forEach((v) => {
      const py = sy(v);
      svg.appendChild(svgEl("line", { x1: pad.l, x2: W - pad.r, y1: py, y2: py, stroke: "#E2DDD4", "stroke-width": 1 }));
      svg.appendChild(svgEl("text", { x: pad.l - 10, y: py + 4, "text-anchor": "end", fill: "#666B70", "font-size": 12 }, `Bs ${v}`));
    });

    [1, 30, 60, 90, 120].forEach((m) => {
      svg.appendChild(svgEl("text", { x: sx(m), y: H - 16, "text-anchor": "middle", fill: "#666B70", "font-size": 12 }, `${m}m`));
    });

    // Puntos reales n = 30
    D.exponencial.puntos.forEach((pt) => {
      svg.appendChild(svgEl("circle", {
        cx: sx(pt.x), cy: sy(pt.y), r: 4.5,
        fill: "#2F343A", opacity: "0.45"
      }));
    });

    // Curvas geométrica y corregida por smearing
    let pGeo = "", pCorr = "";
    for (let x = 1; x <= 120; x += 1) {
      const gx = sx(x).toFixed(2);
      const gy = sy(geo(x)).toFixed(2);
      const cy = sy(corr(x)).toFixed(2);
      pGeo += (x === 1 ? `M ${gx} ${gy}` : ` L ${gx} ${gy}`);
      pCorr += (x === 1 ? `M ${gx} ${cy}` : ` L ${gx} ${cy}`);
    }
    svg.appendChild(svgEl("path", { d: pGeo, fill: "none", stroke: "#2F343A", "stroke-width": 2.8 }));
    svg.appendChild(svgEl("path", { d: pCorr, fill: "none", stroke: "#B86B4B", "stroke-width": 2.8, "stroke-dasharray": "7 5" }));

    const vLine = svgEl("line", { x1: sx(40), x2: sx(40), y1: pad.t, y2: pad.t + ph, stroke: "#666B70", "stroke-width": 1.4, "stroke-dasharray": "4 4" });
    const dotGeo = svgEl("circle", { cx: sx(40), cy: sy(geo(40)), r: 6.5, fill: "#2F343A", stroke: "#FFFFFF", "stroke-width": 2 });
    const dotCorr = svgEl("circle", { cx: sx(40), cy: sy(corr(40)), r: 7, fill: "#B86B4B", stroke: "#FFFFFF", "stroke-width": 2 });
    svg.appendChild(vLine);
    svg.appendChild(dotGeo);
    svg.appendChild(dotCorr);

    wrap.replaceChildren(svg);

    document.getElementById("exp-chg").textContent = `+${D.exponencial.cambio_10min_porcentaje.toFixed(2)}%`;
    document.getElementById("exp-r2").textContent = `${D.exponencial.r2_log.toFixed(4)} · ${coef.p_pendiente.toFixed(3)}`;

    const slider = document.getElementById("exp-slider");
    const update = () => {
      const x = Number(slider.value);
      const g = geo(x), c = corr(x);
      document.getElementById("exp-x-label").textContent = `${x} min`;
      document.getElementById("exp-pred-geo").textContent = `Bs ${g.toFixed(2)}`;
      document.getElementById("exp-pred-corr").textContent = `Bs ${c.toFixed(2)}`;
      const cx = sx(x);
      vLine.setAttribute("x1", String(cx));
      vLine.setAttribute("x2", String(cx));
      dotGeo.setAttribute("cx", String(cx));
      dotGeo.setAttribute("cy", String(sy(g)));
      dotCorr.setAttribute("cx", String(cx));
      dotCorr.setAttribute("cy", String(sy(c)));
    };
    slider.addEventListener("input", update);
    update();
  }

  initNav();
  initAudit();
  initDescriptiva();
  initProbabilidades();
  initLogistica();
  initExponencial();
  goTo(0);
})();
