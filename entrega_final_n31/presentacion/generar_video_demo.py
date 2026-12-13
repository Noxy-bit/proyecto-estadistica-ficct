#!/usr/bin/env python3
"""Renderiza video_demo_n31.mp4 (1920x1080, 30 fps, 50s) con música instrumental sintetizada.

Estética editorial estricta: crema #F6F2EB, blanco #FFFFFF, plomo #232629 / #666B70,
grafito #2F343A y terracota suave #B86B4B. Usa exclusivamente datos verificados n = 31.
"""

from __future__ import annotations

import csv
import math
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parents[1]
TABLAS = BASE / "salidas_verificadas" / "tablas"
OUT = Path(__file__).resolve().parent
ASSETS = OUT / "assets"
VIDEO_OUT = OUT / "video_demo_n31.mp4"

W, H = 1920, 1080
FPS = 30
DURATION = 50.0
TOTAL_FRAMES = int(FPS * DURATION)

FONT_BOLD = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"

BG = (246, 242, 235)
WHITE = (255, 255, 255)
BORDER = (226, 221, 212)
INK = (35, 38, 41)
MUTED = (102, 107, 112)
GRAPHITE = (47, 52, 58)
ACCENT = (184, 107, 75)
ACCENT_SOFT = (244, 233, 227)


def fnt(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)


def ease(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def blend(c1: tuple[int, int, int], c2: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    t = max(0.0, min(1.0, t))
    return (int(lerp(c1[0], c2[0], t)), int(lerp(c1[1], c2[1], t)), int(lerp(c1[2], c2[2], t)))


def leer_csv(nombre: str) -> list[dict[str, str]]:
    with (TABLAS / nombre).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_verified_data() -> dict:
    datos = leer_csv("01_datos_preparados.csv")
    datos_id = {int(r["id"]): r for r in datos}
    log_c = {r["termino"]: r for r in leer_csv("regresion_logistica_coeficientes.csv")}
    log_pts = leer_csv("regresion_logistica_ajuste_muestra.csv")
    exp_c = {r["termino"]: r for r in leer_csv("regresion_exponencial_coeficientes.csv")}
    exp_diag = leer_csv("regresion_exponencial_diagnostico.csv")
    probs = {r["evento"]: r for r in leer_csv("07_probabilidades.csv")}
    freq_t = {r["categoria"]: float(r["porcentaje"]) for r in leer_csv("frecuencias_transporte.csv")}
    freq_s = leer_csv("frecuencias_satisfaccion.csv")
    insat = sum(float(r["porcentaje"]) for r in freq_s if r["categoria"].startswith(("1 =", "2 =", "3 =")))

    residuos = [float(r["residuo_log"]) for r in exp_diag]
    smearing = sum(math.exp(r) for r in residuos) / len(residuos)
    log_y = [math.log(float(r["gasto"])) for r in exp_diag]
    m_ly = sum(log_y) / len(log_y)
    r2_log = 1.0 - sum(r * r for r in residuos) / sum((y - m_ly) ** 2 for y in log_y)

    return {
        "n": len(datos),
        "micro_pct": freq_t["Micro o bus"],
        "insat_pct": insat,
        "p_ab_pct": float(probs["P(A dado B)"]["porcentaje"]),
        "log_b0": float(log_c["(Intercept)"]["Estimate"]),
        "log_b1": float(log_c["tiempo10"]["Estimate"]),
        "log_p": float(log_c["tiempo10"]["Pr(>|z|)"]),
        "log_pts": [(float(datos_id[int(r["id"])]["tiempo_min"]), int(r["observado"])) for r in log_pts],
        "exp_b0": float(exp_c["(Intercept)"]["Estimate"]),
        "exp_b1": float(exp_c["tiempo10"]["Estimate"]),
        "smearing": smearing,
        "r2_log": r2_log,
        "exp_pts": [(float(datos_id[int(r["id"])]["tiempo_min"]), float(r["gasto"])) for r in exp_diag],
    }


def synth_music(wav_path: Path, duration: float = DURATION, sr: int = 44100) -> None:
    """Sintetiza pista instrumental cálida estilo lo-fi marimba-piano sin saturación."""
    rng = np.random.default_rng(2026)
    n_samples = int(sr * duration)
    t = np.linspace(0.0, duration, n_samples, endpoint=False)

    # Progresión cálida en Do mayor / La menor (84 BPM -> 1 negra = 0.7143s)
    beat = 60.0 / 84.0
    chords = [
        [261.63, 329.63, 392.00, 493.88, 587.33],  # Cmaj9
        [220.00, 261.63, 329.63, 392.00, 493.88],  # Am9
        [174.61, 220.00, 261.63, 329.63, 392.00],  # Fmaj9
        [196.00, 246.94, 293.66, 329.63, 440.00],  # G6
    ]
    roots = [130.81, 110.00, 87.31, 98.00]

    left = np.zeros(n_samples, dtype=np.float64)
    right = np.zeros(n_samples, dtype=np.float64)

    bar_len = beat * 4.0
    num_bars = int(math.ceil(duration / bar_len))

    for bar in range(num_bars):
        c_idx = bar % len(chords)
        notes = chords[c_idx]
        root = roots[c_idx]
        t_start = bar * bar_len

        # Pad cálido de bajo + quinta
        i0 = int(t_start * sr)
        i1 = min(n_samples, int((t_start + bar_len) * sr))
        if i1 > i0:
            lt = np.linspace(0.0, (i1 - i0) / sr, i1 - i0, endpoint=False)
            env = np.minimum(1.0, lt / 0.18) * np.exp(-lt * 0.45)
            pad = (0.14 * np.sin(2 * np.pi * root * lt) + 0.05 * np.sin(2 * np.pi * (root * 1.5) * lt)) * env
            left[i0:i1] += pad
            right[i0:i1] += pad

        # Arpegio suave de marimba / piano eléctrico (8 corcheas por compás)
        pattern = [0, 2, 1, 3, 2, 4, 3, 1]
        for step, n_i in enumerate(pattern):
            nt = t_start + step * (beat * 0.5)
            if nt >= duration - 0.2:
                break
            freq = notes[n_i]
            j0 = int(nt * sr)
            j1 = min(n_samples, j0 + int(1.6 * sr))
            if j1 <= j0:
                continue
            lt = np.linspace(0.0, (j1 - j0) / sr, j1 - j0, endpoint=False)
            atk = np.minimum(1.0, lt / 0.012)
            dec = np.exp(-lt * 3.4)
            tone = (
                0.70 * np.sin(2 * np.pi * freq * lt)
                + 0.22 * np.sin(2 * np.pi * freq * 2.0 * lt) * np.exp(-lt * 6.0)
                + 0.08 * np.sin(2 * np.pi * freq * 3.0 * lt) * np.exp(-lt * 9.0)
            ) * atk * dec * 0.13
            pan = 0.5 + 0.25 * math.sin(step * 0.9 + bar)
            left[j0:j1] += tone * (1.0 - pan * 0.4)
            right[j0:j1] += tone * (0.6 + pan * 0.4)

    # Pulso rítmico sutil tipo escobilla en tiempos 2 y 4
    total_beats = int(duration / beat)
    for b in range(total_beats):
        if b % 2 == 1:
            bt = b * beat
            k0 = int(bt * sr)
            k1 = min(n_samples, k0 + int(0.09 * sr))
            if k1 > k0:
                lt = np.linspace(0.0, (k1 - k0) / sr, k1 - k0, endpoint=False)
                noise = rng.normal(0.0, 1.0, k1 - k0) * np.exp(-lt * 42.0) * 0.018
                left[k0:k1] += noise
                right[k0:k1] += noise

    # Fade-in (1.5s) y fade-out (2.5s)
    fade_in = np.minimum(1.0, t / 1.5)
    fade_out = np.minimum(1.0, np.maximum(0.0, (duration - t) / 2.5))
    env_master = fade_in * fade_out
    left *= env_master
    right *= env_master

    peak = max(float(np.max(np.abs(left))), float(np.max(np.abs(right))), 1e-6)
    gain = 0.34 / peak
    stereo = np.column_stack((left * gain, right * gain))
    pcm = np.clip(stereo * 32767.0, -32767, 32767).astype(np.int16)

    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def draw_card(d: ImageDraw.ImageDraw, x0: int, y0: int, x1: int, y1: int, accent_left: bool = False) -> None:
    d.rounded_rectangle([x0, y0, x1, y1], radius=22, fill=WHITE, outline=BORDER, width=2)
    if accent_left:
        d.rounded_rectangle([x0, y0 + 16, x0 + 9, y1 - 16], radius=4, fill=ACCENT)


def draw_student_icon(d: ImageDraw.ImageDraw, cx: int, cy: int, s: float, walk_phase: float) -> None:
    """Dibuja silueta minimalista de estudiante caminando."""
    r_head = int(10 * s)
    d.ellipse([cx - r_head, cy - int(46 * s), cx + r_head, cy - int(26 * s)], fill=GRAPHITE)
    # Torso
    d.rounded_rectangle([cx - int(9 * s), cy - int(24 * s), cx + int(9 * s), cy + int(4 * s)], radius=int(5 * s), fill=GRAPHITE)
    # Mochila pequeña terracota
    d.rounded_rectangle([cx - int(15 * s), cy - int(22 * s), cx - int(8 * s), cy - int(3 * s)], radius=int(3 * s), fill=ACCENT)
    # Piernas animadas
    swing = math.sin(walk_phase) * 10 * s
    d.line([(cx - int(2 * s), cy + int(4 * s)), (cx - int(4 * s) + int(swing), cy + int(24 * s))], fill=GRAPHITE, width=max(2, int(5 * s)))
    d.line([(cx + int(2 * s), cy + int(4 * s)), (cx + int(4 * s) - int(swing), cy + int(24 * s))], fill=GRAPHITE, width=max(2, int(5 * s)))


def draw_micro_icon(d: ImageDraw.ImageDraw, x: int, y: int, scale: float = 1.0) -> None:
    """Dibuja ícono minimalista editorial de micro/bus."""
    bw = int(170 * scale)
    bh = int(84 * scale)
    d.rounded_rectangle([x, y, x + bw, y + bh], radius=int(18 * scale), fill=GRAPHITE)
    # Franja terracota
    d.rectangle([x + int(8 * scale), y + int(48 * scale), x + bw - int(8 * scale), y + int(57 * scale)], fill=ACCENT)
    # Ventanas
    for i in range(4):
        wx = x + int((16 + i * 36) * scale)
        d.rounded_rectangle([wx, y + int(14 * scale), wx + int(28 * scale), y + int(40 * scale)], radius=int(5 * scale), fill=WHITE)
    # Ruedas
    for rcx in (x + int(38 * scale), x + bw - int(38 * scale)):
        rr = int(15 * scale)
        d.ellipse([rcx - rr, y + bh - rr + 2, rcx + rr, y + bh + rr + 2], fill=INK, outline=WHITE, width=3)


def draw_campus_icon(d: ImageDraw.ImageDraw, x: int, y: int) -> None:
    """Dibuja silueta minimalista de facultad FICCT-UAGRM."""
    d.rounded_rectangle([x, y, x + 220, y + 145], radius=14, fill=WHITE, outline=BORDER, width=3)
    d.rectangle([x + 18, y + 26, x + 202, y + 48], fill=ACCENT_SOFT)
    d.text((x + 110, y + 37), "FICCT · UAGRM", fill=ACCENT, font=fnt(20, True), anchor="mm")
    for r in range(2):
        for c in range(4):
            vx = x + 26 + c * 44
            vy = y + 66 + r * 30
            d.rounded_rectangle([vx, vy, vx + 30, vy + 18], radius=4, fill=BORDER)
    d.rounded_rectangle([x + 90, y + 115, x + 130, y + 145], radius=4, fill=GRAPHITE)


def load_logos_and_qr():
    uagrm = Image.open(ASSETS / "logo_uagrm_2.png").convert("RGBA")
    ficct = Image.open(ASSETS / "logo_ficct_blanco.png").convert("RGBA")
    qr = Image.open(ASSETS / "qr_github_repo.png").convert("RGBA")

    uagrm.thumbnail((120, 120), Image.Resampling.LANCZOS)
    ficct.thumbnail((120, 120), Image.Resampling.LANCZOS)
    qr.thumbnail((155, 155), Image.Resampling.LANCZOS)
    return uagrm, ficct, qr


def render_frame(frame_idx: int, d_data: dict, assets_imgs: tuple) -> Image.Image:
    t = frame_idx / FPS
    uagrm_img, ficct_img, qr_img = assets_imgs

    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    # Sutil barra superior editorial
    draw.text((96, 62), "MAT 202 · PROBABILIDAD Y ESTADÍSTICA I · GRUPO SC", fill=ACCENT, font=fnt(19, True))
    draw.line([(96, 98), (W - 96, 98)], fill=BORDER, width=2)

    # ESCENA 1 (0 - 10s): Siluetas de estudiantes, micro hacia FICCT, título y n=31
    if t < 10.0:
        p = ease(min(1.0, t / 1.4))
        img.paste(uagrm_img, (W - 335, 36), uagrm_img)
        img.paste(ficct_img, (W - 205, 34), ficct_img)

        y_off = int((1.0 - p) * 28)
        c_title = blend(BG, INK, p)
        c_sub = blend(BG, MUTED, p)
        draw.text((96, 175 + y_off), "Transporte estudiantil", fill=c_title, font=fnt(82, True))
        draw.text((96, 272 + y_off), "FICCT — UAGRM", fill=c_title, font=fnt(82, True))
        draw.text((96, 392 + y_off), "Evidencia real sobre movilidad, tardanza y gasto semanal.", fill=c_sub, font=fnt(30, False))

        # Tarjeta n = 31
        p_badge = ease(max(0.0, (t - 0.5) / 1.1))
        if p_badge > 0.02:
            draw_card(draw, 1340, 195, 1824, 420, accent_left=True)
            draw.text((1395, 232), "n = 31", fill=blend(WHITE, GRAPHITE, p_badge), font=fnt(92, True))
            draw.text((1395, 348), "Corte oficial verificado", fill=blend(WHITE, ACCENT, p_badge), font=fnt(26, True))

        # Escenario animado inferior: ruta de estudiantes y micro hacia FICCT
        draw_card(draw, 96, 520, 1824, 960)
        road_y = 855
        draw.line([(160, road_y), (1530, road_y)], fill=BORDER, width=6)
        route_prog = ease(min(1.0, t / 8.5))
        draw.line([(160, road_y), (160 + int(1340 * route_prog), road_y)], fill=ACCENT, width=6)

        draw_campus_icon(draw, 1545, 710)
        # Estudiantes caminando hacia la parada
        for idx, base_x in enumerate((210, 290, 365)):
            sx = base_x + int(min(1.0, t / 4.0) * 110)
            draw_student_icon(draw, sx, road_y - 26, 1.15, t * 8.0 + idx * 1.4)

        # Micro deslizándose hacia la facultad
        bus_x = 510 + int(ease(min(1.0, max(0.0, (t - 0.8) / 7.5))) * 800)
        draw_micro_icon(draw, bus_x, road_y - 94, scale=1.15)
        draw.text((160, 565), "Trayecto diario hacia la facultad", fill=INK, font=fnt(32, True))
        draw.text((160, 610), "Encuesta real de Google Forms · 11 variables analizadas", fill=MUTED, font=fnt(24, False))

    # ESCENA 2 (10 - 25s): Contadores animados y barras creciendo en vivo
    elif t < 25.0:
        lt = t - 10.0
        draw.text((96, 130), "01 · HALLAZGOS DESCRIPTIVOS Y BAYES", fill=ACCENT, font=fnt(22, True))
        draw.text((96, 168), "Lo que muestran las 31 respuestas reales", fill=INK, font=fnt(52, True))

        cards = [
            ("Uso de micro o bus", d_data["micro_pct"], "%", "28 de 31 estudiantes", GRAPHITE, 0.0),
            ("Mediana de tiempo de ida", 45.0, " min", "Media: 43.15 min (DE 30.66)", ACCENT, 1.4),
            ("Insatisfacción (niveles 1–3)", d_data["insat_pct"], "%", "25 de 31 respuestas", ACCENT, 2.8),
            ("Tardanza dado micro · P(A|B)", d_data["p_ab_pct"], "%", "21 de 28 en micro/bus", GRAPHITE, 4.2),
        ]

        coords = [
            (96, 275, 936, 610),
            (984, 275, 1824, 610),
            (96, 650, 936, 985),
            (984, 650, 1824, 985),
        ]

        for (lbl, target, suf, sub, col, delay), (x0, y0, x1, y1) in zip(cards, coords):
            p = ease(max(0.0, (lt - delay) / 2.2))
            draw_card(draw, x0, y0, x1, y1, accent_left=(col == ACCENT))
            draw.text((x0 + 44, y0 + 36), lbl, fill=MUTED, font=fnt(25, True))
            val = target * p
            val_txt = f"{int(round(val))}{suf}" if suf == " min" else f"{val:.2f}{suf}"
            draw.text((x0 + 44, y0 + 88), val_txt, fill=col, font=fnt(86, True))
            # Barra creciente
            bx0, by0, bx1, by1 = x0 + 44, y0 + 215, x1 - 44, y0 + 239
            draw.rounded_rectangle([bx0, by0, bx1, by1], radius=12, fill=BG, outline=BORDER, width=1)
            ratio = (target / 100.0 if suf == "%" else 45.0 / 120.0) * p
            fw = max(24, int((bx1 - bx0) * ratio))
            if p > 0.02:
                draw.rounded_rectangle([bx0, by0, bx0 + fw, by1], radius=12, fill=col)
            draw.text((x0 + 44, y0 + 265), sub, fill=MUTED, font=fnt(23, False))

    # ESCENA 3 (25 - 42s): Logística + Exponencial + flujo CSV -> R -> Shiny
    elif t < 42.0:
        lt = t - 25.0
        draw.text((96, 126), "02 · MODELOS NO LINEALES Y FLUJO EN R", fill=ACCENT, font=fnt(22, True))
        draw.text((96, 162), "Regresión Logística (n = 31) y Exponencial (n = 30)", fill=INK, font=fnt(46, True))

        # Panel izquierdo: Logística
        lx0, ly0, lx1, ly1 = 96, 245, 936, 785
        draw_card(draw, lx0, ly0, lx1, ly1)
        draw.text((lx0 + 34, ly0 + 26), "Logística binaria · Probabilidad de tardanza", fill=INK, font=fnt(25, True))
        draw.text((lx0 + 34, ly0 + 62), "logit(p) = 0.7649 + 0.0303·(X/10)  |  p = 0.821", fill=MUTED, font=fnt(20, False))

        px0, py0, pw, ph = lx0 + 74, ly0 + 115, 720, 340
        for frac in (0.0, 0.25, 0.5, 0.75, 1.0):
            gy = py0 + ph - int(frac * ph)
            draw.line([(px0, gy), (px0 + pw, gy)], fill=BORDER, width=2)
            draw.text((px0 - 12, gy), f"{int(frac*100)}%", fill=MUTED, font=fnt(16), anchor="rm")

        pts_p = ease(min(1.0, lt / 1.5))
        for idx, (mx, my) in enumerate(d_data["log_pts"]):
            if idx / len(d_data["log_pts"]) <= pts_p:
                cx = px0 + int(((mx - 1.0) / 119.0) * pw)
                jit = ((idx % 5) - 2) * 0.015
                cy = py0 + ph - int((0.93 + jit if my == 1 else 0.07 + jit) * ph)
                fill_c = GRAPHITE if my == 1 else WHITE
                draw.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=fill_c, outline=GRAPHITE, width=2)

        curve_p = ease(max(0.0, (lt - 0.8) / 5.5))
        max_x = 1.0 + 119.0 * curve_p
        prev_pt = None
        for x in range(1, int(max_x) + 1):
            p_val = 1.0 / (1.0 + math.exp(-(d_data["log_b0"] + d_data["log_b1"] * (x / 10.0))))
            pt = (px0 + int(((x - 1.0) / 119.0) * pw), py0 + ph - int(p_val * ph))
            if prev_pt is not None:
                draw.line([prev_pt, pt], fill=GRAPHITE, width=5)
            prev_pt = pt
        if curve_p > 0.37:
            p45 = 1.0 / (1.0 + math.exp(-(d_data["log_b0"] + d_data["log_b1"] * 4.5)))
            cx45 = px0 + int((44.0 / 119.0) * pw)
            cy45 = py0 + ph - int(p45 * ph)
            draw.ellipse([cx45 - 10, cy45 - 10, cx45 + 10, cy45 + 10], fill=ACCENT, outline=WHITE, width=3)
            draw.text((cx45 + 16, cy45 + 24), f"45 min: {p45*100:.2f}%", fill=ACCENT, font=fnt(20, True))
        draw.text((px0, py0 + ph + 18), "1 min", fill=MUTED, font=fnt(16))
        draw.text((px0 + pw, py0 + ph + 18), "120 min", fill=MUTED, font=fnt(16), anchor="ra")

        # Panel derecho: Exponencial
        rx0, ry0, rx1, ry1 = 984, 245, 1824, 785
        draw_card(draw, rx0, ry0, rx1, ry1)
        draw.text((rx0 + 34, ry0 + 26), "Exponencial · Gasto semanal (Bs)", fill=INK, font=fnt(25, True))
        draw.text((rx0 + 34, ry0 + 62), "R² log = 0.1707  |  smearing = 1.4428", fill=MUTED, font=fnt(20, False))

        ex0, ey0, ew, eh = rx0 + 74, ry0 + 115, 720, 340
        for bv in (0, 20, 40, 60, 80):
            gy = ey0 + eh - int((bv / 80.0) * eh)
            draw.line([(ex0, gy), (ex0 + ew, gy)], fill=BORDER, width=2)
            draw.text((ex0 - 12, gy), f"Bs {bv}", fill=MUTED, font=fnt(16), anchor="rm")

        for idx, (mx, my) in enumerate(d_data["exp_pts"]):
            if idx / len(d_data["exp_pts"]) <= pts_p:
                cx = ex0 + int(((mx - 1.0) / 119.0) * ew)
                cy = ey0 + eh - int((my / 80.0) * eh)
                draw.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=GRAPHITE)

        exp_p = ease(max(0.0, (lt - 2.2) / 6.0))
        max_xe = 1.0 + 119.0 * exp_p
        prev_g = prev_s = None
        for x in range(1, int(max_xe) + 1):
            g_val = math.exp(d_data["exp_b0"] + d_data["exp_b1"] * (x / 10.0))
            s_val = g_val * d_data["smearing"]
            pt_g = (ex0 + int(((x - 1.0) / 119.0) * ew), ey0 + eh - int((g_val / 80.0) * eh))
            pt_s = (ex0 + int(((x - 1.0) / 119.0) * ew), ey0 + eh - int((s_val / 80.0) * eh))
            if prev_g is not None:
                draw.line([prev_g, pt_g], fill=GRAPHITE, width=5)
                if x % 3 != 0:
                    draw.line([prev_s, pt_s], fill=ACCENT, width=5)
            prev_g, prev_s = pt_g, pt_s

        if exp_p > 0.34:
            g40 = math.exp(d_data["exp_b0"] + d_data["exp_b1"] * 4.0)
            s40 = g40 * d_data["smearing"]
            cx40 = ex0 + int((39.0 / 119.0) * ew)
            cyg = ey0 + eh - int((g40 / 80.0) * eh)
            cys = ey0 + eh - int((s40 / 80.0) * eh)
            draw.ellipse([cx40 - 9, cyg - 9, cx40 + 9, cyg + 9], fill=GRAPHITE, outline=WHITE, width=3)
            draw.ellipse([cx40 - 10, cys - 10, cx40 + 10, cys + 10], fill=ACCENT, outline=WHITE, width=3)
            draw.text((ex0 + 14, ey0 + 10), f"40 min: smearing Bs {s40:.2f}", fill=ACCENT, font=fnt(20, True))
            draw.text((ex0 + 14, ey0 + 38), f"40 min: geométrica Bs {g40:.2f}", fill=GRAPHITE, font=fnt(20, True))
        draw.text((ex0, ey0 + eh + 18), "1 min", fill=MUTED, font=fnt(16))
        draw.text((ex0 + ew, ey0 + eh + 18), "120 min", fill=MUTED, font=fnt(16), anchor="ra")

        # Flujo CSV -> R (stats) -> Shiny abajo
        draw_card(draw, 96, 825, 1824, 985)
        nodes = ["CSV real (n = 31)", "R · stats (glm, lm)", "Shiny interactivo"]
        active_node = min(2, int(max(0.0, (lt - 7.5) / 2.2))) if lt > 7.5 else -1
        for i, n_txt in enumerate(nodes):
            nx0 = 150 + i * 570
            nx1 = nx0 + 460
            is_act = (i == active_node) or (lt > 14.0)
            fill_n = GRAPHITE if is_act else BG
            txt_c = WHITE if is_act else INK
            draw.rounded_rectangle([nx0, 862, nx1, 948], radius=14, fill=fill_n, outline=ACCENT if is_act else BORDER, width=3)
            draw.text(((nx0 + nx1) // 2, 905), n_txt, fill=txt_c, font=fnt(25, True), anchor="mm")
            if i < 2:
                ax0, ay = nx1 + 24, 905
                ax1 = nx1 + 86
                draw.line([(ax0, ay), (ax1, ay)], fill=ACCENT, width=5)
                draw.polygon([(ax1, ay - 9), (ax1 + 14, ay), (ax1, ay + 9)], fill=ACCENT)

    # ESCENA 4 (42 - 50s): Cierre limpio con integrantes, MAT 202 - SC y QR discreto
    else:
        lt = t - 42.0
        p = ease(min(1.0, lt / 1.0))
        img.paste(uagrm_img, (96, 140), uagrm_img)
        img.paste(ficct_img, (230, 138), ficct_img)

        draw.text((400, 152), "MAT 202 — Probabilidad y Estadística I · Grupo SC", fill=ACCENT, font=fnt(26, True))
        draw.text((400, 198), "Docente: Ing. Diego Antequera Virhuez", fill=INK, font=fnt(34, True))
        draw.text((400, 248), "Corte oficial verificado: n = 31 respuestas reales", fill=MUTED, font=fnt(24, False))

        equipo = [
            ("Saul Pedrazas Yepez", "Reg. 226017885"),
            ("Oscar Alejandro Nava Orihuela", "Reg. 226037215"),
            ("Matías Cesar Montaño Salamanca", "Reg. 226037150"),
            ("Fabricio Lupati Azurduy", "Reg. 226111652"),
        ]
        for i, (nom, reg) in enumerate(equipo):
            cx0 = 96 + (i % 2) * 760
            cy0 = 360 + (i // 2) * 210
            draw_card(draw, cx0, cy0, cx0 + 720, cy0 + 170, accent_left=True)
            draw.text((cx0 + 42, cy0 + 48), nom, fill=blend(WHITE, INK, p), font=fnt(31, True))
            draw.text((cx0 + 42, cy0 + 102), reg, fill=blend(WHITE, MUTED, p), font=fnt(24, False))

        # QR discreto esquina inferior derecha
        draw_card(draw, 1610, 740, 1824, 985)
        img.paste(qr_img, (1640, 760), qr_img)
        draw.text((1717, 945), "Repositorio", fill=MUTED, font=fnt(20, True), anchor="mm")

        draw.text((96, 865), "Gracias por su atención", fill=INK, font=fnt(44, True))
        draw.text((96, 925), "github.com/Noxy-bit/proyecto-estadistica-ficct", fill=MUTED, font=fnt(24, False))

    # Fade suave al final (48.8 - 50.0s)
    if t > 48.8:
        fade = min(1.0, (t - 48.8) / 1.2)
        bg_img = Image.new("RGB", (W, H), BG)
        img = Image.blend(img, bg_img, fade)

    return img


def main() -> None:
    d_data = load_verified_data()
    assets_imgs = load_logos_and_qr()

    with tempfile.TemporaryDirectory() as td:
        wav_path = Path(td) / "music.wav"
        synth_music(wav_path)

        cmd = [
            "ffmpeg", "-y",
            "-f", "rawvideo",
            "-vcodec", "rawvideo",
            "-pix_fmt", "rgb24",
            "-s", f"{W}x{H}",
            "-r", str(FPS),
            "-i", "-",
            "-i", str(wav_path),
            "-c:v", "libx264",
            "-preset", "medium",
            "-crf", "18",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac",
            "-b:a", "192k",
            "-shortest",
            "-movflags", "+faststart",
            str(VIDEO_OUT),
        ]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        assert proc.stdin is not None
        for idx in range(TOTAL_FRAMES):
            frame = render_frame(idx, d_data, assets_imgs)
            proc.stdin.write(frame.tobytes())
        proc.stdin.close()
        stderr = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"ffmpeg falló ({ret}): {stderr}")

    print(f"Video generado: {VIDEO_OUT}")


if __name__ == "__main__":
    main()
