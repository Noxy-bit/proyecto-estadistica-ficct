#!/usr/bin/env python3
"""Genera Presentacion_Transporte_FICCT_MAT202_SC.pptx (16:9) con estética blanco/crema/plomo.

Lee exclusivamente los datos verificados de entrega_final_n31/salidas_verificadas/tablas/ (n = 31).
"""

from __future__ import annotations

import csv
import math
import statistics
import tempfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

BASE = Path(__file__).resolve().parents[1]
TABLAS = BASE / "salidas_verificadas" / "tablas"
OUT = Path(__file__).resolve().parent
ASSETS = OUT / "assets"
PPTX_PATH = OUT / "Presentacion_Transporte_FICCT_MAT202_SC.pptx"

# Paleta editorial estricta
C_BG = RGBColor(0xF6, 0xF2, 0xEB)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_BORDER = RGBColor(0xE2, 0xDD, 0xD4)
C_INK = RGBColor(0x23, 0x26, 0x29)
C_MUTED = RGBColor(0x66, 0x6B, 0x70)
C_GRAPHITE = RGBColor(0x2F, 0x34, 0x3A)
C_ACCENT = RGBColor(0xB8, 0x6B, 0x4B)
C_ACCENT_TINT = RGBColor(0xF5, 0xEB, 0xE6)

HEX_BG = "#F6F2EB"
HEX_WHITE = "#FFFFFF"
HEX_BORDER = "#E2DDD4"
HEX_INK = "#232629"
HEX_MUTED = "#666B70"
HEX_GRAPHITE = "#2F343A"
HEX_ACCENT = "#B86B4B"

FONT = "DejaVu Sans"


def leer_csv(nombre: str) -> list[dict[str, str]]:
    with (TABLAS / nombre).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_data():
    datos = leer_csv("01_datos_preparados.csv")
    tiempos = [float(r["tiempo_min"]) for r in datos]
    tiempos_29 = [float(r["tiempo_min"]) for r in datos if int(r["id"]) not in (2, 16)]
    intervalos_t = leer_csv("intervalos_tiempo_min.csv")
    cruce = leer_csv("05_transporte_y_tardanza.csv")
    probs = {r["evento"]: r for r in leer_csv("07_probabilidades.csv")}
    log_c = {r["termino"]: r for r in leer_csv("regresion_logistica_coeficientes.csv")}
    log_pts = leer_csv("regresion_logistica_ajuste_muestra.csv")
    exp_c = {r["termino"]: r for r in leer_csv("regresion_exponencial_coeficientes.csv")}
    exp_diag = leer_csv("regresion_exponencial_diagnostico.csv")
    freq_trans = {r["categoria"]: float(r["porcentaje"]) for r in leer_csv("frecuencias_transporte.csv")}
    freq_sat = leer_csv("frecuencias_satisfaccion.csv")
    insat = sum(float(r["porcentaje"]) for r in freq_sat if r["categoria"].startswith(("1 =", "2 =", "3 =")))

    datos_id = {int(r["id"]): r for r in datos}
    residuos = [float(r["residuo_log"]) for r in exp_diag]
    smearing = sum(math.exp(x) for x in residuos) / len(residuos)
    log_y = [math.log(float(r["gasto"])) for r in exp_diag]
    mean_ly = sum(log_y) / len(log_y)
    r2_log = 1 - sum(x * x for x in residuos) / sum((y - mean_ly) ** 2 for y in log_y)

    return {
        "n": len(datos),
        "tiempos": tiempos,
        "tiempos_29": tiempos_29,
        "intervalos_t": intervalos_t,
        "cruce": cruce,
        "probs": probs,
        "log_b0": float(log_c["(Intercept)"]["Estimate"]),
        "log_b1": float(log_c["tiempo10"]["Estimate"]),
        "log_p": float(log_c["tiempo10"]["Pr(>|z|)"]),
        "log_or": float(log_c["tiempo10"]["razon_odds"]),
        "log_pts": [(float(datos_id[int(r["id"])]["tiempo_min"]), int(r["observado"])) for r in log_pts],
        "exp_b0": float(exp_c["(Intercept)"]["Estimate"]),
        "exp_b1": float(exp_c["tiempo10"]["Estimate"]),
        "exp_p": float(exp_c["tiempo10"]["Pr(>|t|)"]),
        "exp_pts": [(float(datos_id[int(r["id"])]["tiempo_min"]), float(r["gasto"])) for r in exp_diag],
        "smearing": smearing,
        "r2_log": r2_log,
        "micro_pct": freq_trans["Micro o bus"],
        "insat_pct": insat,
    }


def make_charts(d, tmpdir: Path) -> dict[str, Path]:
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "axes.edgecolor": HEX_BORDER,
        "axes.linewidth": 1.0,
        "text.color": HEX_INK,
        "axes.labelcolor": HEX_MUTED,
        "xtick.color": HEX_MUTED,
        "ytick.color": HEX_MUTED,
    })

    paths = {}

    # 1. Histograma tiempo_min
    fig, ax = plt.subplots(figsize=(7.2, 4.1), dpi=300)
    fig.patch.set_facecolor(HEX_WHITE)
    ax.set_facecolor(HEX_WHITE)
    bins = d["intervalos_t"]
    lefts = [float(b["Li"]) for b in bins]
    widths = [float(b["Ls"]) - float(b["Li"]) - 1.6 for b in bins]
    heights = [int(b["fi"]) for b in bins]
    bars = ax.bar(lefts, heights, width=widths, align="edge", color=HEX_GRAPHITE, alpha=0.88, edgecolor="none", zorder=3)
    for rect, h in zip(bars, heights):
        ax.text(rect.get_x() + rect.get_width() / 2, h + 0.25, str(h), ha="center", va="bottom", fontsize=9.5, fontweight="bold", color=HEX_INK)
    m31 = statistics.fmean(d["tiempos"])
    med = statistics.median(d["tiempos"])
    ax.axvline(m31, color=HEX_ACCENT, linewidth=2.3, zorder=4, label=f"Media n=31 ({m31:.2f} min)")
    ax.axvline(med, color=HEX_INK, linewidth=2.0, linestyle="--", zorder=4, label=f"Mediana ({med:.2f} min)")
    ax.set_ylim(0, max(heights) + 2.2)
    ax.set_xlim(0, 123)
    ax.set_xlabel("Minutos de ida (Sturges k = 6)", fontsize=10)
    ax.set_ylabel("Estudiantes", fontsize=10)
    ax.grid(axis="y", color=HEX_BORDER, linewidth=0.8, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=False, fontsize=9, loc="upper right")
    p1 = tmpdir / "hist_tiempo.png"
    fig.savefig(p1, dpi=300, bbox_inches="tight", facecolor=HEX_WHITE)
    plt.close(fig)
    paths["hist"] = p1

    # 2. Logística
    fig, ax = plt.subplots(figsize=(7.4, 4.0), dpi=300)
    fig.patch.set_facecolor(HEX_WHITE)
    ax.set_facecolor(HEX_WHITE)
    xs = np.linspace(1, 120, 200)
    ps = 1.0 / (1.0 + np.exp(-(d["log_b0"] + d["log_b1"] * (xs / 10.0))))
    for idx, (px, py) in enumerate(d["log_pts"]):
        jit = ((idx % 5) - 2) * 0.014
        yy = max(0.02, min(0.98, (0.94 if py == 1 else 0.06) + jit))
        ax.scatter(px, yy, s=42, color=HEX_GRAPHITE if py == 1 else HEX_WHITE, edgecolors=HEX_GRAPHITE, linewidths=1.3, alpha=0.8, zorder=3)
    ax.plot(xs, ps, color=HEX_GRAPHITE, linewidth=2.6, zorder=4, label="Curva logit")
    p45 = 1.0 / (1.0 + np.exp(-(d["log_b0"] + d["log_b1"] * 4.5)))
    ax.axvline(45, color=HEX_ACCENT, linewidth=1.4, linestyle=":", zorder=2)
    ax.scatter([45], [p45], s=95, color=HEX_ACCENT, edgecolors=HEX_WHITE, linewidths=1.8, zorder=5, label=f"45 min → {p45*100:.2f}%")
    ax.set_ylim(-0.04, 1.06)
    ax.set_xlim(0, 123)
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
    ax.set_yticklabels(["0%", "25%", "50%", "75%", "100%"])
    ax.set_xlabel("Tiempo de ida (min)", fontsize=10)
    ax.set_ylabel("Probabilidad de tardanza", fontsize=10)
    ax.grid(axis="y", color=HEX_BORDER, linewidth=0.8, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=False, fontsize=9, loc="center right")
    p2 = tmpdir / "logistica.png"
    fig.savefig(p2, dpi=300, bbox_inches="tight", facecolor=HEX_WHITE)
    plt.close(fig)
    paths["log"] = p2

    # 3. Exponencial
    fig, ax = plt.subplots(figsize=(7.4, 4.0), dpi=300)
    fig.patch.set_facecolor(HEX_WHITE)
    ax.set_facecolor(HEX_WHITE)
    xs = np.linspace(1, 120, 200)
    y_geo = np.exp(d["exp_b0"] + d["exp_b1"] * (xs / 10.0))
    y_sm = y_geo * d["smearing"]
    for px, py in d["exp_pts"]:
        ax.scatter(px, py, s=40, color=HEX_GRAPHITE, alpha=0.45, edgecolors="none", zorder=3)
    ax.plot(xs, y_geo, color=HEX_GRAPHITE, linewidth=2.4, zorder=4, label="Curva geométrica")
    ax.plot(xs, y_sm, color=HEX_ACCENT, linewidth=2.4, linestyle="--", zorder=4, label="Media smearing (1.4428)")
    g40 = math.exp(d["exp_b0"] + d["exp_b1"] * 4.0)
    s40 = g40 * d["smearing"]
    ax.axvline(40, color=HEX_MUTED, linewidth=1.2, linestyle=":", zorder=2)
    ax.scatter([40, 40], [g40, s40], s=85, color=[HEX_GRAPHITE, HEX_ACCENT], edgecolors=HEX_WHITE, linewidths=1.6, zorder=5)
    ax.set_ylim(0, 82)
    ax.set_xlim(0, 123)
    ax.set_xlabel("Tiempo de ida (min)", fontsize=10)
    ax.set_ylabel("Gasto semanal (Bs)", fontsize=10)
    ax.grid(axis="y", color=HEX_BORDER, linewidth=0.8, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=False, fontsize=9, loc="upper left")
    p3 = tmpdir / "exponencial.png"
    fig.savefig(p3, dpi=300, bbox_inches="tight", facecolor=HEX_WHITE)
    plt.close(fig)
    paths["exp"] = p3

    return paths


def new_slide(prs: Presentation):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = slide.background.fill
    bg.solid()
    bg.fore_color.rgb = C_BG
    return slide


def add_card(slide, x, y, w, h, left_accent=False, fill=C_WHITE):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.adjustments[0] = 0.04
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    sh.line.color.rgb = C_BORDER
    sh.line.width = Pt(1)
    if left_accent:
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y + 0.08), Inches(0.08), Inches(h - 0.16))
        bar.fill.solid()
        bar.fill.fore_color.rgb = C_ACCENT
        bar.line.fill.background()
    return sh


def add_text(slide, x, y, w, h, text, size=14, color=C_INK, bold=False, align=PP_ALIGN.LEFT, font=FONT):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = font
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color
    return tb


def add_header(slide, kicker: str, title: str, num: int):
    add_text(slide, 0.7, 0.42, 9.0, 0.25, kicker.upper(), size=10.5, color=C_ACCENT, bold=True)
    add_text(slide, 0.7, 0.70, 10.5, 0.55, title, size=28, color=C_INK, bold=True)
    add_text(slide, 11.8, 7.08, 0.9, 0.25, f"{num} / 7", size=10, color=C_MUTED, align=PP_ALIGN.RIGHT)


def build_pptx():
    d = load_data()
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    with tempfile.TemporaryDirectory() as td:
        charts = make_charts(d, Path(td))

        # --- LÁMINA 1: PORTADA ---
        s1 = new_slide(prs)
        add_text(s1, 0.7, 0.52, 8.2, 0.3, "MAT 202 · FICCT — UAGRM · ING. DIEGO ANTEQUERA", size=11, color=C_ACCENT, bold=True)
        add_card(s1, 10.35, 0.38, 2.28, 0.96)
        s1.shapes.add_picture(str(ASSETS / "logo_uagrm_2.png"), Inches(10.55), Inches(0.48), height=Inches(0.75))
        s1.shapes.add_picture(str(ASSETS / "logo_ficct_blanco.png"), Inches(11.65), Inches(0.46), height=Inches(0.78))

        add_text(s1, 0.7, 1.95, 7.6, 1.5, "Transporte\nestudiantil", size=50, color=C_INK, bold=True)
        add_text(s1, 0.7, 3.85, 7.2, 0.5, "Movilidad, tardanza y gasto hacia la facultad.", size=19, color=C_MUTED)

        add_card(s1, 8.85, 2.25, 3.78, 1.75, left_accent=True)
        add_text(s1, 9.15, 2.48, 3.2, 0.9, f"n = {d['n']}", size=44, color=C_GRAPHITE, bold=True)
        add_text(s1, 9.15, 3.40, 3.2, 0.35, "Corte oficial verificado", size=13, color=C_ACCENT, bold=True)

        equipo = [
            ("Saul Pedrazas Yepez", "226017885"),
            ("Oscar Alejandro Nava Orihuela", "226037215"),
            ("Matías Cesar Montaño Salamanca", "226037150"),
            ("Fabricio Lupati Azurduy", "226111652"),
        ]
        for i, (nom, reg) in enumerate(equipo):
            cx = 0.7 + i * 2.65
            add_card(s1, cx, 5.55, 2.48, 1.02)
            add_text(s1, cx + 0.16, 5.72, 2.16, 0.45, nom, size=11, color=C_INK, bold=True)
            add_text(s1, cx + 0.16, 6.20, 2.16, 0.25, reg, size=10.5, color=C_MUTED)

        add_card(s1, 11.45, 5.38, 1.18, 1.32)
        s1.shapes.add_picture(str(ASSETS / "qr_github_repo.png"), Inches(11.60), Inches(5.48), width=Inches(0.88))
        add_text(s1, 11.45, 6.40, 1.18, 0.22, "Repo GitHub", size=9, color=C_MUTED, bold=True, align=PP_ALIGN.CENTER)
        add_text(s1, 11.8, 7.08, 0.9, 0.25, "1 / 7", size=10, color=C_MUTED, align=PP_ALIGN.RIGHT)

        # --- LÁMINA 2: AUDITORÍA ---
        s2 = new_slide(prs)
        add_header(s2, "01 · Transparencia", "Datos reales sin supuestos", 2)

        add_card(s2, 0.7, 1.75, 4.6, 3.15, left_accent=True)
        add_text(s2, 1.05, 2.15, 3.9, 1.4, "0", size=72, color=C_GRAPHITE, bold=True)
        add_text(s2, 1.05, 3.70, 3.9, 0.65, "datos inventados\n31 encuestas · 11 variables", size=16, color=C_MUTED)

        add_card(s2, 5.6, 1.75, 7.03, 3.15)
        steps = [("Forms", "Encuesta"), ("CSV", "Sin edición"), ("R (stats)", "Registro ID"), ("Shiny", "En vivo")]
        for i, (t1, t2) in enumerate(steps):
            bx = 5.9 + i * 1.65
            add_card(s2, bx, 2.45, 1.4, 1.7, fill=C_BG)
            add_text(s2, bx + 0.08, 2.85, 1.24, 0.4, t1, size=14, color=C_INK, bold=True, align=PP_ALIGN.CENTER)
            add_text(s2, bx + 0.08, 3.35, 1.24, 0.35, t2, size=11, color=C_MUTED, align=PP_ALIGN.CENTER)
            if i < 3:
                add_text(s2, bx + 1.40, 2.95, 0.25, 0.4, "→", size=16, color=C_ACCENT, bold=True, align=PP_ALIGN.CENTER)

        add_card(s2, 0.7, 5.25, 5.8, 1.25)
        add_text(s2, 0.95, 5.48, 5.3, 0.8, "3 intervalos: normalizados por punto medio (IDs 9 y 25).", size=14, color=C_INK)
        add_card(s2, 6.83, 5.25, 5.8, 1.25, left_accent=True)
        add_text(s2, 7.15, 5.48, 5.3, 0.8, "2 alertas: tiempos de 1 y 2 min marcados para confirmar.", size=14, color=C_INK)

        # --- LÁMINA 3: DESCRIPTIVA ---
        s3 = new_slide(prs)
        add_header(s3, "02 · Descriptiva", "Tiempo de ida y micro", 3)

        add_card(s3, 0.7, 1.55, 7.5, 5.15)
        add_text(s3, 0.95, 1.72, 6.8, 0.35, "Histograma: tiempo de ida (Sturges k = 6)", size=13.5, color=C_INK, bold=True)
        s3.shapes.add_picture(str(charts["hist"]), Inches(0.88), Inches(2.12), width=Inches(7.1))

        add_card(s3, 8.45, 1.55, 4.18, 2.15)
        add_text(s3, 8.72, 1.78, 2.4, 0.3, "Uso de micro o bus", size=13, color=C_INK)
        add_text(s3, 11.1, 1.75, 1.3, 0.35, f"{d['micro_pct']:.2f}%", size=16, color=C_GRAPHITE, bold=True, align=PP_ALIGN.RIGHT)
        add_card(s3, 8.72, 2.18, 3.64, 0.16, fill=C_BG)
        bar1 = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(8.72), Inches(2.18), Inches(3.64 * d["micro_pct"] / 100), Inches(0.16))
        bar1.fill.solid(); bar1.fill.fore_color.rgb = C_GRAPHITE; bar1.line.fill.background()

        add_text(s3, 8.72, 2.65, 2.4, 0.3, "Insatisfacción (1–3)", size=13, color=C_INK)
        add_text(s3, 11.1, 2.62, 1.3, 0.35, f"{d['insat_pct']:.2f}%", size=16, color=C_ACCENT, bold=True, align=PP_ALIGN.RIGHT)
        add_card(s3, 8.72, 3.05, 3.64, 0.16, fill=C_BG)
        bar2 = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(8.72), Inches(3.05), Inches(3.64 * d["insat_pct"] / 100), Inches(0.16))
        bar2.fill.solid(); bar2.fill.fore_color.rgb = C_ACCENT; bar2.line.fill.background()

        add_card(s3, 8.45, 3.92, 4.18, 2.78, left_accent=True)
        add_text(s3, 8.72, 4.12, 3.6, 0.3, "Sensibilidad de muestra", size=13.5, color=C_INK, bold=True)
        m31, med31, sd31 = statistics.fmean(d["tiempos"]), statistics.median(d["tiempos"]), statistics.stdev(d["tiempos"])
        m29, med29, sd29 = statistics.fmean(d["tiempos_29"]), statistics.median(d["tiempos_29"]), statistics.stdev(d["tiempos_29"])
        add_text(s3, 8.72, 4.55, 3.7, 0.75, f"n = 31: Media {m31:.2f} min · Mediana {med31:.2f} · DE {sd31:.2f}", size=12.5, color=C_INK)
        add_text(s3, 8.72, 5.25, 3.7, 0.75, f"n = 29 (sin IDs 2, 16): Media {m29:.2f} · Mediana {med29:.2f}", size=12.5, color=C_ACCENT, bold=True)
        add_text(s3, 8.72, 6.08, 3.7, 0.4, "La mediana (45.00 min) resiste extremos.", size=12, color=C_MUTED)

        # --- LÁMINA 4: PROBABILIDADES Y BAYES ---
        s4 = new_slide(prs)
        add_header(s4, "03 · Probabilidades", "Tres de cada cuatro llegan tarde", 4)

        add_card(s4, 0.7, 1.55, 6.65, 5.15)
        add_text(s4, 0.98, 1.75, 6.0, 0.35, "Matriz Transporte × Tardanza (n = 31)", size=14, color=C_INK, bold=True)
        tbl_shape = s4.shapes.add_table(5, 4, Inches(0.98), Inches(2.35), Inches(6.05), Inches(3.85))
        tbl = tbl_shape.table
        headers = ["Transporte", "Tardanza (Sí)", "Sin tardanza", "Total"]
        rows_m = [
            ["Micro o bus", "21", "7", "28"],
            ["Trufi", "1", "0", "1"],
            ["Moto propia", "0", "1", "1"],
            ["Otro", "0", "1", "1"],
        ]
        for c, htxt in enumerate(headers):
            cell = tbl.cell(0, c)
            cell.fill.solid(); cell.fill.fore_color.rgb = C_BG
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if c == 0 else PP_ALIGN.CENTER
            r = p.add_run(); r.text = htxt; r.font.name = FONT; r.font.size = Pt(11.5); r.font.bold = True; r.font.color.rgb = C_MUTED
        for r_i, row_vals in enumerate(rows_m, start=1):
            for c_i, val in enumerate(row_vals):
                cell = tbl.cell(r_i, c_i)
                cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                cell.fill.solid()
                if r_i == 1 and c_i == 1:
                    cell.fill.fore_color.rgb = C_ACCENT
                    fg = C_WHITE
                elif r_i == 1 and c_i == 2:
                    cell.fill.fore_color.rgb = C_ACCENT_TINT
                    fg = C_INK
                else:
                    cell.fill.fore_color.rgb = C_WHITE if c_i == 0 else C_BG
                    fg = C_INK
                p = cell.text_frame.paragraphs[0]
                p.alignment = PP_ALIGN.LEFT if c_i == 0 else PP_ALIGN.CENTER
                r = p.add_run(); r.text = val; r.font.name = FONT; r.font.size = Pt(13 if c_i == 0 else 16); r.font.bold = True; r.font.color.rgb = fg

        add_card(s4, 7.6, 1.55, 5.03, 5.15)
        cards_p = [
            ("P(A) · Tardanza", f"{float(d['probs']['P(A): tarde']['porcentaje']):.2f}%", "22 / 31"),
            ("P(B) · Micro o bus", f"{float(d['probs']['P(B): micro']['porcentaje']):.2f}%", "28 / 31"),
            ("P(A | B) · Bayes", f"{float(d['probs']['P(A dado B)']['porcentaje']):.2f}%", "21 / 28"),
            ("P(B | A) · Micro | tarde", f"{float(d['probs']['P(B dado A)']['porcentaje']):.2f}%", "21 / 22"),
        ]
        for idx, (lbl, val, frac) in enumerate(cards_p):
            px = 7.88 + (idx % 2) * 2.28
            py = 1.85 + (idx // 2) * 1.45
            is_hi = idx == 2
            add_card(s4, px, py, 2.15, 1.25, fill=C_GRAPHITE if is_hi else C_BG)
            add_text(s4, px + 0.14, py + 0.14, 1.87, 0.25, lbl, size=10.5, color=C_BORDER if is_hi else C_MUTED, bold=True)
            add_text(s4, px + 0.14, py + 0.45, 1.87, 0.45, val, size=22, color=C_WHITE if is_hi else C_INK, bold=True)
            add_text(s4, px + 0.14, py + 0.92, 1.87, 0.22, frac, size=10.5, color=C_ACCENT if is_hi else C_MUTED, bold=True)

        add_card(s4, 7.88, 4.92, 4.43, 1.45, left_accent=True, fill=C_BG)
        add_text(s4, 8.15, 5.12, 3.9, 0.3, "Conclusión condicional", size=12, color=C_ACCENT, bold=True)
        add_text(s4, 8.15, 5.48, 3.9, 0.7, "21 de 28 usuarios de micro reportaron tardanza (75.00%).", size=13.5, color=C_INK)

        # --- LÁMINA 5: LOGÍSTICA ---
        s5 = new_slide(prs)
        add_header(s5, "04 · Logística binaria (n = 31)", "El tiempo no explica la tardanza", 5)

        add_card(s5, 0.7, 1.55, 7.75, 5.15)
        add_text(s5, 0.98, 1.72, 7.1, 0.35, "Curva logit: logit(p) = 0.7649 + 0.0303·(X/10)", size=13.5, color=C_INK, bold=True)
        s5.shapes.add_picture(str(charts["log"]), Inches(0.88), Inches(2.15), width=Inches(7.35))

        p45 = 1.0 / (1.0 + math.exp(-(d["log_b0"] + d["log_b1"] * 4.5)))
        add_card(s5, 8.70, 1.55, 3.93, 2.05, left_accent=True)
        add_text(s5, 8.98, 1.75, 3.4, 0.3, "PROBABILIDAD EN 45 MIN", size=10.5, color=C_MUTED, bold=True)
        add_text(s5, 8.98, 2.15, 3.4, 0.75, f"{p45*100:.2f}%", size=38, color=C_ACCENT, bold=True)
        add_text(s5, 8.98, 3.00, 3.4, 0.35, "Mediana muestral (45 min)", size=12, color=C_MUTED)

        add_card(s5, 8.70, 3.85, 3.93, 2.85)
        add_text(s5, 8.98, 4.08, 2.2, 0.3, "Valor p (pendiente)", size=12, color=C_MUTED)
        add_text(s5, 11.1, 4.06, 1.25, 0.35, f"{d['log_p']:.3f}", size=15, color=C_INK, bold=True, align=PP_ALIGN.RIGHT)
        add_text(s5, 8.98, 4.62, 2.2, 0.3, "Razón de odds (10m)", size=12, color=C_MUTED)
        add_text(s5, 11.1, 4.60, 1.25, 0.35, f"{d['log_or']:.3f}", size=15, color=C_INK, bold=True, align=PP_ALIGN.RIGHT)
        add_text(s5, 8.98, 5.25, 3.4, 1.15, "Y: tardanza (Sí/No) · X: minutos.\nEfecto no significativo en esta muestra.", size=13, color=C_MUTED)

        # --- LÁMINA 6: EXPONENCIAL ---
        s6 = new_slide(prs)
        add_header(s6, "05 · Exponencial (n = 30)", "Más minutos, mayor gasto semanal", 6)

        add_card(s6, 0.7, 1.55, 7.75, 5.15)
        add_text(s6, 0.98, 1.72, 7.1, 0.35, "log(Y) = 1.9050 + 0.1329·(X/10) · Smearing = 1.4428", size=13.5, color=C_INK, bold=True)
        s6.shapes.add_picture(str(charts["exp"]), Inches(0.88), Inches(2.15), width=Inches(7.35))

        g40 = math.exp(d["exp_b0"] + d["exp_b1"] * 4.0)
        s40 = g40 * d["smearing"]
        add_card(s6, 8.70, 1.55, 3.93, 2.05, left_accent=True)
        add_text(s6, 8.98, 1.75, 3.4, 0.3, "ESTIMACIÓN EN 40 MIN", size=10.5, color=C_MUTED, bold=True)
        add_text(s6, 8.98, 2.15, 1.7, 0.7, f"Bs {g40:.2f}", size=24, color=C_INK, bold=True)
        add_text(s6, 10.75, 2.15, 1.7, 0.7, f"Bs {s40:.2f}", size=24, color=C_ACCENT, bold=True)
        add_text(s6, 8.98, 2.95, 1.7, 0.3, "Geométrica", size=11.5, color=C_MUTED)
        add_text(s6, 10.75, 2.95, 1.7, 0.3, "Smearing", size=11.5, color=C_MUTED)

        add_card(s6, 8.70, 3.85, 3.93, 2.85)
        chg = (math.exp(d["exp_b1"]) - 1) * 100
        add_text(s6, 8.98, 4.08, 2.2, 0.3, "Cambio / 10 min", size=12, color=C_MUTED)
        add_text(s6, 11.0, 4.06, 1.35, 0.35, f"+{chg:.2f}%", size=15, color=C_INK, bold=True, align=PP_ALIGN.RIGHT)
        add_text(s6, 8.98, 4.62, 2.2, 0.3, "R² log · p-valor", size=12, color=C_MUTED)
        add_text(s6, 10.8, 4.60, 1.55, 0.35, f"{d['r2_log']:.4f} · {d['exp_p']:.3f}", size=14, color=C_INK, bold=True, align=PP_ALIGN.RIGHT)
        add_text(s6, 8.98, 5.25, 3.4, 1.15, "Excluye 1 caso con gasto = 0 Bs\nporque log(0) no está definido.", size=13, color=C_MUTED)

        # --- LÁMINA 7: CIERRE Y DEMO ---
        s7 = new_slide(prs)
        add_header(s7, "06 · Cierre", "De R Shiny al video demo", 7)

        add_card(s7, 0.7, 1.75, 5.4, 4.75, left_accent=True)
        add_text(s7, 1.05, 2.10, 4.5, 0.35, "EN VIVO · RSTUDIO", size=11.5, color=C_ACCENT, bold=True)
        add_text(s7, 1.05, 2.55, 4.7, 0.6, "proyecto_shiny.R", size=28, color=C_INK, bold=True)
        for i, step in enumerate(["CSV", "glm / lm", "Shiny"]):
            bx = 1.05 + i * 1.55
            add_card(s7, bx, 3.55, 1.25, 0.65, fill=C_BG)
            add_text(s7, bx, 3.72, 1.25, 0.35, step, size=13, color=C_GRAPHITE, bold=True, align=PP_ALIGN.CENTER)
            if i < 2:
                add_text(s7, bx + 1.25, 3.72, 0.30, 0.35, "→", size=15, color=C_ACCENT, bold=True, align=PP_ALIGN.CENTER)
        add_text(s7, 1.05, 4.75, 4.7, 0.9, "Muestra voluntaria exploratoria (n = 31);\ncifras reproducibles en R.", size=14, color=C_MUTED)

        add_card(s7, 6.45, 1.75, 6.18, 4.75)
        add_text(s7, 6.80, 2.05, 5.4, 0.35, "VIDEO DEMO ANIMADO (1080p)", size=11.5, color=C_ACCENT, bold=True)
        add_text(s7, 6.80, 2.55, 5.4, 0.5, "video_demo_n31.mp4", size=24, color=C_INK, bold=True)
        add_text(s7, 6.80, 3.25, 5.4, 1.1, "Integrado en la presentación web (Lámina 7) y disponible junto a este archivo para reproducción directa.", size=14.5, color=C_MUTED)
        add_card(s7, 6.80, 4.65, 5.48, 1.45, fill=C_BG)
        add_text(s7, 7.05, 4.88, 4.95, 1.0, "1080p · 30 fps · ~50 s\nEstética editorial crema/plomo + audio instrumental.", size=13.5, color=C_INK)

    prs.save(str(PPTX_PATH))
    print(f"PPTX generado: {PPTX_PATH}")


if __name__ == "__main__":
    build_pptx()
