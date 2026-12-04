"""
Script para exportar todas las tablas resumen (CSV) y gráficas de alta resolución
(PNG a 300 DPI) en output/tablas/ y output/figuras/ para el informe APA 7.

Uso:
    ./venv/bin/python scripts/exportar_informe.py
"""

from pathlib import Path
import sys
import pandas as pd

RUTA_BASE = Path(__file__).resolve().parent.parent
if str(RUTA_BASE) not in sys.path:
    sys.path.insert(0, str(RUTA_BASE))

from src.estadistica import (  # noqa: E402
    calcular_medidas_agrupadas,
    calcular_medidas_sin_agrupar,
    calcular_probabilidades_eventos,
    regresion_lineal_simple,
    tabla_contingencia,
    tabla_frecuencias_agrupada,
    tabla_frecuencias_cualitativa,
)
from src.graficos import (  # noqa: E402
    guardar_barras_cualitativa_png,
    guardar_boxplot_gasto_png,
    guardar_dispersion_regresion_png,
    guardar_histograma_agrupado_png,
    guardar_mapa_calor_contingencia_png,
)

RUTA_CSV = RUTA_BASE / "data" / "encuesta_transporte_ficct.csv"
DIR_TABLAS = RUTA_BASE / "output" / "tablas"
DIR_FIGURAS = RUTA_BASE / "output" / "figuras"


def main() -> None:
    DIR_TABLAS.mkdir(parents=True, exist_ok=True)
    DIR_FIGURAS.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(RUTA_CSV)

    # 1. Tablas cualitativas / discretas
    t_medio = tabla_frecuencias_cualitativa(df["medio_transporte"])
    t_medio.to_csv(DIR_TABLAS / "tabla_01_frecuencias_medio_transporte.csv", index=False, encoding="utf-8")

    etiquetas_anillo = {i: f"Anillo {i}" for i in range(1, 10)}
    etiquetas_anillo[10] = "Fuera de anillos"
    t_anillo = tabla_frecuencias_cualitativa(
        df["anillo"],
        etiquetas=etiquetas_anillo,
        orden_categorias=list(range(1, 11)),
    )
    t_anillo.to_csv(DIR_TABLAS / "tabla_02_frecuencias_anillo.csv", index=False, encoding="utf-8")

    etiquetas_sat = {
        1: "1 - Nada satisfecho",
        2: "2 - Muy poco",
        3: "3 - Poco",
        4: "4 - Satisfecho",
        5: "5 - Muy satisfecho",
    }
    t_sat = tabla_frecuencias_cualitativa(
        df["satisfaccion"],
        etiquetas=etiquetas_sat,
        orden_categorias=[1, 2, 3, 4, 5],
    )
    t_sat.to_csv(DIR_TABLAS / "tabla_03_frecuencias_satisfaccion.csv", index=False, encoding="utf-8")

    etiquetas_traf = {1: "1 - Bajo", 2: "2 - Normal", 3: "3 - Alto", 4: "4 - Muy alto"}
    t_traf = tabla_frecuencias_cualitativa(
        df["trafico"],
        etiquetas=etiquetas_traf,
        orden_categorias=[1, 2, 3, 4],
    )
    t_traf.to_csv(DIR_TABLAS / "tabla_04_frecuencias_trafico.csv", index=False, encoding="utf-8")

    # 2. Tablas agrupadas (Regla de Sturges)
    info_tiempo = tabla_frecuencias_agrupada(df["tiempo_ida_min"])
    info_tiempo["tabla"].to_csv(DIR_TABLAS / "tabla_05_frecuencias_tiempo_sturges.csv", index=False, encoding="utf-8")

    info_gasto = tabla_frecuencias_agrupada(df["gasto_semanal_bs"])
    info_gasto["tabla"].to_csv(DIR_TABLAS / "tabla_06_frecuencias_gasto_sturges.csv", index=False, encoding="utf-8")

    # 3. Resumen descriptivo sin agrupar y agrupado
    gasto_sin_atipicos = df.loc[~df["gasto_semanal_bs"].isin([120, 200]), "gasto_semanal_bs"]
    series_descriptivas = [
        ("Tiempo de traslado de ida (min)", df["tiempo_ida_min"]),
        ("Gasto semanal (Bs) - Completo", df["gasto_semanal_bs"]),
        ("Gasto semanal (Bs) - Sin atípicos", gasto_sin_atipicos),
        ("Edad (años)", df["edad"]),
        ("Días de asistencia por semana", df["dias_semana"]),
    ]

    filas_sin = []
    filas_agr = []
    for nombre, serie in series_descriptivas:
        m_sin = calcular_medidas_sin_agrupar(serie)
        filas_sin.append({
            "Variable": nombre,
            "n": m_sin["n"],
            "Min": m_sin["minimo"],
            "Max": m_sin["maximo"],
            "Media": round(m_sin["media"], 3),
            "Mediana": round(m_sin["mediana"], 3),
            "Moda": m_sin["moda_texto"],
            "Q1": round(m_sin["q1"], 3),
            "Q3": round(m_sin["q3"], 3),
            "D9": round(m_sin["d9"], 3),
            "Rango": round(m_sin["rango"], 3),
            "Varianza_S2": round(m_sin["varianza"], 3),
            "Desv_Est_S": round(m_sin["desviacion_estandar"], 3),
            "CV_%": round(m_sin["cv"], 2),
            "Interpretacion_CV": m_sin["interpretacion_cv"],
            "As2_Pearson": round(m_sin["as2_pearson"], 3),
            "Interpretacion_As2": m_sin["interpretacion_asimetria"],
        })

        m_agr = calcular_medidas_agrupadas(serie)
        filas_agr.append({
            "Variable": nombre,
            "n": m_agr["n"],
            "Media_agrupada": round(m_agr["media"], 3),
            "Mediana_agrupada": round(m_agr["mediana"], 3),
            "Moda_agrupada": round(m_agr["moda"], 3),
            "Q1_agrupado": round(m_agr["q1"], 3),
            "Q3_agrupado": round(m_agr["q3"], 3),
            "D9_agrupado": round(m_agr["d9"], 3),
            "Varianza_S2_agrupada": round(m_agr["varianza"], 3),
            "Desv_Est_S_agrupada": round(m_agr["desviacion_estandar"], 3),
            "CV_%_agrupado": round(m_agr["cv"], 2),
            "As2_agrupado": round(m_agr["as2_pearson"], 3),
        })

    pd.DataFrame(filas_sin).to_csv(DIR_TABLAS / "tabla_07_resumen_descriptivo_sin_agrupar.csv", index=False, encoding="utf-8")
    pd.DataFrame(filas_agr).to_csv(DIR_TABLAS / "tabla_08_resumen_descriptivo_agrupado.csv", index=False, encoding="utf-8")

    # 4. Tablas de contingencia y probabilidades
    cruce_medio = tabla_contingencia(df, "medio_transporte", "llego_tarde")
    cruce_medio.to_csv(DIR_TABLAS / "tabla_09_contingencia_medio_vs_tarde.csv", encoding="utf-8")

    df_traf = df.copy()
    df_traf["trafico_grupo"] = df_traf["trafico"].map(
        lambda v: "Alto / Muy alto (3-4)" if v in [3, 4] else "Normal (2)"
    )
    cruce_traf = tabla_contingencia(df_traf, "trafico_grupo", "llego_tarde")
    cruce_traf.to_csv(DIR_TABLAS / "tabla_10_contingencia_trafico_vs_tarde.csv", encoding="utf-8")

    prob_micro = calcular_probabilidades_eventos(df, "medio_transporte", "Micro/bus", "llego_tarde", "Sí")
    prob_traf = calcular_probabilidades_eventos(df_traf, "trafico_grupo", "Alto / Muy alto (3-4)", "llego_tarde", "Sí")
    pd.DataFrame([
        {"Cruce": "Micro/bus y Llegó tarde (Sí)", **prob_micro},
        {"Cruce": "Tráfico Alto/Muy alto y Llegó tarde (Sí)", **prob_traf},
    ]).to_csv(DIR_TABLAS / "tabla_11_probabilidades_eventos.csv", index=False, encoding="utf-8")

    # 5. Regresión lineal simple: Anillo vs Tiempo de traslado
    modelo_reg = regresion_lineal_simple(df["anillo"], df["tiempo_ida_min"])
    pd.DataFrame([modelo_reg]).to_csv(DIR_TABLAS / "tabla_12_regresion_anillo_vs_tiempo.csv", index=False, encoding="utf-8")

    # 6. Figuras de alta resolución (300 DPI)
    guardar_barras_cualitativa_png(
        t_medio,
        DIR_FIGURAS / "fig_01_medio_transporte.png",
        titulo="Distribución del medio de transporte principal (n = 54)",
        etiqueta_x="Medio de transporte",
    )
    guardar_barras_cualitativa_png(
        t_anillo,
        DIR_FIGURAS / "fig_02_anillo_residencia.png",
        titulo="Distribución por anillo de residencia (n = 54)",
        etiqueta_x="Anillo de residencia",
    )
    guardar_barras_cualitativa_png(
        t_sat,
        DIR_FIGURAS / "fig_03_satisfaccion_transporte.png",
        titulo="Nivel de satisfacción con el transporte público (n = 54)",
        etiqueta_x="Escala de satisfacción",
    )
    guardar_histograma_agrupado_png(
        info_tiempo,
        DIR_FIGURAS / "fig_04_histograma_tiempo_ida.png",
        titulo="Histograma del tiempo de traslado de ida (Regla de Sturges)",
        etiqueta_x="Tiempo de traslado (minutos)",
    )
    guardar_boxplot_gasto_png(
        df["gasto_semanal_bs"],
        gasto_sin_atipicos,
        DIR_FIGURAS / "fig_05_boxplot_gasto_atipicos.png",
    )
    guardar_mapa_calor_contingencia_png(
        cruce_medio,
        DIR_FIGURAS / "fig_06_heatmap_medio_vs_tarde.png",
        titulo="Contingencia: Medio de transporte vs. ¿Llegó tarde?",
        etiqueta_x="¿Llegó tarde?",
        etiqueta_y="Medio de transporte",
    )
    guardar_mapa_calor_contingencia_png(
        cruce_traf,
        DIR_FIGURAS / "fig_07_heatmap_trafico_vs_tarde.png",
        titulo="Contingencia: Percepción del tráfico vs. ¿Llegó tarde?",
        etiqueta_x="¿Llegó tarde?",
        etiqueta_y="Percepción del tráfico",
    )
    guardar_dispersion_regresion_png(
        df,
        col_x="anillo",
        col_y="tiempo_ida_min",
        modelo=modelo_reg,
        ruta_salida=DIR_FIGURAS / "fig_08_regresion_anillo_tiempo.png",
        titulo="Regresión lineal: Anillo de residencia vs. Tiempo de traslado",
        etiqueta_x="Anillo de residencia (10 = Fuera de los anillos)",
        etiqueta_y="Tiempo de traslado de ida (min)",
    )

    tablas_gen = sorted(p.name for p in DIR_TABLAS.glob("*.csv"))
    figuras_gen = sorted(p.name for p in DIR_FIGURAS.glob("*.png"))
    print(f"Tablas generadas en {DIR_TABLAS}: {len(tablas_gen)}")
    for t in tablas_gen:
        print(f"  - {t}")
    print(f"Figuras 300 DPI generadas en {DIR_FIGURAS}: {len(figuras_gen)}")
    for f in figuras_gen:
        print(f"  - {f}")


if __name__ == "__main__":
    main()
