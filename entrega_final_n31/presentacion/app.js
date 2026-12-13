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
  const tooltip = document.getElementById("chart-tooltip");

  let current = 0;

  function svgEl(tag, attrs = {}, text = null) {
    const el = document.createElementNS(NS, tag);
    for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, String(v));
    if (text !== null) el.textContent = text;
    return el;
  }

  function pct(v) {
    return `${Number(v).toFixed(2)}%`;
  }

  function showTip(html, evt) {
    if (!tooltip) return;
    tooltip.innerHTML = html;
    tooltip.hidden = false;
    const x = Math.min(window.innerWidth - 245, evt.clientX + 14);
    const y = Math.max(12, evt.clientY - 18);
    tooltip.style.left = `${x}px`;
    tooltip.style.top = `${y}px`;
  }

  function hideTip() {
    if (tooltip) tooltip.hidden = true;
  }

  function animateBars(slide) {
    slide.querySelectorAll(".bar-fill").forEach((bar) => {
      const target = bar.dataset.width || "0";
      bar.style.width = "0%";
      requestAnimationFrame(() => requestAnimationFrame(() => {
        bar.style.width = `${target}%`;
      }));
    });
  }

  function goTo(idx) {
    const next = Math.max(0, Math.min(slides.length - 1, idx));
    slides.forEach((s, i) => s.classList.toggle("active", i === next));
    dotsEl.querySelectorAll(".nav-dot").forEach((d, i) => d.classList.toggle("active", i === next));
    current = next;
    countEl.textContent = String(next + 1);
    progressEl.style.width = `${((next + 1) / slides.length) * 100}%`;
    hideTip();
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
      const tag = e.target && e.target.tagName;
      if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") return;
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
      } else if (e.key.toLowerCase() === "n") {
        document.body.classList.toggle("show-notes");
      } else if (e.key === "Escape") {
        closeCleaningModal();
      }
    });
  }

  // ---------- Lámina 2: mapa de anillos ----------
  function ordinalRing(cat) {
    return typeof cat === "number" ? `Anillo ${cat}` : "Fuera de los anillos";
  }

  function initRingMap() {
    const wrap = document.getElementById("ring-map");
    if (!wrap) return;
    const freq = D.frecuencias.anillo;
    const byCat = new Map(freq.map((r) => [String(r.categoria), r]));
    const maxFi = Math.max(...freq.map((r) => r.fi));

    const W = 620, H = 470;
    const cx = 292, cy = 232;
    const svg = svgEl("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": "Mapa esquemático de anillos de Santa Cruz" });

    // Marco exterior: fuera de los anillos
    const out = byCat.get("Fuera de los anillos");
    const outer = svgEl("rect", {
      x: 18, y: 18, width: 548, height: 424, rx: 30,
      fill: "rgba(255,255,255,0.30)", stroke: "#B9B1A4", "stroke-width": 2.4,
      "stroke-dasharray": "8 7", class: "ring-hit", "data-cat": "Fuera de los anillos"
    });
    svg.appendChild(outer);
    svg.appendChild(svgEl("text", { x: 48, y: 48, class: "ring-label" }, "Fuera de los anillos"));

    const radii = [25, 47, 69, 91, 113, 135, 157, 179, 201];
    const ringColors = ["#E3DCD1", "#DCD4C8", "#D4CBBE", "#CCC2B4", "#C3B8A9", "#B8AC98", "#AB9E89", "#9B8E7B", "#877B6A"];
    const ringEls = [];

    for (let ring = 9; ring >= 1; ring -= 1) {
      const rec = byCat.get(String(ring));
      const intensity = rec ? rec.fi / maxFi : 0;
      const c = svgEl("circle", {
        cx, cy, r: radii[ring - 1],
        fill: "none", stroke: ringColors[ring - 1], "stroke-width": 17,
        opacity: 0.58 + intensity * 0.34,
        class: "ring-hit", "data-cat": String(ring)
      });
      ringEls.push(c);
      svg.appendChild(c);
    }

    // Centro histórico / referencia
    svg.appendChild(svgEl("circle", { cx, cy, r: 12, fill: "#FFFFFF", stroke: "#2F343A", "stroke-width": 2 }));
    svg.appendChild(svgEl("text", { x: cx, y: cy + 29, "text-anchor": "middle", class: "ring-label" }, "Centro"));

    // FICCT en el segundo anillo (esquemático)
    const campusA = -0.72;
    const campusX = cx + Math.cos(campusA) * radii[1];
    const campusY = cy + Math.sin(campusA) * radii[1];
    svg.appendChild(svgEl("circle", { cx: campusX, cy: campusY, r: 8, fill: "#B86B4B", stroke: "#FFFFFF", "stroke-width": 3 }));
    svg.appendChild(svgEl("text", { x: campusX + 12, y: campusY - 10, class: "ring-label", fill: "#B86B4B" }, "FICCT · 2.º"));

    // Etiquetas de anillos en el eje superior
    for (let ring = 1; ring <= 9; ring += 1) {
      svg.appendChild(svgEl("text", {
        x: cx + 5, y: cy - radii[ring - 1] + 4,
        class: "ring-label"
      }, `${ring}.º`));
    }

    // Puntos de estudiantes sobre cada anillo, determinísticos y proporcionales a fi.
    freq.forEach((rec) => {
      const isOut = String(rec.categoria) === "Fuera de los anillos";
      for (let i = 0; i < rec.fi; i += 1) {
        let px, py;
        if (isOut) {
          const side = i % 4;
          const q = (i + 1) / (rec.fi + 1);
          if (side === 0) { px = 36 + q * 500; py = 32; }
          else if (side === 1) { px = 548; py = 48 + q * 360; }
          else if (side === 2) { px = 70 + q * 460; py = 426; }
          else { px = 32; py = 60 + q * 340; }
        } else {
          const ring = Number(rec.categoria);
          const angle = -Math.PI / 2 + (i + 1) * (Math.PI * 2 / (rec.fi + 1)) + ring * 0.19;
          px = cx + Math.cos(angle) * radii[ring - 1];
          py = cy + Math.sin(angle) * radii[ring - 1];
        }
        svg.appendChild(svgEl("circle", { cx: px.toFixed(1), cy: py.toFixed(1), r: 3.5, class: "ring-student" }));
      }
    });

    function select(cat) {
      const rec = byCat.get(String(cat));
      if (!rec) return;
      document.getElementById("ring-name").textContent = ordinalRing(rec.categoria);
      document.getElementById("ring-count").textContent = `${rec.fi} estudiante${rec.fi === 1 ? "" : "s"}`;
      document.getElementById("ring-share").textContent = `${pct(rec.porcentaje)} de n = 31`;
      svg.querySelectorAll(".ring-hit").forEach((el) => el.classList.toggle("selected", el.dataset.cat === String(cat)));
      svg.querySelectorAll(".ring-hit").forEach((el) => {
        if (el.dataset.cat === String(cat)) el.setAttribute("stroke", "#B86B4B");
        else if (el.dataset.cat === "Fuera de los anillos") el.setAttribute("stroke", "#B9B1A4");
        else el.setAttribute("stroke", ringColors[Number(el.dataset.cat) - 1]);
      });
    }

    svg.querySelectorAll(".ring-hit").forEach((el) => {
      el.addEventListener("mouseenter", () => select(el.dataset.cat));
      el.addEventListener("click", () => select(el.dataset.cat));
    });

    wrap.replaceChildren(svg);
    select("3");
  }

  // ---------- Modal de limpieza ----------
  function closeCleaningModal() {
    const modal = document.getElementById("cleaning-modal");
    if (!modal) return;
    modal.classList.remove("open");
    modal.setAttribute("aria-hidden", "true");
  }

  function initCleaningModal() {
    const modal = document.getElementById("cleaning-modal");
    const openBtn = document.getElementById("open-cleaning");
    const tableWrap = document.getElementById("cleaning-table");
    if (!modal || !openBtn || !tableWrap) return;

    const rows = [...D.limpieza].sort((a, b) => a.id - b.id || String(a.variable).localeCompare(String(b.variable)));
    const table = document.createElement("table");
    table.innerHTML = `
      <thead><tr><th>ID</th><th>Variable</th><th>Original</th><th>Usado</th><th>Estado</th><th>Motivo</th></tr></thead>
      <tbody></tbody>`;
    const tbody = table.querySelector("tbody");
    rows.forEach((r) => {
      const tr = document.createElement("tr");
      const cls = r.estado === "CONFIRMAR" ? "status confirmar" : "status";
      tr.innerHTML = `<td>${r.id}</td><td>${r.variable}</td><td>${r.original}</td><td>${r.usado}</td><td><span class="${cls}">${r.estado}</span></td><td>${r.motivo}</td>`;
      tbody.appendChild(tr);
    });
    tableWrap.replaceChildren(table);

    openBtn.addEventListener("click", () => {
      modal.classList.add("open");
      modal.setAttribute("aria-hidden", "false");
    });
    modal.querySelectorAll("[data-close-modal]").forEach((el) => el.addEventListener("click", closeCleaningModal));
  }

  // ---------- Lámina 3: histograma de tiempo ----------
  let histMediaLine = null;
  let histMediaLabel = null;
  let histScaleX = null;

  function initDescriptiva() {
    const wrap = document.getElementById("hist-tiempo");
    if (!wrap) return;
    const W = 680, H = 365;
    const pad = { l: 46, r: 22, t: 24, b: 48 };
    const pw = W - pad.l - pad.r;
    const ph = H - pad.t - pad.b;

    const bins = D.intervalos.tiempo_min;
    const xMin = bins[0].Li;
    const xMax = bins[bins.length - 1].Ls;
    const yMax = Math.max(...bins.map((b) => b.fi)) + 3.2;

    const sx = (x) => pad.l + ((x - xMin) / (xMax - xMin)) * pw;
    const sy = (y) => pad.t + ph - (y / yMax) * ph;
    histScaleX = sx;

    const svg = svgEl("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": "Histograma tiempo de ida" });
    for (let y = 0; y <= yMax; y += 3) {
      const py = sy(y);
      svg.appendChild(svgEl("line", { x1: pad.l, x2: W - pad.r, y1: py, y2: py, stroke: "#E2DDD4", "stroke-width": 1 }));
      svg.appendChild(svgEl("text", { x: pad.l - 10, y: py + 4, "text-anchor": "end", fill: "#666B70", "font-size": 12 }, String(y)));
    }

    bins.forEach((b) => {
      const bx = sx(b.Li) + 3;
      const bw = Math.max(8, sx(b.Ls) - sx(b.Li) - 6);
      const bh = (b.fi / yMax) * ph;
      const by = sy(b.fi);
      const rect = svgEl("rect", {
        x: bx, y: by, width: bw, height: bh, rx: 5,
        fill: "#2F343A", opacity: "0.86", class: "chart-bar"
      });
      rect.addEventListener("mousemove", (evt) => showTip(`<b>${b.intervalo} min</b><br>${b.fi} estudiantes · ${pct(b.porcentaje)}`, evt));
      rect.addEventListener("mouseleave", hideTip);
      svg.appendChild(rect);
      svg.appendChild(svgEl("text", {
        x: bx + bw / 2, y: by - 6, "text-anchor": "middle",
        fill: "#232629", "font-size": 12, "font-weight": 700
      }, String(b.fi)));
      svg.appendChild(svgEl("text", {
        x: sx(b.Li), y: H - 23, "text-anchor": "middle",
        fill: "#666B70", "font-size": 12
      }, String(b.Li)));
    });
    svg.appendChild(svgEl("text", { x: sx(xMax), y: H - 23, "text-anchor": "middle", fill: "#666B70", "font-size": 12 }, String(xMax)));
    svg.appendChild(svgEl("text", { x: pad.l + pw / 2, y: H - 4, "text-anchor": "middle", fill: "#666B70", "font-size": 12 }, "Minutos de ida"));

    const mxMed = sx(D.sensibilidad_tiempo.completo.mediana);
    svg.appendChild(svgEl("line", {
      x1: mxMed, x2: mxMed, y1: pad.t, y2: pad.t + ph,
      stroke: "#232629", "stroke-width": 2.2, "stroke-dasharray": "5 4"
    }));
    svg.appendChild(svgEl("text", {
      x: mxMed + 6, y: pad.t + 14, fill: "#232629", "font-size": 12, "font-weight": 700
    }, "Med 45.00"));

    const mxMean = sx(D.sensibilidad_tiempo.completo.media);
    histMediaLine = svgEl("line", {
      x1: mxMean, x2: mxMean, y1: pad.t, y2: pad.t + ph,
      stroke: "#B86B4B", "stroke-width": 2.7
    });
    histMediaLabel = svgEl("text", {
      x: mxMean - 7, y: pad.t + 32, "text-anchor": "end",
      fill: "#B86B4B", "font-size": 12, "font-weight": 700
    }, "Media 43.15");
    svg.appendChild(histMediaLine);
    svg.appendChild(histMediaLabel);
    wrap.replaceChildren(svg);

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
        histMediaLabel.setAttribute("x", String(key === "completo" ? nx - 7 : nx + 7));
        histMediaLabel.setAttribute("text-anchor", key === "completo" ? "end" : "start");
        histMediaLabel.textContent = `Media ${s.media.toFixed(2)}`;
      }
    };
    buttons.forEach((b) => b.addEventListener("click", () => setMode(b.dataset.sens)));
    setMode("completo");
  }

  // ---------- Lámina 4: gasto, boxplot y frecuencias ----------
  function initGasto() {
    const wrap = document.getElementById("gasto-chart");
    if (!wrap) return;
    const gasto = D.medidas.gasto_bs;
    const bins = D.intervalos.gasto_bs;
    const vals = D.datos.map((r) => Number(r.gasto_bs)).sort((a, b) => a - b);
    const q1 = gasto.Q1, q3 = gasto.Q3, ric = gasto.RIC;
    const upperFence = q3 + 1.5 * ric;
    const lowerFence = q1 - 1.5 * ric;
    const inliers = vals.filter((v) => v >= lowerFence && v <= upperFence);
    const whiskLow = Math.min(...inliers);
    const whiskHigh = Math.max(...inliers);
    const outliers = vals.filter((v) => v < whiskLow || v > whiskHigh);

    const W = 680, H = 375;
    const pad = { l: 46, r: 22, t: 20, b: 42 };
    const histH = 205;
    const boxY = 318;
    const pw = W - pad.l - pad.r;
    const xMax = 78;
    const yMax = Math.max(...bins.map((b) => b.fi)) + 2.5;
    const sx = (x) => pad.l + (x / xMax) * pw;
    const sy = (y) => pad.t + histH - (y / yMax) * histH;

    const svg = svgEl("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": "Histograma y boxplot de gasto semanal" });

    for (let y = 0; y <= yMax; y += 5) {
      const py = sy(y);
      svg.appendChild(svgEl("line", { x1: pad.l, x2: W - pad.r, y1: py, y2: py, stroke: "#E2DDD4", "stroke-width": 1 }));
      svg.appendChild(svgEl("text", { x: pad.l - 9, y: py + 4, "text-anchor": "end", fill: "#666B70", "font-size": 11.5 }, String(y)));
    }

    bins.forEach((b) => {
      const bx = sx(b.Li) + 2.5;
      const bw = Math.max(8, sx(b.Ls) - sx(b.Li) - 5);
      const by = sy(b.fi);
      const bh = sy(0) - by;
      const rect = svgEl("rect", { x: bx, y: by, width: bw, height: bh, rx: 4, fill: "#2F343A", opacity: 0.84, class: "chart-bar" });
      rect.addEventListener("mousemove", (evt) => showTip(`<b>${b.intervalo} Bs</b><br>${b.fi} estudiantes · ${pct(b.porcentaje)}`, evt));
      rect.addEventListener("mouseleave", hideTip);
      svg.appendChild(rect);
      svg.appendChild(svgEl("text", { x: bx + bw / 2, y: by - 5, "text-anchor": "middle", fill: "#232629", "font-size": 11, "font-weight": 700 }, String(b.fi)));
    });

    [0, 13, 26, 39, 52, 65, 78].forEach((x) => {
      svg.appendChild(svgEl("text", { x: sx(x), y: 255, "text-anchor": "middle", fill: "#666B70", "font-size": 11 }, String(x)));
    });
    svg.appendChild(svgEl("text", { x: pad.l + pw / 2, y: H - 4, "text-anchor": "middle", fill: "#666B70", "font-size": 12 }, "Bolivianos por semana"));

    // Media y mediana sobre el histograma
    const xMean = sx(gasto.media), xMed = sx(gasto.mediana);
    svg.appendChild(svgEl("line", { x1: xMean, x2: xMean, y1: pad.t, y2: pad.t + histH, stroke: "#B86B4B", "stroke-width": 2.5 }));
    svg.appendChild(svgEl("line", { x1: xMed, x2: xMed, y1: pad.t, y2: pad.t + histH, stroke: "#232629", "stroke-width": 2.1, "stroke-dasharray": "5 4" }));
    svg.appendChild(svgEl("text", { x: xMean + 6, y: pad.t + 14, fill: "#B86B4B", "font-size": 11.5, "font-weight": 700 }, "Media 18.16"));
    svg.appendChild(svgEl("text", { x: xMed + 5, y: pad.t + 31, fill: "#232629", "font-size": 11.5, "font-weight": 700 }, "Med 10"));

    // Boxplot horizontal interactivo con valores reales
    const boxTop = boxY - 22, boxBottom = boxY + 22;
    svg.appendChild(svgEl("line", { x1: pad.l, x2: W - pad.r, y1: 278, y2: 278, stroke: "#E2DDD4", "stroke-width": 1 }));
    svg.appendChild(svgEl("text", { x: pad.l, y: 292, fill: "#666B70", "font-size": 11.5, "font-weight": 700 }, "Boxplot Tukey"));

    const whisk = svgEl("line", { x1: sx(whiskLow), x2: sx(whiskHigh), y1: boxY, y2: boxY, stroke: "#2F343A", "stroke-width": 2.4 });
    whisk.addEventListener("mousemove", (evt) => showTip(`<b>Bigotes</b><br>mínimo ${whiskLow} Bs · máximo no atípico ${whiskHigh} Bs`, evt));
    whisk.addEventListener("mouseleave", hideTip);
    svg.appendChild(whisk);
    [whiskLow, whiskHigh].forEach((v) => svg.appendChild(svgEl("line", { x1: sx(v), x2: sx(v), y1: boxY - 17, y2: boxY + 17, stroke: "#2F343A", "stroke-width": 2.4 })));

    const box = svgEl("rect", {
      x: sx(q1), y: boxTop, width: sx(q3) - sx(q1), height: boxBottom - boxTop,
      rx: 5, fill: "#FFFFFF", stroke: "#2F343A", "stroke-width": 2.3
    });
    box.addEventListener("mousemove", (evt) => showTip(`<b>Caja central</b><br>Q1 ${q1.toFixed(1)} · mediana ${gasto.mediana.toFixed(1)} · Q3 ${q3.toFixed(1)} Bs`, evt));
    box.addEventListener("mouseleave", hideTip);
    svg.appendChild(box);
    svg.appendChild(svgEl("line", { x1: xMed, x2: xMed, y1: boxTop, y2: boxBottom, stroke: "#B86B4B", "stroke-width": 3 }));

    outliers.forEach((v, idx) => {
      const dot = svgEl("circle", { cx: sx(v), cy: boxY + ((idx % 2) ? -4 : 4), r: 4.6, fill: "#B86B4B", opacity: 0.88 });
      dot.addEventListener("mousemove", (evt) => showTip(`<b>Valor atípico real</b><br>${v.toFixed(1)} Bs`, evt));
      dot.addEventListener("mouseleave", hideTip);
      svg.appendChild(dot);
    });

    [
      [whiskLow, "0"], [q1, "Q1 6.5"], [gasto.mediana, "10"], [q3, "Q3 22"], [whiskHigh, "45"]
    ].forEach(([v, lab]) => {
      svg.appendChild(svgEl("text", { x: sx(v), y: boxY + 40, "text-anchor": "middle", fill: "#666B70", "font-size": 10.5 }, lab));
    });

    wrap.replaceChildren(svg);

    const details = {
      micro: ["Micro o bus", "28 de 31 respuestas concentran el modo principal."],
      insat: ["Insatisfacción 1–3", "25 de 31 respuestas quedan por debajo de satisfecho."],
      trafico: ["Tráfico alto / muy alto", "14 de 31 perciben tráfico alto o muy alto."]
    };
    document.querySelectorAll(".freq-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll(".freq-btn").forEach((b) => b.classList.toggle("active", b === btn));
        const [title, text] = details[btn.dataset.freq];
        const out = document.getElementById("freq-readout");
        out.querySelector("b").textContent = title;
        out.querySelector("p").textContent = text;
      });
    });
  }

  // ---------- Lámina 5: matriz y Bayes ----------
  function initProbabilidades() {
    const rowsOrder = ["Micro o bus", "Trufi", "Moto propia", "Otro"];
    const matrixMap = {};
    rowsOrder.forEach((r) => { matrixMap[r] = { Si: 0, No: 0 }; });
    D.tablas.transporte_tardanza.forEach((item) => {
      if (matrixMap[item.transporte]) matrixMap[item.transporte][item.tarde] = item.Freq;
    });

    const wrap = document.getElementById("contingency-matrix");
    if (!wrap) return;
    const table = document.createElement("table");
    table.className = "matrix-table";
    table.innerHTML = `
      <thead><tr><th>Transporte</th><th>Sí</th><th>No</th><th>Total</th></tr></thead>
      <tbody></tbody>`;
    const tbody = table.querySelector("tbody");
    rowsOrder.forEach((tr) => {
      const si = matrixMap[tr].Si;
      const no = matrixMap[tr].No;
      const row = document.createElement("tr");
      row.innerHTML = `
        <td class="row-label">${tr}</td>
        <td data-row="${tr}" data-col="Si">${si}</td>
        <td data-row="${tr}" data-col="No">${no}</td>
        <td class="row-total" data-row="${tr}" data-col="Total">${si + no}</td>`;
      tbody.appendChild(row);
    });
    const totalRow = document.createElement("tr");
    totalRow.innerHTML = `
      <td class="row-label">Total</td>
      <td class="col-total" data-row="Total" data-col="Si">22</td>
      <td class="col-total" data-row="Total" data-col="No">9</td>
      <td class="col-total" data-row="Total" data-col="Total">31</td>`;
    tbody.appendChild(totalRow);
    wrap.replaceChildren(table);

    const cells = Array.from(table.querySelectorAll("td[data-row]"));
    const dataCell = (cell) => cell.dataset.row !== "Total" && (cell.dataset.col === "Si" || cell.dataset.col === "No");

    const steps = [
      {
        key: "P(A): tarde", short: "P(A)", label: "P(A) · tardanza en el mes",
        explain: "22 / 31 encuestados reportaron tardanza.",
        formula: "P(A) = 22/31 = 70.97%",
        num: (r, c) => c === "Si", den: () => true
      },
      {
        key: "P(B): micro", short: "P(B)", label: "P(B) · uso de micro o bus",
        explain: "28 / 31 se movilizan en micro o bus.",
        formula: "P(B) = 28/31 = 90.32%",
        num: (r) => r === "Micro o bus", den: () => true
      },
      {
        key: "P(A y B)", short: "P(A ∩ B)", label: "P(A ∩ B) · tardanza y micro",
        explain: "21 / 31 cumplen ambas condiciones.",
        formula: "P(A ∩ B) = 21/31 = 67.74%",
        num: (r, c) => r === "Micro o bus" && c === "Si", den: () => true
      },
      {
        key: "P(A o B)", short: "P(A ∪ B)", label: "P(A ∪ B) · tardanza o micro",
        explain: "29 / 31 están en la unión de eventos.",
        formula: "P(A ∪ B) = 22/31 + 28/31 − 21/31 = 29/31",
        num: (r, c) => r === "Micro o bus" || c === "Si", den: () => true
      },
      {
        key: "P(A dado B)", short: "P(A | B)", label: "P(A | B) · tardanza dado micro",
        explain: "21 / 28 usuarios de micro o bus.",
        formula: "P(A|B) = 21/28 = 75.00%",
        num: (r, c) => r === "Micro o bus" && c === "Si",
        den: (r) => r === "Micro o bus"
      },
      {
        key: "P(B dado A)", short: "P(B | A)", label: "P(B | A) · micro dado tardanza",
        explain: "21 / 22 tardanzas ocurrieron en micro o bus.",
        formula: "P(B|A) = 21/22 = 95.45%",
        num: (r, c) => r === "Micro o bus" && c === "Si",
        den: (r, c) => c === "Si"
      },
      {
        key: "P(A dado B)", short: "Bayes", label: "Comprobación exacta de Bayes",
        explain: "El resultado vuelve a 21 / 28 sin redondeo previo.",
        formula: "P(A|B) = (21/22 × 22/31) ÷ 28/31 = 21/28 = 75.00%",
        num: (r, c) => r === "Micro o bus" && c === "Si",
        den: (r) => r === "Micro o bus"
      }
    ];

    const btnWrap = document.getElementById("prob-buttons");
    function selectStep(idx) {
      const st = steps[idx];
      const pObj = D.probabilidades[st.key];
      btnWrap.querySelectorAll(".prob-btn").forEach((b, i) => b.classList.toggle("active", i === idx));
      document.getElementById("prob-label").textContent = st.label;
      document.getElementById("prob-value").textContent = pct(pObj.porcentaje);
      document.getElementById("prob-explain").textContent = st.explain;
      document.getElementById("bayes-line").textContent = st.formula;

      cells.forEach((cell) => {
        cell.classList.remove("hl-num", "hl-den");
        if (!dataCell(cell)) return;
        const r = cell.dataset.row;
        const c = cell.dataset.col;
        if (st.num(r, c)) cell.classList.add("hl-num");
        else if (st.den(r, c)) cell.classList.add("hl-den");
      });
    }

    steps.forEach((st, idx) => {
      const pObj = D.probabilidades[st.key];
      const btn = document.createElement("button");
      btn.className = "prob-btn";
      btn.type = "button";
      btn.innerHTML = `<span>${st.short}</span><strong>${pct(pObj.porcentaje)}</strong>`;
      btn.addEventListener("click", () => selectStep(idx));
      btnWrap.appendChild(btn);
    });

    cells.forEach((cell) => {
      if (!dataCell(cell)) return;
      cell.style.cursor = "pointer";
      cell.addEventListener("click", () => {
        const r = cell.dataset.row;
        const c = cell.dataset.col;
        if (r === "Micro o bus" && c === "Si") selectStep(6);
        else if (r === "Micro o bus") selectStep(1);
        else if (c === "Si") selectStep(0);
        else selectStep(3);
      });
    });

    selectStep(4);
  }

  // ---------- Utilidades para curvas ----------
  function drawAxisText(svg, x, y, text, anchor = "middle") {
    svg.appendChild(svgEl("text", { x, y, "text-anchor": anchor, fill: "#666B70", "font-size": 11.5 }, text));
  }

  // ---------- Lámina 6: logística ----------
  function initLogistica() {
    const wrap = document.getElementById("logistic-chart");
    if (!wrap) return;
    const coef = D.logistica.coeficientes;
    const predict = (x) => 1 / (1 + Math.exp(-(coef.intercepto + coef.pendiente * (x / 10))));

    const W = 680, H = 282;
    const pad = { l: 50, r: 20, t: 16, b: 38 };
    const pw = W - pad.l - pad.r;
    const ph = H - pad.t - pad.b;
    const sx = (x) => pad.l + ((x - 1) / 119) * pw;
    const sy = (p) => pad.t + ph - p * ph;

    const svg = svgEl("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": "Regresión logística" });
    [0, 0.25, 0.5, 0.75, 1].forEach((p) => {
      const py = sy(p);
      svg.appendChild(svgEl("line", { x1: pad.l, x2: W - pad.r, y1: py, y2: py, stroke: "#E2DDD4", "stroke-width": 1 }));
      drawAxisText(svg, pad.l - 9, py + 4, `${Math.round(p * 100)}%`, "end");
    });
    [1, 30, 60, 90, 120].forEach((m) => drawAxisText(svg, sx(m), H - 15, `${m}m`));

    let dPath = "";
    for (let x = 1; x <= 120; x += 1) {
      const px = sx(x).toFixed(2), py = sy(predict(x)).toFixed(2);
      dPath += (x === 1 ? `M ${px} ${py}` : ` L ${px} ${py}`);
    }
    svg.appendChild(svgEl("path", { d: dPath, fill: "none", stroke: "#2F343A", "stroke-width": 3 }));

    D.logistica.puntos.forEach((pt, idx) => {
      const jitter = ((idx % 5) - 2) * 0.014;
      const pyVal = Math.max(0.02, Math.min(0.98, pt.y === 1 ? 0.94 + jitter : 0.06 + jitter));
      const dot = svgEl("circle", {
        cx: sx(pt.x), cy: sy(pyVal), r: 4.2,
        fill: pt.y === 1 ? "#2F343A" : "#FFFFFF",
        stroke: "#2F343A", "stroke-width": 1.5, opacity: "0.76"
      });
      dot.addEventListener("mousemove", (evt) => showTip(`<b>ID ${pt.id}</b><br>${pt.x} min · tardanza: ${pt.y ? "Sí" : "No"}`, evt));
      dot.addEventListener("mouseleave", hideTip);
      svg.appendChild(dot);
    });

    const vLine = svgEl("line", { x1: sx(45), x2: sx(45), y1: pad.t, y2: pad.t + ph, stroke: "#B86B4B", "stroke-width": 1.6, "stroke-dasharray": "4 4" });
    const dot = svgEl("circle", { cx: sx(45), cy: sy(predict(45)), r: 7, fill: "#B86B4B", stroke: "#FFFFFF", "stroke-width": 2.2 });
    svg.appendChild(vLine);
    svg.appendChild(dot);
    wrap.replaceChildren(svg);

    document.getElementById("log-or").textContent = coef.razon_odds.toFixed(3);
    const slider = document.getElementById("log-slider");
    const update = () => {
      const x = Number(slider.value);
      const p = predict(x);
      document.getElementById("log-x-label").textContent = `${x} min`;
      document.getElementById("log-pred").textContent = pct(p * 100);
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

  // ---------- Lámina 7: exponencial ----------
  function initExponencial() {
    const wrap = document.getElementById("exponential-chart");
    if (!wrap) return;
    const coef = D.exponencial.coeficientes;
    const sm = D.exponencial.smearing;
    const geo = (x) => Math.exp(coef.intercepto + coef.pendiente * (x / 10));
    const corr = (x) => geo(x) * sm;

    const W = 680, H = 282;
    const pad = { l: 52, r: 20, t: 16, b: 38 };
    const pw = W - pad.l - pad.r;
    const ph = H - pad.t - pad.b;
    const yMax = 80;
    const sx = (x) => pad.l + ((x - 1) / 119) * pw;
    const sy = (y) => pad.t + ph - (y / yMax) * ph;

    const svg = svgEl("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": "Regresión exponencial" });
    [0, 20, 40, 60, 80].forEach((v) => {
      const py = sy(v);
      svg.appendChild(svgEl("line", { x1: pad.l, x2: W - pad.r, y1: py, y2: py, stroke: "#E2DDD4", "stroke-width": 1 }));
      drawAxisText(svg, pad.l - 9, py + 4, `Bs ${v}`, "end");
    });
    [1, 30, 60, 90, 120].forEach((m) => drawAxisText(svg, sx(m), H - 15, `${m}m`));

    D.exponencial.puntos.forEach((pt) => {
      const dot = svgEl("circle", { cx: sx(pt.x), cy: sy(pt.y), r: 4.2, fill: "#2F343A", opacity: "0.46" });
      dot.addEventListener("mousemove", (evt) => showTip(`<b>ID ${pt.id}</b><br>${pt.x} min · Bs ${pt.y}`, evt));
      dot.addEventListener("mouseleave", hideTip);
      svg.appendChild(dot);
    });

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

  // ---------- Lámina 8: código real ----------
  function initCodeTabs() {
    const snippets = {
      glm: `# n = 31 · Y: llegó tarde al menos una vez
m <- stats::glm(
  evento ~ tiempo10,
  data = z,
  family = binomial(link = "logit")
)

# logit(p) = 0.76485 + 0.03030·(X/10)
# OR(10 min) = 1.0308 · p = 0.821`,
      lm: `# n = 30 · excluye gasto = 0
m <- stats::lm(
  log(gasto_bs) ~ tiempo10,
  data = ze
)

# +14.22% por cada 10 min
# R² log = 0.1707 · p = 0.0232`,
      quantile: `quantile(
  x,
  c(.25, .75, .9),
  type = 7,
  names = FALSE
)

# tiempo Q1 = 17.5 · Q3 = 60.0
# gasto  Q1 =  6.5 · Q3 = 22.0`,
      shiny: `fileInput("csv", "Selecciona el CSV")

observeEvent(input$ejecutar, {
  # lee CSV · limpia · calcula · renderiza
})

downloadHandler(
  filename = ...,
  content = ...
)`
    };
    const pre = document.getElementById("code-snippet");
    if (!pre) return;
    pre.querySelector("code").textContent = snippets.glm;
    document.querySelectorAll(".code-tab").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll(".code-tab").forEach((b) => b.classList.toggle("active", b === btn));
        pre.querySelector("code").textContent = snippets[btn.dataset.code] || snippets.glm;
      });
    });
  }

  initNav();
  initRingMap();
  initCleaningModal();
  initDescriptiva();
  initGasto();
  initProbabilidades();
  initLogistica();
  initExponencial();
  initCodeTabs();
  goTo(0);
})();
