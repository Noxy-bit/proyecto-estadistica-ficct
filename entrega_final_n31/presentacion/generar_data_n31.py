#!/usr/bin/env python3
"""Genera data_n31.js y los assets locales de la presentación.

Lee exclusivamente los CSV/TXT verificados de entrega_final_n31/salidas_verificadas/tablas/
y copia los logos oficiales desde entrega_final_n31/assets/.
"""

from __future__ import annotations

import csv
import json
import math
import shutil
import statistics
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageDraw
import qrcode

BASE = Path(__file__).resolve().parents[1]
TABLAS = BASE / "salidas_verificadas" / "tablas"
ASSETS = BASE / "assets"
OUT = Path(__file__).resolve().parent
OUT_ASSETS = OUT / "assets"
REPO_URL = "https://github.com/Noxy-bit/proyecto-estadistica-ficct"


def leer_csv(nombre: str) -> list[dict[str, str]]:
    with (TABLAS / nombre).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def numero(valor: str):
    if valor is None or valor == "":
        return None
    try:
        x = float(valor)
    except ValueError:
        return valor
    return int(x) if x.is_integer() else x


def convertir_rows(rows: list[dict[str, str]]) -> list[dict[str, object]]:
    return [{k: numero(v) for k, v in row.items()} for row in rows]


def indexar_por(rows: list[dict[str, object]], campo: str) -> dict[str, dict[str, object]]:
    return {str(row[campo]): row for row in rows}


def porcentaje(rows: list[dict[str, object]], categoria: str) -> float:
    row = next(r for r in rows if str(r["categoria"]) == categoria)
    return float(row["porcentaje"])


def _draw_octocat_badge(size: int) -> Image.Image:
    """Dibuja un badge blanco redondeado con el icono Octocat centrado en alta resolución."""
    scale = 4
    S = size * scale
    badge = Image.new("RGBA", (S, S), (255, 255, 255, 0))
    d = ImageDraw.Draw(badge)
    pad = int(S * 0.04)
    d.rounded_rectangle([pad, pad, S - pad, S - pad], radius=int(S * 0.22), fill=(255, 255, 255, 255), outline=(226, 221, 212, 255), width=scale)

    # Silueta minimalista de Octocat en plomo carbón #232629 dentro de un círculo
    ink = (35, 38, 41, 255)
    white = (255, 255, 255, 255)
    cx, cy = S // 2, S // 2
    r_outer = int(S * 0.37)
    d.ellipse([cx - r_outer, cy - r_outer, cx + r_outer, cy + r_outer], fill=ink)

    # Orejas triangulares del gato
    ear_l = [(cx - int(S * 0.16), cy - int(S * 0.10)), (cx - int(S * 0.19), cy - int(S * 0.25)), (cx - int(S * 0.05), cy - int(S * 0.17))]
    ear_r = [(cx + int(S * 0.16), cy - int(S * 0.10)), (cx + int(S * 0.19), cy - int(S * 0.25)), (cx + int(S * 0.05), cy - int(S * 0.17))]
    d.polygon(ear_l, fill=white)
    d.polygon(ear_r, fill=white)

    # Cabeza redondeada
    hrx, hry = int(S * 0.21), int(S * 0.16)
    hcy = cy - int(S * 0.04)
    d.ellipse([cx - hrx, hcy - hry, cx + hrx, hcy + hry], fill=white)

    # Cuerpo / hombros
    brx, bry = int(S * 0.12), int(S * 0.16)
    d.ellipse([cx - brx, cy + int(S * 0.06), cx + brx, cy + int(S * 0.38)], fill=white)

    # Cola curva izquierda
    d.arc([cx - int(S * 0.28), cy + int(S * 0.08), cx - int(S * 0.04), cy + int(S * 0.32)], start=110, end=270, fill=white, width=int(S * 0.045))

    return badge.resize((size, size), Image.Resampling.LANCZOS)


def generar_qr() -> None:
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=14,
        border=2,
    )
    qr.add_data(REPO_URL)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#232629", back_color="#FFFFFF").convert("RGBA")
    badge_size = int(img.width * 0.24)
    badge = _draw_octocat_badge(badge_size)
    pos = ((img.width - badge_size) // 2, (img.height - badge_size) // 2)
    img.alpha_composite(badge, pos)
    img.convert("RGB").save(OUT_ASSETS / "qr_github_repo.png", optimize=True)


def main() -> None:
    OUT_ASSETS.mkdir(parents=True, exist_ok=True)
    for nombre in ("logo_ficct_blanco.png", "logo_uagrm_2.png"):
        shutil.copy2(ASSETS / nombre, OUT_ASSETS / nombre)
    generar_qr()

    datos_raw = leer_csv("01_datos_preparados.csv")
    datos = convertir_rows(datos_raw)
    limpieza = convertir_rows(leer_csv("02_registro_limpieza.csv"))
    pendientes = convertir_rows(leer_csv("03_pendientes_revision.csv"))
    medidas_rows = convertir_rows(leer_csv("04_medidas_estadisticas.csv"))
    transporte_tardanza = convertir_rows(leer_csv("05_transporte_y_tardanza.csv"))
    trafico_tardanza = convertir_rows(leer_csv("06_trafico_y_tardanza.csv"))
    probabilidades_rows = convertir_rows(leer_csv("07_probabilidades.csv"))
    comprobaciones_rows = convertir_rows(leer_csv("08_comprobaciones_probabilidad.csv"))

    frecuencias = {
        nombre.replace("frecuencias_", "").replace(".csv", ""): convertir_rows(leer_csv(nombre))
        for nombre in (
            "frecuencias_anillo.csv",
            "frecuencias_dias.csv",
            "frecuencias_genero.csv",
            "frecuencias_ocupacion.csv",
            "frecuencias_satisfaccion.csv",
            "frecuencias_tarde.csv",
            "frecuencias_trafico.csv",
            "frecuencias_transporte.csv",
        )
    }

    intervalos = {
        "tiempo_min": convertir_rows(leer_csv("intervalos_tiempo_min.csv")),
        "gasto_bs": convertir_rows(leer_csv("intervalos_gasto_bs.csv")),
    }

    log_coef_rows = convertir_rows(leer_csv("regresion_logistica_coeficientes.csv"))
    exp_coef_rows = convertir_rows(leer_csv("regresion_exponencial_coeficientes.csv"))
    log_coef = {str(r["termino"]): r for r in log_coef_rows}
    exp_coef = {str(r["termino"]): r for r in exp_coef_rows}

    datos_por_id = {int(r["id"]): r for r in datos}
    log_ajuste = convertir_rows(leer_csv("regresion_logistica_ajuste_muestra.csv"))
    log_puntos = []
    for row in log_ajuste:
        base = datos_por_id[int(row["id"])]
        log_puntos.append(
            {
                "id": int(row["id"]),
                "x": float(base["tiempo_min"]),
                "y": int(row["observado"]),
                "probabilidad": float(row["probabilidad"]),
            }
        )

    exp_diag = convertir_rows(leer_csv("regresion_exponencial_diagnostico.csv"))
    exp_puntos = []
    residuos = []
    log_y = []
    for row in exp_diag:
        base = datos_por_id[int(row["id"])]
        exp_puntos.append(
            {
                "id": int(row["id"]),
                "x": float(base["tiempo_min"]),
                "y": float(row["gasto"]),
                "ajuste_log": float(row["ajuste_log"]),
                "residuo_log": float(row["residuo_log"]),
            }
        )
        residuos.append(float(row["residuo_log"]))
        log_y.append(math.log(float(row["gasto"])))

    smearing = sum(math.exp(r) for r in residuos) / len(residuos)
    media_log_y = sum(log_y) / len(log_y)
    sse = sum(r * r for r in residuos)
    sst = sum((v - media_log_y) ** 2 for v in log_y)
    r2_log = 1 - sse / sst
    r2_ajustado = 1 - (1 - r2_log) * (len(residuos) - 1) / (len(residuos) - 2)

    tiempo = [float(r["tiempo_min"]) for r in datos]
    tiempo_sin_alertas = [float(r["tiempo_min"]) for r in datos if int(r["id"]) not in (2, 16)]

    satisfaccion = frecuencias["satisfaccion"]
    insatisfaccion = sum(
        float(r["porcentaje"])
        for r in satisfaccion
        if str(r["categoria"]).startswith(("1 =", "2 =", "3 ="))
    )
    trafico_alto = sum(
        float(r["porcentaje"])
        for r in frecuencias["trafico"]
        if str(r["categoria"]) in ("Alto", "Muy alto")
    )

    medidas = indexar_por(medidas_rows, "variable")
    probabilidades = indexar_por(probabilidades_rows, "evento")
    comprobaciones = {str(r["calculo"]): float(r["valor"]) for r in comprobaciones_rows}

    payload = {
        "meta": {
            "generado_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "fuente": "entrega_final_n31/salidas_verificadas/tablas/",
            "n": len(datos),
            "variables": len(datos_raw[0].keys()) - 6,
            "repo": REPO_URL,
            "video_demo": (OUT / "video_demo_n31.mp4").exists(),
        },
        "datos": datos,
        "limpieza": limpieza,
        "pendientes": pendientes,
        "medidas": medidas,
        "frecuencias": frecuencias,
        "intervalos": intervalos,
        "tablas": {
            "transporte_tardanza": transporte_tardanza,
            "trafico_tardanza": trafico_tardanza,
        },
        "probabilidades": probabilidades,
        "comprobaciones": comprobaciones,
        "kpis": {
            "micro_bus": porcentaje(frecuencias["transporte"], "Micro o bus"),
            "insatisfaccion": insatisfaccion,
            "trafico_alto_muy_alto": trafico_alto,
        },
        "sensibilidad_tiempo": {
            "completo": {
                "n": len(tiempo),
                "media": statistics.fmean(tiempo),
                "mediana": statistics.median(tiempo),
                "desviacion": statistics.stdev(tiempo),
            },
            "sin_ids_2_16": {
                "n": len(tiempo_sin_alertas),
                "media": statistics.fmean(tiempo_sin_alertas),
                "mediana": statistics.median(tiempo_sin_alertas),
                "desviacion": statistics.stdev(tiempo_sin_alertas),
                "ids_excluidos": [2, 16],
            },
        },
        "logistica": {
            "coeficientes": {
                "intercepto": float(log_coef["(Intercept)"]["Estimate"]),
                "pendiente": float(log_coef["tiempo10"]["Estimate"]),
                "p_intercepto": float(log_coef["(Intercept)"]["Pr(>|z|)"]),
                "p_pendiente": float(log_coef["tiempo10"]["Pr(>|z|)"]),
                "razon_odds": float(log_coef["tiempo10"]["razon_odds"]),
            },
            "n": len(log_puntos),
            "si": sum(p["y"] for p in log_puntos),
            "no": len(log_puntos) - sum(p["y"] for p in log_puntos),
            "puntos": log_puntos,
            "curva": [
                {"x": float(r["tiempo_min"]), "p": float(r["probabilidad"])}
                for r in convertir_rows(leer_csv("regresion_logistica_curva.csv"))
            ],
        },
        "exponencial": {
            "coeficientes": {
                "intercepto": float(exp_coef["(Intercept)"]["Estimate"]),
                "pendiente": float(exp_coef["tiempo10"]["Estimate"]),
                "p_intercepto": float(exp_coef["(Intercept)"]["Pr(>|t|)"]),
                "p_pendiente": float(exp_coef["tiempo10"]["Pr(>|t|)"]),
            },
            "n": len(exp_puntos),
            "excluidos_gasto_cero": len(datos) - len(exp_puntos),
            "smearing": smearing,
            "r2_log": r2_log,
            "r2_log_ajustado": r2_ajustado,
            "cambio_10min_porcentaje": (math.exp(float(exp_coef["tiempo10"]["Estimate"])) - 1) * 100,
            "puntos": exp_puntos,
            "curva": [
                {
                    "x": float(r["tiempo_min"]),
                    "geometrica": float(r["curva_geometrica"]),
                    "corregida": float(r["media_corregida"]),
                }
                for r in convertir_rows(leer_csv("regresion_exponencial_curva.csv"))
            ],
        },
    }

    texto = "// Generado por generar_data_n31.py; no editar manualmente.\n"
    texto += "window.DATA_N31 = " + json.dumps(payload, ensure_ascii=False, indent=2) + ";\n"
    (OUT / "data_n31.js").write_text(texto, encoding="utf-8")
    print(f"data_n31.js generado: n={payload['meta']['n']}, variables={payload['meta']['variables']}")


if __name__ == "__main__":
    main()
