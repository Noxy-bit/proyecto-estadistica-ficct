#!/usr/bin/env python3
"""Genera Presentacion_Transporte_FICCT_MAT202_SC.pptx editable (16:9, 8 láminas).

Fuente numérica exclusiva: entrega_final_n31/salidas_verificadas/tablas/ (n = 31).
Todos los gráficos se regeneran en 300 DPI con la paleta editorial blanco/crema/plomo.
"""

from __future__ import annotations

import csv
import math
import statistics
import subprocess
import tempfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Rectangle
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
VIDEO_PATH = OUT / "video_demo_n31.mp4"

C_BG = RGBColor(0xF6, 0xF2, 0xEB)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_BORDER = RGBColor(0xE2, 0xDD, 0xD4)
C_INK = RGBColor(0x23, 0x26, 0x29)
C_MUTED = RGBColor(0x66, 0x6B, 0x70)
C_GRAPHITE = RGBColor(0x2F, 0x34, 0x3A)
C_ACCENT = RGBColor(0xB8, 0x6B, 0x4B)
C_SAGE = RGBColor(0x4F, 0x6D, 0x5A)
C_ACCENT_TINT = RGBColor(0xF5, 0xEB, 0xE6)
C_SAGE_TINT = RGBColor(0xEA, 0xF0, 0xEB)

HEX_BG = "#F6F2EB"
HEX_WHITE = "#FFFFFF"
HEX_BORDER = "#E2DDD4"
HEX_INK = "#232629"
HEX_MUTED = "#666B70"
HEX_GRAPHITE = "#2F343A"
HEX_ACCENT = "#B86B4B"
HEX_SAGE = "#4F6D5A"
HEX_ACCENT_TINT = "#F5EBE6"

FONT = "DejaVu Sans"
FONT_MONO = "DejaVu Sans Mono"


def leer_csv(nombre: str) -> list[dict[str, str]]:
    with (TABLAS / nombre).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_data():
    datos = leer_csv("01_datos_preparados.csv")
    tiempos = [float(r["tiempo_min"]) for r in datos]
    tiempos_29 = [float(r["tiempo_min"]) for r in datos if int(r["id"]) not in (2, 16)]
    medidas = {r["variable"]: r for r in leer_csv("04_medidas_estadisticas.csv")}
    intervalos_t = leer_csv("intervalos_tiempo_min.csv")
    intervalos_g = leer_csv("intervalos_gasto_bs.csv")
    cruce = leer_csv("05_transporte_y_tardanza.csv")
    probs = {r["evento"]: r for r in leer_csv("07_probabilidades.csv")}
    log_c = {r["termino"]: r for r in leer_csv("regresion_logistica_coeficientes.csv")}
    log_pts = leer_csv("regresion_logistica_ajuste_muestra.csv")
    exp_c = {r["termino"]: r for r in leer_csv("regresion_exponencial_coeficientes.csv")}
    exp_diag = leer_csv("regresion_exponencial_diagnostico.csv")
    freq_trans = {r["categoria"]: float(r["porcentaje"]) for r in leer_csv("frecuencias_transporte.csv")}
    freq_sat = leer_csv("frecuencias_satisfaccion.csv")
    freq_traf = leer_csv("frecuencias_trafico.csv")
    freq_anillo = leer_csv("frecuencias_anillo.csv")
    insat = sum(float(r["porcentaje"]) for r in freq_sat if r["categoria"].startswith(("1 =", "2 =", "3 =")))
    trafico_alto = sum(float(r["porcentaje"]) for r in freq_traf if r["categoria"] in ("Alto", "Muy alto"))

    datos_id = {int(r["id"]): r for r in datos}
    residuos = [float(r["residuo_log"]) for r in exp_diag]
    smearing = sum(math.exp(x) for x in residuos) / len(residuos)
    log_y = [math.log(float(r["gasto"])) for r in exp_diag]
    mean_ly = sum(log_y) / len(log_y)
    r2_log = 1 - sum(x * x for x in residuos) / sum((y - mean_ly) ** 2 for y in log_y)

    return {
        "n": len(datos),
        "datos": datos,
        "tiempos": tiempos,
        "tiempos_29": tiempos_29,
        "medidas": medidas,
        "intervalos_t": intervalos_t,
        "intervalos_g": intervalos_g,
        "cruce": cruce,
        "probs": probs,
        "log_b0": float(log_c["(Intercept)"]["Estimate"]),
        "log_b1": float(log_c["tiempo10"]["Estimate"]),
        "log_p": float(log_c["tiempo10"]["Pr(>|z|)"]),
        "log_or": float(log_c["tiempo10"]["razon_odds"]),
        "log_pts": [(float(datos_id[int(r["id"])]['tiempo_min']), int(r["observado"])) for r in log_pts],
        "exp_b0": float(exp_c["(Intercept)"]["Estimate"]),
        "exp_b1": float(exp_c["tiempo10"]["Estimate"]),
        "exp_p": float(exp_c["tiempo10"]["Pr(>|t|)"]),
        "exp_pts": [(float(datos_id[int(r["id"])]['tiempo_min']), float(r["gasto"])) for r in exp_diag],
        "smearing": smearing,
        "r2_log": r2_log,
        "micro_pct": freq_trans["Micro o bus"],
        "insat_pct": insat,
        "trafico_pct": trafico_alto,
        "freq_anillo": freq_anillo,
    }


def setup_mpl():
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "axes.edgecolor": HEX_BORDER,
        "axes.linewidth": 1.0,
        "text.color": HEX_INK,
        "axes.labelcolor": HEX_MUTED,
        "xtick.color": HEX_MUTED,
        "ytick.color": HEX_MUTED,
    })


def save_fig(fig, path: Path):
    fig.savefig(path, dpi=300, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)


def make_ring_chart(d, path: Path):
    freq = {str(r["categoria"]): int(r["fi"]) for r in d["freq_anillo"]}
    maxfi = max(freq.values())
    fig, ax = plt.subplots(figsize=(5.8, 4.7), dpi=300)
    fig.patch.set_facecolor(HEX_WHITE)
    ax.set_facecolor(HEX_WHITE)
    ax.set_xlim(-1.25, 1.25)
    ax.set_ylim(-1.08, 1.08)
    ax.set_aspect("equal")
    ax.axis("off")

    palette = ["#E3DCD1", "#DCD4C8", "#D4CBBE", "#CCC2B4", "#C3B8A9", "#B8AC98", "#AB9E89", "#9B8E7B", "#877B6A"]
    for ring in range(9, 0, -1):
        r = ring / 10.0
        fi = freq.get(str(ring), 0)
        alpha = 0.58 + 0.34 * fi / maxfi
        ax.add_patch(Circle((0, 0), r, fill=False, lw=13, ec=palette[ring - 1], alpha=alpha))
        ax.text(0.018, r - 0.018, f"{ring}.º", ha="left", va="top", fontsize=7.5, color=HEX_MUTED)

    # Exterior discontinuo para fuera de los anillos
    ax.add_patch(Rectangle((-1.17, -1.0), 2.34, 2.0, fill=False, ec="#B9B1A4", lw=1.3, linestyle=(0, (5, 4)), joinstyle="round"))
    ax.text(-1.12, 0.93, "Fuera de los anillos", fontsize=8, color=HEX_MUTED, fontweight="bold")

    # Campus FICCT en segundo anillo (esquemático)
    a = -0.68
    rr = 0.2
    x, y = rr * math.cos(a), rr * math.sin(a)
    ax.scatter([x], [y], s=90, color=HEX_ACCENT, edgecolor=HEX_WHITE, linewidth=1.4, zorder=5)
    ax.text(x + 0.045, y + 0.025, "FICCT · 2.º", fontsize=8, color=HEX_ACCENT, fontweight="bold")

    # Puntos por estudiante, determinísticos
    for cat, fi in freq.items():
        for i in range(fi):
            if cat == "Fuera de los anillos":
                side = i % 4
                q = (i + 1) / (fi + 1)
                if side == 0:
                    px, py = -1.05 + 2.1 * q, 1.0
                elif side == 1:
                    px, py = 1.15, -0.9 + 1.8 * q
                elif side == 2:
                    px, py = -1.05 + 2.1 * q, -1.0
                else:
                    px, py = -1.15, -0.9 + 1.8 * q
            else:
                ring = int(cat)
                rr = ring / 10.0
                ang = -math.pi / 2 + (i + 1) * math.tau / (fi + 1) + ring * 0.19
                px, py = rr * math.cos(ang), rr * math.sin(ang)
            ax.scatter([px], [py], s=11, color=HEX_GRAPHITE, alpha=0.82, linewidth=0)

    ax.set_title("Residencia por anillo · n = 31", fontsize=12, fontweight="bold", color=HEX_INK, pad=10)
    save_fig(fig, path)


def make_charts(d, tmpdir: Path) -> dict[str, Path]:
    setup_mpl()
    paths = {}

    # Mapa de anillos
    p0 = tmpdir / "anillos.png"
    make_ring_chart(d, p0)
    paths["rings"] = p0

    # Histograma tiempo
    fig, ax = plt.subplots(figsize=(7.4, 4.15), dpi=300)
    fig.patch.set_facecolor(HEX_WHITE)
    ax.set_facecolor(HEX_WHITE)
    bins = d["intervalos_t"]
    lefts = [float(b["Li"]) for b in bins]
    widths = [float(b["Ls"]) - float(b["Li"]) - 1.6 for b in bins]
    heights = [int(b["fi"]) for b in bins]
    bars = ax.bar(lefts, heights, width=widths, align="edge", color=HEX_GRAPHITE, alpha=0.88, edgecolor="none", zorder=3)
    for rect, h in zip(bars, heights):
        ax.text(rect.get_x() + rect.get_width() / 2, h + 0.25, str(h), ha="center", va="bottom", fontsize=9, fontweight="bold", color=HEX_INK)
    m31 = statistics.fmean(d["tiempos"])
    med = statistics.median(d["tiempos"])
    ax.axvline(m31, color=HEX_ACCENT, linewidth=2.2, zorder=4, label=f"Media n=31 ({m31:.2f})")
    ax.axvline(med, color=HEX_INK, linewidth=2.0, linestyle="--", zorder=4, label=f"Mediana ({med:.2f})")
    ax.set_ylim(0, max(heights) + 2.2)
    ax.set_xlim(0, 123)
    ax.set_xlabel("Minutos de ida · Sturges k = 6", fontsize=10)
    ax.set_ylabel("Estudiantes", fontsize=10)
    ax.grid(axis="y", color=HEX_BORDER, linewidth=0.8, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=False, fontsize=8.5, loc="upper right")
    p1 = tmpdir / "hist_tiempo.png"
    save_fig(fig, p1)
    paths["hist"] = p1

    # Gasto: histograma + boxplot
    fig, (ax, axb) = plt.subplots(2, 1, figsize=(7.2, 4.5), dpi=300, sharex=True, gridspec_kw={"height_ratios": [3.1, 1.0], "hspace": 0.16})
    fig.patch.set_facecolor(HEX_WHITE)
    for a in (ax, axb):
        a.set_facecolor(HEX_WHITE)
    bins = d["intervalos_g"]
    lefts = [float(b["Li"]) for b in bins]
    widths = [float(b["Ls"]) - float(b["Li"]) - 1.0 for b in bins]
    heights = [int(b["fi"]) for b in bins]
    ax.bar(lefts, heights, width=widths, align="edge", color=HEX_GRAPHITE, alpha=0.86, edgecolor="none", zorder=3)
    for x, h in zip(lefts, heights):
        ax.text(x + 5.5, h + 0.25, str(h), ha="center", fontsize=8.5, fontweight="bold", color=HEX_INK)
    gm = float(d["medidas"]["gasto_bs"]["media"])
    gmed = float(d["medidas"]["gasto_bs"]["mediana"])
    ax.axvline(gm, color=HEX_ACCENT, linewidth=2.1, label=f"Media Bs {gm:.2f}")
    ax.axvline(gmed, color=HEX_INK, linewidth=1.8, linestyle="--", label=f"Mediana Bs {gmed:.2f}")
    ax.set_ylim(0, max(heights) + 2.5)
    ax.grid(axis="y", color=HEX_BORDER, linewidth=0.8, zorder=0)
    ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)
    ax.legend(frameon=False, fontsize=8.3, loc="upper right")
    ax.set_ylabel("Estudiantes", fontsize=9.5)

    gastos = [float(r["gasto_bs"]) for r in d["datos"]]
    axb.boxplot(gastos, vert=False, widths=0.52, patch_artist=True,
                boxprops={"facecolor": HEX_WHITE, "edgecolor": HEX_GRAPHITE, "linewidth": 1.6},
                medianprops={"color": HEX_ACCENT, "linewidth": 2.3},
                whiskerprops={"color": HEX_GRAPHITE, "linewidth": 1.5},
                capprops={"color": HEX_GRAPHITE, "linewidth": 1.5},
                flierprops={"marker": "o", "markerfacecolor": HEX_ACCENT, "markeredgecolor": HEX_ACCENT, "markersize": 4})
    axb.set_yticks([])
    axb.set_xlabel("Bolivianos por semana", fontsize=9.5)
    axb.spines["top"].set_visible(False); axb.spines["right"].set_visible(False); axb.spines["left"].set_visible(False)
    axb.grid(axis="x", color=HEX_BORDER, linewidth=0.7, zorder=0)
    p2 = tmpdir / "gasto_combo.png"
    save_fig(fig, p2)
    paths["gasto"] = p2

    # Logística
    fig, ax = plt.subplots(figsize=(7.35, 4.0), dpi=300)
    fig.patch.set_facecolor(HEX_WHITE)
    ax.set_facecolor(HEX_WHITE)
    xs = np.linspace(1, 120, 200)
    ps = 1.0 / (1.0 + np.exp(-(d["log_b0"] + d["log_b1"] * (xs / 10.0))))
    for idx, (px, py) in enumerate(d["log_pts"]):
        jit = ((idx % 5) - 2) * 0.014
        yy = max(0.02, min(0.98, (0.94 if py == 1 else 0.06) + jit))
        ax.scatter(px, yy, s=38, color=HEX_GRAPHITE if py == 1 else HEX_WHITE, edgecolors=HEX_GRAPHITE, linewidths=1.2, alpha=0.8, zorder=3)
    ax.plot(xs, ps, color=HEX_GRAPHITE, linewidth=2.5, zorder=4, label="Curva logit")
    p45 = 1.0 / (1.0 + np.exp(-(d["log_b0"] + d["log_b1"] * 4.5)))
    ax.axvline(45, color=HEX_ACCENT, linewidth=1.3, linestyle=":", zorder=2)
    ax.scatter([45], [p45], s=88, color=HEX_ACCENT, edgecolors=HEX_WHITE, linewidths=1.7, zorder=5, label=f"45 min → {p45*100:.2f}%")
    ax.set_ylim(-0.04, 1.06); ax.set_xlim(0, 123)
    ax.set_yticks([0, .25, .5, .75, 1]); ax.set_yticklabels(["0%", "25%", "50%", "75%", "100%"])
    ax.set_xlabel("Tiempo de ida (min)", fontsize=10)
    ax.set_ylabel("Probabilidad", fontsize=10)
    ax.grid(axis="y", color=HEX_BORDER, linewidth=0.8, zorder=0)
    ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)
    ax.legend(frameon=False, fontsize=8.5, loc="center right")
    p3 = tmpdir / "logistica.png"
    save_fig(fig, p3)
    paths["log"] = p3

    # Exponencial
    fig, ax = plt.subplots(figsize=(7.35, 4.0), dpi=300)
    fig.patch.set_facecolor(HEX_WHITE)
    ax.set_facecolor(HEX_WHITE)
    y_geo = np.exp(d["exp_b0"] + d["exp_b1"] * (xs / 10.0))
    y_sm = y_geo * d["smearing"]
    for px, py in d["exp_pts"]:
        ax.scatter(px, py, s=36, color=HEX_GRAPHITE, alpha=0.45, edgecolors="none", zorder=3)
    ax.plot(xs, y_geo, color=HEX_GRAPHITE, linewidth=2.35, zorder=4, label="Curva geométrica")
    ax.plot(xs, y_sm, color=HEX_ACCENT, linewidth=2.35, linestyle="--", zorder=4, label="Media smearing")
    g40 = math.exp(d["exp_b0"] + d["exp_b1"] * 4.0)
    s40 = g40 * d["smearing"]
    ax.axvline(40, color=HEX_MUTED, linewidth=1.1, linestyle=":", zorder=2)
    ax.scatter([40, 40], [g40, s40], s=78, color=[HEX_GRAPHITE, HEX_ACCENT], edgecolors=HEX_WHITE, linewidths=1.5, zorder=5)
    ax.set_ylim(0, 82); ax.set_xlim(0, 123)
    ax.set_xlabel("Tiempo de ida (min)", fontsize=10)
    ax.set_ylabel("Gasto semanal (Bs)", fontsize=10)
    ax.grid(axis="y", color=HEX_BORDER, linewidth=0.8, zorder=0)
    ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)
    ax.legend(frameon=False, fontsize=8.5, loc="upper left")
    p4 = tmpdir / "exponencial.png"
    save_fig(fig, p4)
    paths["exp"] = p4

    return paths


def extract_video_poster(tmpdir: Path) -> Path | None:
    poster = tmpdir / "video_poster.png"
    if VIDEO_PATH.exists():
        cmd = ["ffmpeg", "-y", "-ss", "14", "-i", str(VIDEO_PATH), "-frames:v", "1", "-q:v", "2", str(poster)]
        if subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0 and poster.exists():
            return poster
    shiny = ASSETS / "shiny_real" / "04_resultados.png"
    return shiny if shiny.exists() else None


def new_slide(prs: Presentation):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = slide.background.fill
    bg.solid()
    bg.fore_color.rgb = C_BG
    return slide


def add_card(slide, x, y, w, h, left_accent=False, fill=C_WHITE, line=C_BORDER):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.adjustments[0] = 0.04
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    sh.line.color.rgb = line
    sh.line.width = Pt(1)
    if left_accent:
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y + 0.08), Inches(0.07), Inches(h - 0.16))
        bar.fill.solid(); bar.fill.fore_color.rgb = C_ACCENT; bar.line.fill.background()
    return sh


def add_text(slide, x, y, w, h, text, size=14, color=C_INK, bold=False, align=PP_ALIGN.LEFT, font=FONT, italic=False):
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
    r.font.italic = italic
    r.font.color.rgb = color
    return tb


def add_header(slide, kicker: str, title: str, num: int):
    add_text(slide, 0.7, 0.38, 9.0, 0.25, kicker.upper(), size=10.5, color=C_ACCENT, bold=True)
    add_text(slide, 0.7, 0.65, 10.7, 0.52, title, size=27, color=C_INK, bold=True)
    add_text(slide, 11.8, 7.08, 0.9, 0.25, f"{num} / 8", size=10, color=C_MUTED, align=PP_ALIGN.RIGHT)


def add_pill(slide, x, y, w, h, text, fill=C_BG, color=C_INK, size=11, bold=True):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.adjustments[0] = 0.18
    sh.fill.solid(); sh.fill.fore_color.rgb = fill
    sh.line.color.rgb = C_BORDER; sh.line.width = Pt(0.8)
    tf = sh.text_frame
    tf.clear(); tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = text; r.font.name = FONT; r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = color
    return sh


def add_notes(slide, text: str):
    slide.notes_slide.notes_text_frame.text = text


def add_member(slide, x, y, w, name, reg):
    add_card(slide, x, y, w, 0.9)
    add_text(slide, x + 0.13, y + 0.13, w - 0.26, 0.35, name, size=10.5, color=C_INK, bold=True)
    add_text(slide, x + 0.13, y + 0.52, w - 0.26, 0.22, reg, size=9.5, color=C_MUTED)


def build_pptx():
    d = load_data()
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    equipo = [
        ("Saul Pedrazas Yepez", "226017885"),
        ("Oscar Alejandro Nava Orihuela", "226037215"),
        ("Matías Cesar Montaño Salamanca", "226037150"),
        ("Fabricio Lupati Azurduy", "226111652"),
    ]

    with tempfile.TemporaryDirectory() as td:
        tmpdir = Path(td)
        charts = make_charts(d, tmpdir)
        poster = extract_video_poster(tmpdir)

        # 1 · PORTADA
        s = new_slide(prs)
        add_text(s, 0.7, 0.50, 8.2, 0.28, "MAT 202 — GRUPO SC · PROBABILIDAD Y ESTADÍSTICA I", size=10.5, color=C_ACCENT, bold=True)
        add_text(s, 0.7, 0.84, 6.5, 0.28, "Ing. Diego Antequera Virhuez", size=11.5, color=C_MUTED, bold=True)
        add_card(s, 10.35, 0.35, 2.28, 0.95)
        s.shapes.add_picture(str(ASSETS / "logo_uagrm_2.png"), Inches(10.55), Inches(0.46), height=Inches(0.72))
        s.shapes.add_picture(str(ASSETS / "logo_ficct_blanco.png"), Inches(11.65), Inches(0.44), height=Inches(0.75))
        add_text(s, 0.7, 1.82, 7.8, 1.55, "Transporte\nestudiantil", size=49, color=C_INK, bold=True)
        add_text(s, 0.7, 3.75, 7.2, 0.45, "Movilidad, tardanza y gasto hacia FICCT.", size=18.5, color=C_MUTED)
        add_card(s, 8.85, 2.13, 3.75, 1.72, left_accent=True)
        add_text(s, 9.15, 2.36, 3.2, 0.8, f"n = {d['n']}", size=43, color=C_GRAPHITE, bold=True)
        add_text(s, 9.15, 3.22, 3.2, 0.32, "respuestas reales auditables", size=12.5, color=C_ACCENT, bold=True)
        for i, (nom, reg) in enumerate(equipo):
            add_member(s, 0.7 + i * 2.65, 5.55, 2.48, nom, reg)
        add_card(s, 11.45, 5.38, 1.18, 1.32)
        s.shapes.add_picture(str(ASSETS / "qr_github_repo.png"), Inches(11.60), Inches(5.49), width=Inches(0.88))
        add_text(s, 11.45, 6.42, 1.18, 0.22, "Repositorio", size=9, color=C_MUTED, bold=True, align=PP_ALIGN.CENTER)
        add_text(s, 11.8, 7.08, 0.9, 0.25, "1 / 8", size=10, color=C_MUTED, align=PP_ALIGN.RIGHT)
        add_notes(s, "Saul Pedrazas · lámina 1/2. Presentar el tema, el curso, el docente y el equipo. Aclarar que todo parte del corte oficial n = 31.")

        # 2 · ANILLOS + FLUJO
        s = new_slide(prs)
        add_header(s, "01 · Territorio y trazabilidad", "Santa Cruz llega al aula", 2)
        add_card(s, 0.7, 1.42, 6.35, 5.35)
        add_text(s, 0.98, 1.60, 5.7, 0.3, "Mapa esquemático de anillos", size=13.5, color=C_INK, bold=True)
        s.shapes.add_picture(str(charts["rings"]), Inches(1.28), Inches(2.02), height=Inches(4.52))
        add_card(s, 7.3, 1.42, 5.33, 2.45)
        steps = [("Forms", "31"), ("CSV", "original"), ("R · stats", "glm / lm"), ("Shiny", "en vivo")]
        for i, (a, b) in enumerate(steps):
            bx = 7.62 + (i % 2) * 2.35
            by = 1.82 + (i // 2) * 0.92
            add_pill(s, bx, by, 2.08, 0.62, f"{a} · {b}", fill=C_BG, color=C_GRAPHITE, size=11.5)
        add_card(s, 7.3, 4.12, 5.33, 2.65, left_accent=True)
        add_text(s, 7.62, 4.34, 4.7, 0.3, "AUDITORÍA DE LIMPIEZA", size=10.5, color=C_SAGE, bold=True)
        add_text(s, 7.62, 4.74, 4.7, 0.62, "IDs 31 · 21 · 23 · 9 · 25\nconversiones documentadas", size=15, color=C_INK, bold=True)
        add_text(s, 7.62, 5.52, 4.7, 0.52, "Alertas CONFIRMAR: IDs 2 y 16\n0 datos inventados · 11 variables", size=12.5, color=C_MUTED)
        add_notes(s, "Saul Pedrazas · lámina 2/2. Explicar que los anillos salen de frecuencias_anillo.csv. El pipeline conserva el CSV original y documenta cada transformación antes de modelar.")

        # 3 · TIEMPO / SENSIBILIDAD
        s = new_slide(prs)
        add_header(s, "02 · Distribución", "45 minutos resisten la prueba", 3)
        add_card(s, 0.7, 1.42, 8.0, 5.35)
        add_text(s, 0.98, 1.60, 7.1, 0.3, "Tiempo de ida · media y mediana", size=13.5, color=C_INK, bold=True)
        s.shapes.add_picture(str(charts["hist"]), Inches(0.92), Inches(2.02), width=Inches(7.55))
        add_card(s, 8.95, 1.42, 3.68, 2.62, left_accent=True)
        m31, med31, sd31 = statistics.fmean(d["tiempos"]), statistics.median(d["tiempos"]), statistics.stdev(d["tiempos"])
        add_text(s, 9.25, 1.66, 3.1, 0.28, "n = 31 COMPLETO", size=10.5, color=C_MUTED, bold=True)
        add_text(s, 9.25, 2.10, 3.1, 0.52, f"{m31:.2f} min", size=28, color=C_ACCENT, bold=True)
        add_text(s, 9.25, 2.74, 3.1, 0.52, f"mediana {med31:.2f} · DE {sd31:.2f}", size=12.5, color=C_INK)
        add_card(s, 8.95, 4.28, 3.68, 2.49)
        m29, med29, sd29 = statistics.fmean(d["tiempos_29"]), statistics.median(d["tiempos_29"]), statistics.stdev(d["tiempos_29"])
        add_text(s, 9.25, 4.52, 3.1, 0.28, "SIN IDs 2 y 16 · n = 29", size=10.5, color=C_MUTED, bold=True)
        add_text(s, 9.25, 4.96, 3.1, 0.52, f"{m29:.2f} min", size=28, color=C_GRAPHITE, bold=True)
        add_text(s, 9.25, 5.60, 3.1, 0.72, f"mediana fija {med29:.2f} min\nrobusta ante extremos", size=12.5, color=C_INK)
        add_notes(s, "Oscar Alejandro Nava · lámina 1/2. El histograma usa intervalos verificados. Al excluir IDs 2 y 16, la media sube a 46.02 y la mediana permanece en 45.00.")

        # 4 · GASTO / TRANSPORTE / SATISFACCIÓN
        s = new_slide(prs)
        add_header(s, "03 · Costo y experiencia", "Gasto disperso, micro dominante", 4)
        add_card(s, 0.7, 1.42, 7.55, 5.35)
        add_text(s, 0.98, 1.60, 6.9, 0.3, "Gasto semanal · histograma + boxplot", size=13.5, color=C_INK, bold=True)
        s.shapes.add_picture(str(charts["gasto"]), Inches(0.91), Inches(2.00), width=Inches(7.12))
        add_card(s, 8.5, 1.42, 4.13, 1.22)
        add_text(s, 8.75, 1.62, 1.15, 0.3, "Media", size=11, color=C_MUTED, bold=True)
        add_text(s, 9.80, 1.57, 1.1, 0.35, "Bs 18.16", size=15, color=C_INK, bold=True)
        add_text(s, 10.88, 1.62, 1.0, 0.3, "Mediana", size=11, color=C_MUTED, bold=True)
        add_text(s, 11.86, 1.57, 0.75, 0.35, "Bs 10", size=15, color=C_ACCENT, bold=True)
        add_text(s, 8.75, 2.07, 3.4, 0.28, "Coeficiente de variación: 103.37%", size=11.5, color=C_INK)
        freq_cards = [
            ("90.32%", "micro/bus · 28/31", C_GRAPHITE, 2.92),
            ("80.65%", "insatisfacción 1–3 · 25/31", C_ACCENT, 4.18),
            ("45.16%", "tráfico alto/muy alto · 14/31", C_SAGE, 5.44),
        ]
        for val, lab, col, yy in freq_cards:
            add_card(s, 8.5, yy, 4.13, 1.06, fill=C_WHITE)
            add_text(s, 8.78, yy + 0.17, 1.45, 0.48, val, size=23, color=col, bold=True)
            add_text(s, 10.25, yy + 0.24, 2.15, 0.42, lab, size=12, color=C_MUTED, bold=True)
        add_notes(s, "Oscar Alejandro Nava · lámina 2/2. El gasto tiene alta dispersión: CV 103.37%. Las tarjetas muestran frecuencias verificadas de transporte, satisfacción y tráfico.")

        # 5 · PROBABILIDADES / BAYES
        s = new_slide(prs)
        add_header(s, "04 · Probabilidad", "Bayes, celda por celda", 5)
        add_card(s, 0.7, 1.42, 6.55, 5.35)
        add_text(s, 0.98, 1.62, 5.9, 0.3, "Matriz Transporte × Tardanza", size=13.5, color=C_INK, bold=True)
        tbl_shape = s.shapes.add_table(5, 4, Inches(0.98), Inches(2.15), Inches(5.95), Inches(3.75))
        tbl = tbl_shape.table
        headers = ["Transporte", "Sí", "No", "Total"]
        rows_m = [["Micro o bus", "21", "7", "28"], ["Trufi", "1", "0", "1"], ["Moto propia", "0", "1", "1"], ["Otro", "0", "1", "1"]]
        for c, htxt in enumerate(headers):
            cell = tbl.cell(0, c); cell.fill.solid(); cell.fill.fore_color.rgb = C_BG
            p = cell.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.LEFT if c == 0 else PP_ALIGN.CENTER
            r = p.add_run(); r.text = htxt; r.font.name = FONT; r.font.size = Pt(11); r.font.bold = True; r.font.color.rgb = C_MUTED
        for r_i, row_vals in enumerate(rows_m, start=1):
            for c_i, val in enumerate(row_vals):
                cell = tbl.cell(r_i, c_i); cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                cell.fill.solid()
                if r_i == 1 and c_i == 1:
                    cell.fill.fore_color.rgb = C_ACCENT; fg = C_WHITE
                elif r_i == 1 and c_i == 2:
                    cell.fill.fore_color.rgb = C_ACCENT_TINT; fg = C_INK
                else:
                    cell.fill.fore_color.rgb = C_WHITE if c_i == 0 else C_BG; fg = C_INK
                p = cell.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.LEFT if c_i == 0 else PP_ALIGN.CENTER
                r = p.add_run(); r.text = val; r.font.name = FONT; r.font.size = Pt(13 if c_i == 0 else 16); r.font.bold = True; r.font.color.rgb = fg
        add_text(s, 1.0, 6.16, 5.8, 0.3, "Total tardanza: 22/31 · total micro/bus: 28/31", size=11.5, color=C_MUTED)

        add_card(s, 7.5, 1.42, 5.13, 5.35)
        probs_cards = [
            ("P(A)", "70.97%", "22/31"), ("P(B)", "90.32%", "28/31"),
            ("P(A ∩ B)", "67.74%", "21/31"), ("P(A ∪ B)", "93.55%", "29/31"),
            ("P(A | B)", "75.00%", "21/28"), ("P(B | A)", "95.45%", "21/22"),
        ]
        for idx, (lab, val, frac) in enumerate(probs_cards):
            px = 7.78 + (idx % 2) * 2.25
            py = 1.72 + (idx // 2) * 0.94
            hi = idx == 4
            add_card(s, px, py, 2.1, 0.78, fill=C_GRAPHITE if hi else C_BG)
            add_text(s, px + 0.13, py + 0.09, 1.0, 0.22, lab, size=9.5, color=C_BORDER if hi else C_MUTED, bold=True)
            add_text(s, px + 0.13, py + 0.34, 1.15, 0.32, val, size=16, color=C_WHITE if hi else C_INK, bold=True)
            add_text(s, px + 1.28, py + 0.38, 0.65, 0.22, frac, size=9, color=C_ACCENT if hi else C_MUTED, bold=True, align=PP_ALIGN.RIGHT)
        add_card(s, 7.78, 4.74, 4.56, 1.68, left_accent=True, fill=C_BG)
        add_text(s, 8.05, 4.94, 4.0, 0.27, "COMPROBACIÓN EXACTA", size=10.5, color=C_ACCENT, bold=True)
        add_text(s, 8.05, 5.32, 4.0, 0.62, "P(A|B) = (21/22 × 22/31) ÷ 28/31\n= 21/28 = 75.00%", size=13.5, color=C_INK, bold=True)
        add_notes(s, "Matías Cesar Montaño · lámina 1/2. Cada probabilidad debe leerse con numerador y referencia exacta. La comprobación de Bayes reproduce 21/28 = 75.00%.")

        # 6 · LOGÍSTICA
        s = new_slide(prs)
        add_header(s, "05 · Logística binaria · n = 31", "El tiempo no explica la tardanza", 6)
        facts = [("DEFINICIÓN", "Y binaria"), ("ÁMBITO", "exploratorio"), ("Y / X", "tarde / min"), ("LECTURA", "OR 1.0308")]
        for i, (a, b) in enumerate(facts):
            add_pill(s, 0.7 + i * 1.72, 1.37, 1.56, 0.55, f"{a} · {b}", fill=C_WHITE, color=C_GRAPHITE, size=9.2)
        add_card(s, 0.7, 2.08, 7.75, 4.69)
        add_text(s, 0.98, 2.23, 7.1, 0.3, "logit(p) = 0.76485 + 0.03030·(X/10)", size=13, color=C_INK, bold=True)
        s.shapes.add_picture(str(charts["log"]), Inches(0.9), Inches(2.64), width=Inches(7.3))
        p45 = 1.0 / (1.0 + math.exp(-(d["log_b0"] + d["log_b1"] * 4.5)))
        add_card(s, 8.7, 2.08, 3.93, 1.92, left_accent=True)
        add_text(s, 8.98, 2.28, 3.4, 0.3, "PROBABILIDAD EN 45 MIN", size=10.5, color=C_MUTED, bold=True)
        add_text(s, 8.98, 2.68, 3.4, 0.72, f"{p45*100:.2f}%", size=37, color=C_ACCENT, bold=True)
        add_card(s, 8.7, 4.24, 3.93, 2.53)
        add_text(s, 8.98, 4.48, 2.0, 0.3, "Valor p", size=12, color=C_MUTED)
        add_text(s, 11.1, 4.46, 1.25, 0.35, f"{d['log_p']:.3f}", size=15, color=C_INK, bold=True, align=PP_ALIGN.RIGHT)
        add_text(s, 8.98, 5.03, 2.0, 0.3, "Razón de odds", size=12, color=C_MUTED)
        add_text(s, 11.1, 5.01, 1.25, 0.35, f"{d['log_or']:.3f}", size=15, color=C_INK, bold=True, align=PP_ALIGN.RIGHT)
        add_text(s, 8.98, 5.66, 3.4, 0.72, "Efecto no significativo;\ninterpretación exploratoria.", size=13, color=C_MUTED)
        add_notes(s, "Matías Cesar Montaño · lámina 2/2. Y es tardanza Sí/No y X tiempo de ida en minutos. La pendiente no es significativa: p = 0.821; interpretación exploratoria.")

        # 7 · EXPONENCIAL
        s = new_slide(prs)
        add_header(s, "06 · Exponencial · n = 30", "El gasto crece con el trayecto", 7)
        facts = [("DEFINICIÓN", "log(Y)~X"), ("ÁMBITO", "gasto positivo"), ("Y / X", "Bs / min"), ("LECTURA", "+14.22% /10 min")]
        for i, (a, b) in enumerate(facts):
            add_pill(s, 0.7 + i * 1.72, 1.37, 1.56, 0.55, f"{a} · {b}", fill=C_WHITE, color=C_GRAPHITE, size=9.2)
        add_card(s, 0.7, 2.08, 7.75, 4.69)
        add_text(s, 0.98, 2.23, 7.1, 0.3, "Geométrica vs. media smearing 1.4428", size=13, color=C_INK, bold=True)
        s.shapes.add_picture(str(charts["exp"]), Inches(1.05), Inches(2.64), height=Inches(4.04))
        g40 = math.exp(d["exp_b0"] + d["exp_b1"] * 4.0)
        s40 = g40 * d["smearing"]
        add_card(s, 8.7, 2.08, 3.93, 1.92, left_accent=True)
        add_text(s, 8.98, 2.28, 3.4, 0.3, "ESTIMACIÓN EN 40 MIN", size=10.5, color=C_MUTED, bold=True)
        add_text(s, 8.98, 2.68, 1.6, 0.65, f"Bs {g40:.2f}", size=23, color=C_INK, bold=True)
        add_text(s, 10.73, 2.68, 1.7, 0.65, f"Bs {s40:.2f}", size=23, color=C_ACCENT, bold=True)
        add_text(s, 8.98, 3.35, 1.6, 0.3, "geométrica", size=11, color=C_MUTED)
        add_text(s, 10.73, 3.35, 1.7, 0.3, "smearing", size=11, color=C_MUTED)
        add_card(s, 8.7, 4.24, 3.93, 2.53)
        chg = (math.exp(d["exp_b1"]) - 1) * 100
        add_text(s, 8.98, 4.48, 2.2, 0.3, "Cambio / 10 min", size=12, color=C_MUTED)
        add_text(s, 11.0, 4.46, 1.35, 0.35, f"+{chg:.2f}%", size=15, color=C_INK, bold=True, align=PP_ALIGN.RIGHT)
        add_text(s, 8.98, 5.03, 2.2, 0.3, "R² log · p-valor", size=12, color=C_MUTED)
        add_text(s, 10.72, 5.01, 1.63, 0.35, f"{d['r2_log']:.4f} · {d['exp_p']:.4f}", size=13.5, color=C_INK, bold=True, align=PP_ALIGN.RIGHT)
        add_text(s, 8.98, 5.66, 3.4, 0.72, "Excluye gasto = 0 Bs;\nforma exploratoria.", size=13, color=C_MUTED)
        add_notes(s, "Fabricio Lupati Azurduy · lámina 1/2. Se excluye una observación con gasto cero. El smearing corrige la retransformación: Bs 16.50 frente a Bs 11.43 geométricos en 40 minutos.")

        # 8 · EJECUCIÓN / VIDEO / CIERRE
        s = new_slide(prs)
        add_header(s, "07 · Reproducibilidad", "R Shiny, evidencia y cierre", 8)
        add_card(s, 0.7, 1.42, 7.55, 5.35, left_accent=True)
        add_text(s, 1.0, 1.62, 6.8, 0.3, "CORTOMETRAJE · video_demo_n31.mp4", size=10.5, color=C_ACCENT, bold=True)
        if poster:
            pic = s.shapes.add_picture(str(poster), Inches(1.0), Inches(2.02), width=Inches(6.95))
            try:
                pic.click_action.hyperlink.address = "video_demo_n31.mp4"
            except Exception:
                pass
        # Botón visual de reproducción
        circ = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(3.98), Inches(3.63), Inches(0.9), Inches(0.9))
        circ.fill.solid(); circ.fill.fore_color.rgb = C_ACCENT; circ.line.color.rgb = C_WHITE; circ.line.width = Pt(2)
        tri = s.shapes.add_shape(MSO_SHAPE.RIGHT_TRIANGLE, Inches(4.28), Inches(3.86), Inches(0.32), Inches(0.42))
        tri.rotation = 90
        tri.fill.solid(); tri.fill.fore_color.rgb = C_WHITE; tri.line.fill.background()
        add_text(s, 1.0, 6.30, 6.8, 0.28, "1080p · 30 fps · 60 s · ejecución real de Shiny", size=11.5, color=C_MUTED)

        add_card(s, 8.5, 1.42, 4.13, 2.7)
        add_text(s, 8.78, 1.62, 3.6, 0.25, "FUNCIONES REALES", size=10.5, color=C_SAGE, bold=True)
        code_items = ["glm", "lm", "quantile type=7", "fileInput", "observeEvent", "downloadHandler"]
        for i, item in enumerate(code_items):
            add_pill(s, 8.78 + (i % 2) * 1.72, 2.04 + (i // 2) * 0.58, 1.56, 0.42, item, fill=C_BG, color=C_GRAPHITE, size=9.2)
        add_card(s, 8.5, 4.36, 4.13, 1.42, left_accent=True, fill=C_WHITE)
        add_text(s, 8.78, 4.55, 3.6, 0.25, "3 CONCLUSIONES", size=10.5, color=C_ACCENT, bold=True)
        add_text(s, 8.78, 4.91, 3.6, 0.66, "Micro/bus domina · mediana robusta ·\nmodelos exploratorios, no causales", size=11.5, color=C_INK)
        add_card(s, 8.5, 6.00, 4.13, 0.77)
        s.shapes.add_picture(str(ASSETS / "qr_github_repo.png"), Inches(8.68), Inches(6.08), width=Inches(0.56))
        add_text(s, 9.38, 6.19, 2.9, 0.26, "Repositorio GitHub · MAT 202 SC", size=10.5, color=C_MUTED, bold=True)
        add_notes(s, "Fabricio Lupati Azurduy · lámina 2/2. Reproducir el cortometraje y luego pasar a RStudio. Mostrar fileInput, observeEvent, glm, lm y downloadHandler. Cerrar con las tres conclusiones honestas.")

    prs.save(str(PPTX_PATH))
    print(f"PPTX generado: {PPTX_PATH}")


if __name__ == "__main__":
    build_pptx()
