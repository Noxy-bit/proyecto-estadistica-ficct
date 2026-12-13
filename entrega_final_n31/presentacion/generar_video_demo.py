#!/usr/bin/env python3
"""Renderiza video_demo_n31.mp4 (1920x1080, 30 fps, 60 s) con ejecución real de Shiny.

Cortometraje editorial en blanco, crema y plomo. Usa exclusivamente salidas
verificadas n = 31 y capturas auténticas de la app R/Shiny corriendo en Chromium.
"""

from __future__ import annotations

import csv
import math
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

BASE = Path(__file__).resolve().parents[1]
TABLAS = BASE / "salidas_verificadas" / "tablas"
OUT = Path(__file__).resolve().parent
ASSETS = OUT / "assets"
SHINY_SHOTS = ASSETS / "shiny_real"
VIDEO_OUT = OUT / "video_demo_n31.mp4"

W, H = 1920, 1080
FPS = 30
DURATION = 60.0
TOTAL_FRAMES = int(FPS * DURATION)

def pick_font(*candidates: str) -> str:
    for candidate in candidates:
        if Path(candidate).exists():
            return candidate
    raise FileNotFoundError(f"No se encontró ninguna fuente: {candidates}")


FONT_BOLD = pick_font(
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
)
FONT_REG = pick_font(
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
)
FONT_MONO = pick_font(
    "/usr/share/fonts/truetype/noto/NotoSansMono-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
)
FONT_MONO_BOLD = pick_font(
    "/usr/share/fonts/truetype/noto/NotoSansMono-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
)

BG = (246, 242, 235)
WHITE = (255, 255, 255)
BORDER = (226, 221, 212)
INK = (35, 38, 41)
MUTED = (102, 107, 112)
GRAPHITE = (47, 52, 58)
ACCENT = (184, 107, 75)
SAGE = (79, 109, 90)
ACCENT_SOFT = (244, 233, 227)
SAGE_SOFT = (232, 238, 233)


def fnt(size: int, bold: bool = False, mono: bool = False) -> ImageFont.FreeTypeFont:
    path = FONT_MONO_BOLD if mono and bold else FONT_MONO if mono else FONT_BOLD if bold else FONT_REG
    return ImageFont.truetype(path, size)


def ease(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def ease_io(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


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
        "trafico_pct": 45.1612903225806,
        "tarde_pct": float(probs["P(A): tarde"]["porcentaje"]),
        "p_ab_pct": float(probs["P(A dado B)"]["porcentaje"]),
        "log_b0": float(log_c["(Intercept)"]["Estimate"]),
        "log_b1": float(log_c["tiempo10"]["Estimate"]),
        "log_p": float(log_c["tiempo10"]["Pr(>|z|)"]),
        "log_or": float(log_c["tiempo10"]["razon_odds"]),
        "log_pts": [(float(datos_id[int(r["id"])]["tiempo_min"]), int(r["observado"])) for r in log_pts],
        "exp_b0": float(exp_c["(Intercept)"]["Estimate"]),
        "exp_b1": float(exp_c["tiempo10"]["Estimate"]),
        "exp_p": float(exp_c["tiempo10"]["Pr(>|t|)"]),
        "smearing": smearing,
        "r2_log": r2_log,
        "exp_pts": [(float(datos_id[int(r["id"])]["tiempo_min"]), float(r["gasto"])) for r in exp_diag],
    }


def synth_music(wav_path: Path, duration: float = DURATION, sr: int = 44100) -> None:
    """Pista instrumental cálida tipo marimba/piano, estéreo, sin voz."""
    rng = np.random.default_rng(2026)
    n_samples = int(sr * duration)
    t = np.linspace(0.0, duration, n_samples, endpoint=False)
    beat = 60.0 / 84.0
    chords = [
        [261.63, 329.63, 392.00, 493.88, 587.33],
        [220.00, 261.63, 329.63, 392.00, 493.88],
        [174.61, 220.00, 261.63, 329.63, 392.00],
        [196.00, 246.94, 293.66, 329.63, 440.00],
    ]
    roots = [130.81, 110.00, 87.31, 98.00]
    left = np.zeros(n_samples, dtype=np.float64)
    right = np.zeros(n_samples, dtype=np.float64)
    bar_len = beat * 4.0

    for bar in range(int(math.ceil(duration / bar_len))):
        c_idx = bar % len(chords)
        notes = chords[c_idx]
        root = roots[c_idx]
        t_start = bar * bar_len
        i0 = int(t_start * sr)
        i1 = min(n_samples, int((t_start + bar_len) * sr))
        if i1 > i0:
            lt = np.linspace(0.0, (i1 - i0) / sr, i1 - i0, endpoint=False)
            env = np.minimum(1.0, lt / 0.20) * np.exp(-lt * 0.42)
            pad = (0.13 * np.sin(2 * np.pi * root * lt) + 0.045 * np.sin(2 * np.pi * root * 1.5 * lt)) * env
            left[i0:i1] += pad
            right[i0:i1] += pad

        pattern = [0, 2, 1, 3, 2, 4, 3, 1]
        for step, n_i in enumerate(pattern):
            nt = t_start + step * beat * 0.5
            if nt >= duration - 0.15:
                continue
            freq = notes[n_i]
            j0 = int(nt * sr)
            j1 = min(n_samples, j0 + int(1.55 * sr))
            if j1 <= j0:
                continue
            lt = np.linspace(0.0, (j1 - j0) / sr, j1 - j0, endpoint=False)
            atk = np.minimum(1.0, lt / 0.012)
            dec = np.exp(-lt * 3.25)
            tone = (0.70 * np.sin(2 * np.pi * freq * lt)
                    + 0.20 * np.sin(2 * np.pi * freq * 2.0 * lt) * np.exp(-lt * 6.0)
                    + 0.07 * np.sin(2 * np.pi * freq * 3.0 * lt) * np.exp(-lt * 9.0)) * atk * dec * 0.12
            pan = 0.5 + 0.25 * math.sin(step * 0.9 + bar)
            left[j0:j1] += tone * (1.0 - pan * 0.4)
            right[j0:j1] += tone * (0.6 + pan * 0.4)

    for b in range(int(duration / beat)):
        if b % 2 == 1:
            bt = b * beat
            k0 = int(bt * sr)
            k1 = min(n_samples, k0 + int(0.085 * sr))
            if k1 > k0:
                lt = np.linspace(0.0, (k1 - k0) / sr, k1 - k0, endpoint=False)
                noise = rng.normal(0.0, 1.0, k1 - k0) * np.exp(-lt * 44.0) * 0.016
                left[k0:k1] += noise
                right[k0:k1] += noise

    fade_in = np.minimum(1.0, t / 1.4)
    fade_out = np.minimum(1.0, np.maximum(0.0, (duration - t) / 2.7))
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
    d.rounded_rectangle([x0 + 5, y0 + 8, x1 + 5, y1 + 8], radius=24, fill=(233, 228, 220))
    d.rounded_rectangle([x0, y0, x1, y1], radius=22, fill=WHITE, outline=BORDER, width=2)
    if accent_left:
        d.rounded_rectangle([x0, y0 + 16, x0 + 9, y1 - 16], radius=4, fill=ACCENT)


def draw_student_icon(d: ImageDraw.ImageDraw, cx: int, cy: int, s: float, walk_phase: float) -> None:
    r_head = int(10 * s)
    d.ellipse([cx - r_head, cy - int(46 * s), cx + r_head, cy - int(26 * s)], fill=GRAPHITE)
    d.rounded_rectangle([cx - int(9 * s), cy - int(24 * s), cx + int(9 * s), cy + int(4 * s)], radius=int(5 * s), fill=GRAPHITE)
    d.rounded_rectangle([cx - int(15 * s), cy - int(22 * s), cx - int(8 * s), cy - int(3 * s)], radius=int(3 * s), fill=ACCENT)
    swing = math.sin(walk_phase) * 10 * s
    d.line([(cx - int(2 * s), cy + int(4 * s)), (cx - int(4 * s) + int(swing), cy + int(24 * s))], fill=GRAPHITE, width=max(2, int(5 * s)))
    d.line([(cx + int(2 * s), cy + int(4 * s)), (cx + int(4 * s) - int(swing), cy + int(24 * s))], fill=GRAPHITE, width=max(2, int(5 * s)))


def draw_micro_icon(d: ImageDraw.ImageDraw, x: int, y: int, scale: float = 1.0, color=GRAPHITE) -> None:
    bw, bh = int(126 * scale), int(62 * scale)
    d.rounded_rectangle([x, y, x + bw, y + bh], radius=int(13 * scale), fill=color)
    d.rectangle([x + int(7 * scale), y + int(37 * scale), x + bw - int(7 * scale), y + int(44 * scale)], fill=ACCENT)
    for i in range(3):
        wx = x + int((13 + i * 34) * scale)
        d.rounded_rectangle([wx, y + int(11 * scale), wx + int(25 * scale), y + int(31 * scale)], radius=int(4 * scale), fill=WHITE)
    for rcx in (x + int(29 * scale), x + bw - int(29 * scale)):
        rr = int(11 * scale)
        d.ellipse([rcx - rr, y + bh - rr + 2, rcx + rr, y + bh + rr + 2], fill=INK, outline=WHITE, width=max(1, int(2 * scale)))


def draw_moto_icon(d: ImageDraw.ImageDraw, x: int, y: int, scale: float = 1.0) -> None:
    rr = int(10 * scale)
    d.ellipse([x, y + int(20 * scale), x + rr * 2, y + int(20 * scale) + rr * 2], outline=GRAPHITE, width=max(2, int(4 * scale)))
    d.ellipse([x + int(54 * scale), y + int(20 * scale), x + int(54 * scale) + rr * 2, y + int(20 * scale) + rr * 2], outline=GRAPHITE, width=max(2, int(4 * scale)))
    d.line([(x + rr, y + int(30 * scale)), (x + int(29 * scale), y + int(10 * scale)), (x + int(48 * scale), y + int(30 * scale))], fill=ACCENT, width=max(2, int(5 * scale)))
    d.line([(x + int(29 * scale), y + int(10 * scale)), (x + int(58 * scale), y + int(10 * scale))], fill=GRAPHITE, width=max(2, int(4 * scale)))


def draw_campus_icon(d: ImageDraw.ImageDraw, x: int, y: int, scale: float = 1.0) -> None:
    ww, hh = int(178 * scale), int(112 * scale)
    d.rounded_rectangle([x, y, x + ww, y + hh], radius=int(12 * scale), fill=WHITE, outline=BORDER, width=max(1, int(2 * scale)))
    d.rectangle([x + int(14 * scale), y + int(18 * scale), x + ww - int(14 * scale), y + int(35 * scale)], fill=ACCENT_SOFT)
    d.text((x + ww // 2, y + int(27 * scale)), "FICCT · UAGRM", fill=ACCENT, font=fnt(max(10, int(15 * scale)), True), anchor="mm")
    for r in range(2):
        for c in range(4):
            vx = x + int((20 + c * 36) * scale)
            vy = y + int((50 + r * 24) * scale)
            d.rounded_rectangle([vx, vy, vx + int(23 * scale), vy + int(13 * scale)], radius=3, fill=BORDER)
    d.rounded_rectangle([x + int(73 * scale), y + int(89 * scale), x + int(105 * scale), y + hh], radius=3, fill=GRAPHITE)


def draw_coin(d: ImageDraw.ImageDraw, cx: int, cy: int, r: int, label: str = "Bs") -> None:
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(226, 190, 128), outline=ACCENT, width=max(2, r // 8))
    d.text((cx, cy), label, fill=GRAPHITE, font=fnt(max(10, int(r * 0.68)), True), anchor="mm")


def draw_clock(d: ImageDraw.ImageDraw, cx: int, cy: int, r: int, minutes: float) -> None:
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=WHITE, outline=GRAPHITE, width=5)
    for m in range(0, 60, 5):
        a = -math.pi / 2 + m / 60 * math.tau
        r1 = r - (13 if m % 15 == 0 else 8)
        x0, y0 = cx + math.cos(a) * r1, cy + math.sin(a) * r1
        x1, y1 = cx + math.cos(a) * (r - 3), cy + math.sin(a) * (r - 3)
        d.line([(x0, y0), (x1, y1)], fill=MUTED, width=2)
    a = -math.pi / 2 + (minutes / 60.0) * math.tau
    x1, y1 = cx + math.cos(a) * (r - 24), cy + math.sin(a) * (r - 24)
    d.line([(cx, cy), (x1, y1)], fill=ACCENT, width=7)
    d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=GRAPHITE)


def dashed_rect(d: ImageDraw.ImageDraw, box: tuple[int, int, int, int], color, width: int = 2, dash: int = 12, gap: int = 9) -> None:
    x0, y0, x1, y1 = box
    for x in range(x0, x1, dash + gap):
        d.line([(x, y0), (min(x + dash, x1), y0)], fill=color, width=width)
        d.line([(x, y1), (min(x + dash, x1), y1)], fill=color, width=width)
    for y in range(y0, y1, dash + gap):
        d.line([(x0, y), (x0, min(y + dash, y1))], fill=color, width=width)
        d.line([(x1, y), (x1, min(y + dash, y1))], fill=color, width=width)


def draw_progress_bar(d: ImageDraw.ImageDraw, x0: int, y0: int, x1: int, y1: int, ratio: float, color) -> None:
    d.rounded_rectangle([x0, y0, x1, y1], radius=(y1 - y0) // 2, fill=BG, outline=BORDER, width=1)
    fw = int((x1 - x0) * max(0.0, min(1.0, ratio)))
    if fw > 8:
        d.rounded_rectangle([x0, y0, x0 + fw, y1], radius=(y1 - y0) // 2, fill=color)


def load_assets() -> dict:
    uagrm = Image.open(ASSETS / "logo_uagrm_2.png").convert("RGBA")
    ficct = Image.open(ASSETS / "logo_ficct_blanco.png").convert("RGBA")
    qr = Image.open(ASSETS / "qr_github_repo.png").convert("RGBA")
    uagrm.thumbnail((118, 118), Image.Resampling.LANCZOS)
    ficct.thumbnail((118, 118), Image.Resampling.LANCZOS)
    qr.thumbnail((154, 154), Image.Resampling.LANCZOS)

    shots = []
    names = [
        "01_inicio.png", "02_csv_cargado.png", "03_procesando.png", "04_resultados.png",
        "05_tablas.png", "06_graficos.png", "07_regresiones.png",
    ]
    for name in names:
        path = SHINY_SHOTS / name
        if not path.exists():
            raise FileNotFoundError(f"Falta captura real Shiny: {path}. Ejecuta capturar_shiny_real.py")
        im = Image.open(path).convert("RGB")
        im = ImageOps.contain(im, (1055, 610), Image.Resampling.LANCZOS)
        shots.append(im)
    return {"uagrm": uagrm, "ficct": ficct, "qr": qr, "shots": shots}


def paste_shot_in_browser(img: Image.Image, shot: Image.Image, box: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x0, y0, x1, y1], radius=18, fill=WHITE, outline=BORDER, width=2)
    d.rounded_rectangle([x0, y0, x1, y0 + 42], radius=18, fill=(250, 248, 244), outline=BORDER, width=1)
    d.rectangle([x0, y0 + 24, x1, y0 + 42], fill=(250, 248, 244))
    for i, col in enumerate((ACCENT, SAGE, BORDER)):
        d.ellipse([x0 + 18 + i * 20, y0 + 15, x0 + 29 + i * 20, y0 + 26], fill=col)
    d.rounded_rectangle([x0 + 90, y0 + 9, x1 - 22, y0 + 34], radius=11, fill=BG, outline=BORDER)
    d.text((x0 + 108, y0 + 21), "127.0.0.1:3841 · Shiny local · ejecución real", fill=MUTED, font=fnt(15, False), anchor="lm")
    sx = x0 + (x1 - x0 - shot.width) // 2
    sy = y0 + 52 + max(0, (y1 - y0 - 60 - shot.height) // 2)
    img.paste(shot, (sx, sy))


def draw_scene1(img: Image.Image, d: ImageDraw.ImageDraw, t: float, data: dict, assets: dict) -> None:
    p = ease(min(1.0, t / 1.2))
    img.paste(assets["uagrm"], (1685, 34), assets["uagrm"])
    img.paste(assets["ficct"], (1810, 32), assets["ficct"])
    d.text((82, 54), "MAT 202 · PROBABILIDAD Y ESTADÍSTICA I · GRUPO SC", fill=ACCENT, font=fnt(20, True))
    d.line([(82, 94), (1838, 94)], fill=BORDER, width=2)

    # Mapa editorial de anillos
    draw_card(d, 82, 132, 1138, 972)
    d.text((126, 165), "Santa Cruz de la Sierra", fill=blend(WHITE, INK, p), font=fnt(45, True))
    d.text((126, 220), "Anillos concéntricos 1.º–9.º · campus en el 2.º anillo", fill=MUTED, font=fnt(22, False))

    cx, cy = 610, 585
    radii = [34 + i * 29 for i in range(9)]
    ring_cols = [(227, 220, 209), (219, 210, 197), (210, 200, 185), (201, 190, 174), (191, 179, 163), (180, 167, 150), (168, 155, 139), (154, 142, 128), (139, 128, 116)]
    for i in range(8, -1, -1):
        r = radii[i]
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=ring_cols[i], width=17)
        if i in (0, 2, 4, 6, 8):
            d.text((cx + 5, cy - r + 2), f"{i + 1}.º", fill=MUTED, font=fnt(15, True))

    dashed_rect(d, (122, 280, 1096, 935), (181, 172, 160), width=2, dash=14, gap=10)
    d.text((145, 296), "Fuera de los anillos", fill=MUTED, font=fnt(17, True))

    # Campus en el segundo anillo
    ca = -0.62
    cr = radii[1]
    ccx, ccy = cx + math.cos(ca) * cr, cy + math.sin(ca) * cr
    draw_campus_icon(d, int(ccx - 80), int(ccy - 58), 0.9)
    d.ellipse([ccx - 8, ccy - 8, ccx + 8, ccy + 8], fill=ACCENT, outline=WHITE, width=3)

    # Vehículos circulando en distintos anillos
    vehicles = [
        (2, 0.38, 0.2, "micro"), (4, -0.30, 2.0, "trufi"), (6, 0.25, 3.3, "micro"), (7, -0.20, 4.4, "moto"), (3, 0.31, 5.1, "moto")
    ]
    for ring_i, speed, offset, kind in vehicles:
        r = radii[ring_i]
        a = offset + t * speed
        vx, vy = cx + math.cos(a) * r, cy + math.sin(a) * r
        if kind == "moto":
            draw_moto_icon(d, int(vx - 35), int(vy - 30), 0.72)
        else:
            draw_micro_icon(d, int(vx - 55), int(vy - 28), 0.72, GRAPHITE if kind == "micro" else SAGE)

    # Parada con estudiantes esperando
    stop_a = 1.95
    sr = radii[3]
    sx, sy = cx + math.cos(stop_a) * sr, cy + math.sin(stop_a) * sr
    d.line([(sx - 78, sy + 20), (sx + 80, sy + 20)], fill=ACCENT, width=5)
    for k in range(4):
        draw_student_icon(d, int(sx - 52 + k * 34), int(sy + 13), 0.62, t * 8 + k)

    # Panel derecho: reloj hacia mediana
    draw_card(d, 1170, 132, 1838, 430, accent_left=True)
    d.text((1218, 165), "Reloj de trayecto", fill=MUTED, font=fnt(21, True))
    clock_minutes = min(45.0, t / 12.0 * 45.0)
    draw_clock(d, 1345, 292, 82, clock_minutes)
    d.text((1495, 210), f"{clock_minutes:04.1f} min", fill=INK, font=fnt(58, True))
    d.text((1498, 282), "mediana verificada: 45.00 min", fill=MUTED, font=fnt(22, False))
    d.text((1498, 322), "media: 43.15 min · DE 30.66", fill=ACCENT, font=fnt(20, True))

    # Panel derecho: monedas / gasto
    draw_card(d, 1170, 455, 1838, 690)
    d.text((1218, 488), "Gasto semanal acumulado", fill=MUTED, font=fnt(21, True))
    amount = lerp(0, 18.16, ease(min(1, t / 12.5)))
    d.text((1218, 535), f"Bs {amount:05.2f}", fill=GRAPHITE, font=fnt(56, True))
    for i in range(10):
        visible = (t / 13.0) * 10
        if i < visible:
            yy = 640 - (i % 3) * 15
            xx = 1540 + (i // 3) * 54
            draw_coin(d, xx, yy, 24)
    draw_progress_bar(d, 1218, 630, 1450, 650, amount / 25.0, ACCENT)
    d.text((1218, 657), "mediana Bs 10 · media Bs 18.16", fill=MUTED, font=fnt(18, False))

    # Panel derecho: tráfico y tardanza
    draw_card(d, 1170, 715, 1838, 972)
    d.text((1218, 748), "Tráfico percibido y tardanza", fill=MUTED, font=fnt(21, True))
    ratio = ease(min(1, t / 11.5)) * data["tarde_pct"] / 100.0
    d.text((1218, 802), f"{data['tarde_pct'] * ease(min(1, t / 11.5)):.2f}%", fill=ACCENT, font=fnt(62, True))
    d.text((1218, 873), "llegó tarde al menos una vez", fill=MUTED, font=fnt(21, False))
    draw_progress_bar(d, 1218, 910, 1788, 932, ratio, GRAPHITE)
    for i in range(6):
        bx = 1490 + i * 48
        by = 804 + (i % 2) * 24
        draw_micro_icon(d, bx, by, 0.30, SAGE if i % 3 == 0 else GRAPHITE)


def draw_code_panel(d: ImageDraw.ImageDraw, lt: float) -> None:
    draw_card(d, 82, 152, 662, 952)
    d.text((124, 188), "proyecto_shiny.R", fill=INK, font=fnt(30, True), mono=True)
    d.text((124, 232), "funciones reales ejecutadas", fill=MUTED, font=fnt(19, False))

    lines = [
        ("analizar_encuesta <- function(archivo) {", GRAPHITE, True),
        ("  original <- read.csv(archivo, encoding='UTF-8')", INK, False),
        ("  quantile(x, c(.25,.75,.9), type=7)", SAGE, False),
        ("}", MUTED, False),
        ("m <- stats::glm(evento ~ tiempo10,", ACCENT, True),
        ("                 family=binomial(link='logit'))", ACCENT, False),
        ("m <- stats::lm(log(gasto_bs) ~ tiempo10,", SAGE, True),
        ("               data=ze)", SAGE, False),
        ("fileInput('csv', 'Selecciona el CSV')", GRAPHITE, False),
        ("observeEvent(input$ejecutar, { ... })", GRAPHITE, False),
        ("downloadHandler(filename=..., content=...)", GRAPHITE, False),
    ]
    y = 292
    active = min(len(lines) - 1, int(lt / 1.15))
    for i, (txt, col, bold) in enumerate(lines):
        if i == active:
            d.rounded_rectangle([112, y - 8, 630, y + 31], radius=8, fill=ACCENT_SOFT if col == ACCENT else SAGE_SOFT)
        d.text((124, y), txt, fill=col, font=fnt(19, bold, mono=True))
        y += 54

    # Cursor editorial parpadeante
    if int(lt * 2) % 2 == 0:
        cy = 292 + active * 54 + 8
        d.rectangle([604, cy - 8, 610, cy + 20], fill=ACCENT)


def shot_index_and_blend(lt: float) -> tuple[int, int, float, str]:
    stops = [
        (0.0, 0, "App Shiny lista"),
        (2.2, 1, "CSV original cargado"),
        (4.2, 2, "Analizando respuestas"),
        (6.0, 3, "31 respuestas procesadas"),
        (8.8, 4, "Tablas verificadas"),
        (11.2, 5, "Gráficos reales"),
        (13.8, 6, "Regresiones documentadas"),
    ]
    idx = 0
    label = stops[0][2]
    for start, i, lab in stops:
        if lt >= start:
            idx, label = i, lab
    next_idx = min(idx + 1, 6)
    next_start = next((s for s, i, _ in stops if i == next_idx), 999)
    blendp = 0.0
    if idx < 6 and 0 < next_start - lt < 0.45:
        blendp = ease((0.45 - (next_start - lt)) / 0.45)
    return idx, next_idx, blendp, label


def draw_scene2(img: Image.Image, d: ImageDraw.ImageDraw, lt: float, assets: dict) -> None:
    d.text((82, 54), "02 · CÓDIGO R Y EJECUCIÓN REAL", fill=ACCENT, font=fnt(20, True))
    d.line([(82, 94), (1838, 94)], fill=BORDER, width=2)
    d.text((82, 112), "De archivo CSV a resultados reproducibles", fill=INK, font=fnt(39, True))

    draw_code_panel(d, lt)

    idx, next_idx, bp, label = shot_index_and_blend(lt)
    shot = assets["shots"][idx]
    if bp > 0 and next_idx != idx:
        shot = Image.blend(shot, assets["shots"][next_idx], bp)
    paste_shot_in_browser(img, shot, (700, 190, 1838, 905))

    # Estado de la captura real
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([730, 920, 1400, 956], radius=18, fill=GRAPHITE)
    d.ellipse([752, 932, 764, 944], fill=SAGE)
    d.text((778, 938), label, fill=WHITE, font=fnt(18, True), anchor="lm")
    d.text((1838, 938), "Chromium headless · n = 31", fill=MUTED, font=fnt(17, True), anchor="rm")


def draw_kpi_card(d: ImageDraw.ImageDraw, box, label: str, target: float, suffix: str, sub: str, color, progress: float) -> None:
    x0, y0, x1, y1 = box
    draw_card(d, x0, y0, x1, y1, accent_left=(color == ACCENT))
    d.text((x0 + 35, y0 + 28), label, fill=MUTED, font=fnt(21, True))
    val = target * progress
    txt = f"{val:.2f}{suffix}"
    d.text((x0 + 35, y0 + 76), txt, fill=color, font=fnt(56, True))
    draw_progress_bar(d, x0 + 35, y1 - 76, x1 - 35, y1 - 52, (target / 100.0) * progress, color)
    d.text((x0 + 35, y1 - 40), sub, fill=MUTED, font=fnt(17, False))


def chart_axes(d: ImageDraw.ImageDraw, px0: int, py0: int, pw: int, ph: int, yticks: list[float], yfmt) -> None:
    for v in yticks:
        gy = py0 + ph - int(v * ph)
        d.line([(px0, gy), (px0 + pw, gy)], fill=BORDER, width=2)
        d.text((px0 - 12, gy), yfmt(v), fill=MUTED, font=fnt(15), anchor="rm")


def draw_logistic_chart(d: ImageDraw.ImageDraw, box, data: dict, point_p: float, curve_p: float) -> None:
    x0, y0, x1, y1 = box
    draw_card(d, x0, y0, x1, y1)
    d.text((x0 + 30, y0 + 24), "Logística · probabilidad de tardanza", fill=INK, font=fnt(23, True))
    d.text((x0 + 30, y0 + 58), "p = 0.821 · OR 1.0308 por 10 min", fill=MUTED, font=fnt(17, False))
    px0, py0, pw, ph = x0 + 64, y0 + 100, x1 - x0 - 112, y1 - y0 - 158
    chart_axes(d, px0, py0, pw, ph, [0, .25, .5, .75, 1], lambda v: f"{int(v*100)}%")

    for idx, (mx, my) in enumerate(data["log_pts"]):
        if idx / len(data["log_pts"]) <= point_p:
            cx = px0 + int(((mx - 1.0) / 119.0) * pw)
            jit = ((idx % 5) - 2) * 0.015
            cy = py0 + ph - int((0.93 + jit if my == 1 else 0.07 + jit) * ph)
            fill_c = GRAPHITE if my == 1 else WHITE
            d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=fill_c, outline=GRAPHITE, width=2)

    max_x = 1.0 + 119.0 * curve_p
    prev = None
    for x in range(1, int(max_x) + 1):
        pval = 1.0 / (1.0 + math.exp(-(data["log_b0"] + data["log_b1"] * (x / 10.0))))
        pt = (px0 + int(((x - 1.0) / 119.0) * pw), py0 + ph - int(pval * ph))
        if prev:
            d.line([prev, pt], fill=GRAPHITE, width=4)
        prev = pt
    if curve_p > 0.36:
        p45 = 1.0 / (1.0 + math.exp(-(data["log_b0"] + data["log_b1"] * 4.5)))
        cx45 = px0 + int((44.0 / 119.0) * pw)
        cy45 = py0 + ph - int(p45 * ph)
        d.ellipse([cx45 - 9, cy45 - 9, cx45 + 9, cy45 + 9], fill=ACCENT, outline=WHITE, width=3)
        d.text((cx45 + 15, cy45 + 14), f"45 min · {p45*100:.2f}%", fill=ACCENT, font=fnt(17, True))
    d.text((px0, py0 + ph + 15), "1 min", fill=MUTED, font=fnt(14))
    d.text((px0 + pw, py0 + ph + 15), "120 min", fill=MUTED, font=fnt(14), anchor="ra")


def draw_exp_chart(d: ImageDraw.ImageDraw, box, data: dict, point_p: float, curve_p: float) -> None:
    x0, y0, x1, y1 = box
    draw_card(d, x0, y0, x1, y1)
    d.text((x0 + 30, y0 + 24), "Exponencial · gasto semanal", fill=INK, font=fnt(23, True))
    d.text((x0 + 30, y0 + 58), "+14.22% /10 min · R² log 0.1707 · p 0.0232", fill=MUTED, font=fnt(17, False))
    px0, py0, pw, ph = x0 + 70, y0 + 100, x1 - x0 - 112, y1 - y0 - 158

    def yfrac(v):
        return min(1.0, max(0.0, v / 80.0))

    for bv in (0, 20, 40, 60, 80):
        gy = py0 + ph - int((bv / 80.0) * ph)
        d.line([(px0, gy), (px0 + pw, gy)], fill=BORDER, width=2)
        d.text((px0 - 12, gy), f"Bs {bv}", fill=MUTED, font=fnt(15), anchor="rm")

    for idx, (mx, my) in enumerate(data["exp_pts"]):
        if idx / len(data["exp_pts"]) <= point_p:
            cx = px0 + int(((mx - 1.0) / 119.0) * pw)
            cy = py0 + ph - int(yfrac(my) * ph)
            d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=GRAPHITE)

    max_x = 1.0 + 119.0 * curve_p
    prev_g = prev_s = None
    for x in range(1, int(max_x) + 1):
        gv = math.exp(data["exp_b0"] + data["exp_b1"] * (x / 10.0))
        sv = gv * data["smearing"]
        pg = (px0 + int(((x - 1.0) / 119.0) * pw), py0 + ph - int(yfrac(gv) * ph))
        ps = (px0 + int(((x - 1.0) / 119.0) * pw), py0 + ph - int(yfrac(sv) * ph))
        if prev_g:
            d.line([prev_g, pg], fill=GRAPHITE, width=4)
            d.line([prev_s, ps], fill=ACCENT, width=4)
        prev_g, prev_s = pg, ps

    if curve_p > 0.34:
        g40 = math.exp(data["exp_b0"] + data["exp_b1"] * 4.0)
        s40 = g40 * data["smearing"]
        cx40 = px0 + int((39.0 / 119.0) * pw)
        cyg = py0 + ph - int(yfrac(g40) * ph)
        cys = py0 + ph - int(yfrac(s40) * ph)
        d.ellipse([cx40 - 8, cyg - 8, cx40 + 8, cyg + 8], fill=GRAPHITE, outline=WHITE, width=3)
        d.ellipse([cx40 - 9, cys - 9, cx40 + 9, cys + 9], fill=ACCENT, outline=WHITE, width=3)
        d.text((px0 + 12, py0 + 10), f"40 min · smearing Bs {s40:.2f}", fill=ACCENT, font=fnt(16, True))
    d.text((px0, py0 + ph + 15), "1 min", fill=MUTED, font=fnt(14))
    d.text((px0 + pw, py0 + ph + 15), "120 min", fill=MUTED, font=fnt(14), anchor="ra")


def draw_scene3(img: Image.Image, d: ImageDraw.ImageDraw, lt: float, data: dict) -> None:
    d.text((82, 54), "03 · HALLAZGOS Y MODELOS", fill=ACCENT, font=fnt(20, True))
    d.line([(82, 94), (1838, 94)], fill=BORDER, width=2)
    d.text((82, 112), "Las cifras reales toman forma", fill=INK, font=fnt(39, True))

    bar_p = ease(min(1.0, lt / 3.5))
    draw_kpi_card(d, (82, 168, 626, 398), "Uso de micro o bus", data["micro_pct"], "%", "28 de 31 estudiantes", GRAPHITE, bar_p)
    draw_kpi_card(d, (666, 168, 1210, 398), "Insatisfacción niveles 1–3", data["insat_pct"], "%", "25 de 31 respuestas", ACCENT, ease(max(0, (lt - 0.5) / 3.5)))
    draw_kpi_card(d, (1250, 168, 1838, 398), "P(A | B) · Bayes", data["p_ab_pct"], "%", "21 de 28 en micro/bus", SAGE, ease(max(0, (lt - 1.0) / 3.5)))

    point_p = ease(max(0.0, (lt - 2.2) / 3.2))
    curve_p = ease(max(0.0, (lt - 4.2) / 9.5))
    draw_logistic_chart(d, (82, 430, 936, 958), data, point_p, curve_p)
    draw_exp_chart(d, (984, 430, 1838, 958), data, point_p, curve_p)


def draw_scene4(img: Image.Image, d: ImageDraw.ImageDraw, lt: float, assets: dict) -> None:
    p = ease(min(1.0, lt / 1.1))
    img.paste(assets["uagrm"], (96, 138), assets["uagrm"])
    img.paste(assets["ficct"], (230, 136), assets["ficct"])
    d.text((400, 152), "MAT 202 — Probabilidad y Estadística I · Grupo SC", fill=ACCENT, font=fnt(26, True))
    d.text((400, 198), "Docente: Ing. Diego Antequera Virhuez", fill=INK, font=fnt(34, True))
    d.text((400, 248), "n = 31 respuestas reales reproducibles", fill=MUTED, font=fnt(24, False))

    equipo = [
        ("Saul Pedrazas Yepez", "Reg. 226017885"),
        ("Oscar Alejandro Nava Orihuela", "Reg. 226037215"),
        ("Matías Cesar Montaño Salamanca", "Reg. 226037150"),
        ("Fabricio Lupati Azurduy", "Reg. 226111652"),
    ]
    for i, (nom, reg) in enumerate(equipo):
        cx0 = 96 + (i % 2) * 760
        cy0 = 360 + (i // 2) * 202
        delay = 0.4 + i * 0.35
        alpha = ease(max(0.0, (lt - delay) / 0.8))
        draw_card(d, cx0, cy0, cx0 + 720, cy0 + 162, accent_left=True)
        d.text((cx0 + 42, cy0 + 45), nom, fill=blend(WHITE, INK, alpha), font=fnt(29, True))
        d.text((cx0 + 42, cy0 + 98), reg, fill=blend(WHITE, MUTED, alpha), font=fnt(22, False))

    draw_card(d, 1608, 730, 1824, 972)
    img.paste(assets["qr"], (1640, 752), assets["qr"])
    d.text((1716, 936), "Repositorio", fill=MUTED, font=fnt(19, True), anchor="mm")

    d.text((96, 818), "Datos auditados · modelos exploratorios", fill=INK, font=fnt(36, True))
    d.text((96, 872), "Gracias por su atención", fill=MUTED, font=fnt(30, False))
    d.text((96, 925), "github.com/Noxy-bit/proyecto-estadistica-ficct", fill=ACCENT, font=fnt(23, True))


def apply_scene_transitions(img: Image.Image, t: float) -> Image.Image:
    # Micro-fundidos editoriales en los cortes de acto.
    for boundary in (16.0, 32.0, 50.0):
        dist = abs(t - boundary)
        if dist < 0.20:
            alpha = (0.20 - dist) / 0.20 * 0.38
            overlay = Image.new("RGB", (W, H), BG)
            img = Image.blend(img, overlay, alpha)
    if t > 58.65:
        fade = min(1.0, (t - 58.65) / 1.35)
        img = Image.blend(img, Image.new("RGB", (W, H), BG), fade)
    return img


def render_frame(frame_idx: int, data: dict, assets: dict) -> Image.Image:
    t = frame_idx / FPS
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    if t < 16.0:
        draw_scene1(img, d, t, data, assets)
    elif t < 32.0:
        draw_scene2(img, d, t - 16.0, assets)
    elif t < 50.0:
        draw_scene3(img, d, t - 32.0, data)
    else:
        draw_scene4(img, d, t - 50.0, assets)

    return apply_scene_transitions(img, t)


def main() -> None:
    data = load_verified_data()
    assets = load_assets()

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
            frame = render_frame(idx, data, assets)
            proc.stdin.write(frame.tobytes())
        proc.stdin.close()
        stderr = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"ffmpeg falló ({ret}): {stderr}")

    print(f"Video generado: {VIDEO_OUT}")


if __name__ == "__main__":
    main()
