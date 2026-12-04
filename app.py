"""
Aplicación web interactiva del proyecto final de Probabilidad y Estadística I (MAT 202)
FICCT - UAGRM | Docente: Ing. Diego Antequera Virhuez

Ejecución:
    ./venv/bin/streamlit run app.py
"""

from pathlib import Path
import pandas as pd
import streamlit as st

from src.estadistica import (
    calcular_medidas_agrupadas,
    calcular_medidas_sin_agrupar,
    calcular_probabilidades_eventos,
    pronosticar,
    regresion_lineal_simple,
    tabla_contingencia,
    tabla_frecuencias_agrupada,
    tabla_frecuencias_cualitativa,
)
from src.graficos import (
    plotly_barras_cualitativa,
    plotly_caja_con_estadisticos,
    plotly_dispersion_regresion,
    plotly_histograma_agrupado,
    plotly_mapa_calor_contingencia,
)

RUTA_DATASET_DEFECTO = Path(__file__).resolve().parent / "data" / "encuesta_transporte_ficct.csv"

ETIQUETAS_ANILLO = {
    1: "1.º anillo",
    2: "2.º anillo",
    3: "3.º anillo",
    4: "4.º anillo",
    5: "5.º anillo",
    6: "6.º anillo",
    7: "7.º anillo",
    8: "8.º anillo",
    9: "9.º anillo",
    10: "10 (Fuera de los anillos)",
}

ETIQUETAS_SATISFACCION = {
    1: "1 - Nada satisfecho",
    2: "2 - Muy poco satisfecho",
    3: "3 - Poco satisfecho",
    4: "4 - Satisfecho",
    5: "5 - Muy satisfecho",
}

ETIQUETAS_TRAFICO = {
    1: "1 - Bajo",
    2: "2 - Normal",
    3: "3 - Alto",
    4: "4 - Muy alto",
}

NOMBRES_AMIGABLES = {
    "id": "ID de encuesta",
    "genero": "Género",
    "edad": "Edad (años)",
    "anillo": "Anillo de residencia",
    "ocupacion": "Ocupación",
    "medio_transporte": "Medio de transporte",
    "dias_semana": "Días de asistencia por semana",
    "tiempo_ida_min": "Tiempo de traslado de ida (min)",
    "gasto_semanal_bs": "Gasto semanal en transporte (Bs)",
    "satisfaccion": "Nivel de satisfacción (1 a 5)",
    "trafico": "Percepción del tráfico (1 a 4)",
    "trafico_grupo": "Percepción del tráfico",
    "trafico_etiqueta": "Percepción del tráfico",
    "llego_tarde": "¿Llegó tarde?",
}

UNIDADES_VARIABLES = {
    "tiempo_ida_min": "min",
    "gasto_semanal_bs": "Bs",
    "edad": "años",
    "dias_semana": "días",
}


def _nombre_col(col: str) -> str:
    """Devuelve un nombre legible en español para cualquier columna."""
    return NOMBRES_AMIGABLES.get(col, col)


def _unidad_col(col: str) -> str:
    """Devuelve la unidad de medida asociada a una columna numérica."""
    return UNIDADES_VARIABLES.get(col, "")


def _cargar_datos_barra_lateral() -> tuple[pd.DataFrame, str]:
    """Configura la barra lateral para cargar el CSV por defecto u otro archivo y aplicar filtros."""
    st.sidebar.header("Configuración de datos")
    archivo_subido = st.sidebar.file_uploader(
        "Cargar otro archivo CSV (opcional)",
        type=["csv"],
        help="Si no subimos ningún archivo, utilizamos nuestra encuesta oficial de la FICCT (n = 54).",
    )

    if archivo_subido is not None:
        df = pd.read_csv(archivo_subido)
        origen = f"Archivo subido: {archivo_subido.name}"
    else:
        df = pd.read_csv(RUTA_DATASET_DEFECTO)
        origen = "Dataset oficial del proyecto (n = 54)"

    st.sidebar.caption(f"Fuente activa: **{origen}**")

    # Filtros opcionales según columnas disponibles
    st.sidebar.subheader("Filtros opcionales")
    df_filtrado = df.copy()

    if "genero" in df_filtrado.columns:
        opciones_gen = sorted(df_filtrado["genero"].dropna().unique().tolist())
        sel_gen = st.sidebar.multiselect(
            "Filtrar por género",
            options=opciones_gen,
            default=opciones_gen,
        )
        if sel_gen:
            df_filtrado = df_filtrado[df_filtrado["genero"].isin(sel_gen)]

    if "medio_transporte" in df_filtrado.columns:
        opciones_medio = sorted(df_filtrado["medio_transporte"].dropna().unique().tolist())
        sel_medio = st.sidebar.multiselect(
            "Filtrar por medio de transporte",
            options=opciones_medio,
            default=opciones_medio,
        )
        if sel_medio:
            df_filtrado = df_filtrado[df_filtrado["medio_transporte"].isin(sel_medio)]

    st.sidebar.markdown("---")
    st.sidebar.markdown(
        "**Equipo de trabajo (MAT 202):**\n"
        "- Saul Pedrazas Yepez (Reg. 226017885)\n"
        "- Oscar Alejandro Nava Orihuela (Reg. 226037215)\n"
        "- Matías Cesar Montaño Salamanca (Reg. 226037150)\n"
        "- Fabricio Lupati Azurduy (Reg. 226111652)"
    )

    return df_filtrado, origen


def _render_pestana_1(df: pd.DataFrame) -> None:
    """Pestaña 1: Datos y Tablas de Frecuencia."""
    st.subheader("1. Datos de la encuesta y Tablas de Frecuencia")
    st.write(
        "En esta sección presentamos la muestra recolectada entre estudiantes de la FICCT - UAGRM "
        "y construimos las tablas de frecuencia para variables cualitativas y cuantitativas (Regla de Sturges)."
    )

    # KPIs principales
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Tamaño de muestra (n)", f"{len(df)}")

    if "tiempo_ida_min" in df.columns and len(df) > 0:
        c2.metric("Tiempo medio de ida", f"{df['tiempo_ida_min'].mean():.2f} min")
    else:
        c2.metric("Columnas activas", f"{len(df.columns)}")

    if "gasto_semanal_bs" in df.columns and len(df) > 0:
        c3.metric("Gasto semanal mediano", f"{df['gasto_semanal_bs'].median():.1f} Bs")
    else:
        c3.metric("Registros completos", f"{len(df.dropna())}")

    if "llego_tarde" in df.columns and len(df) > 0:
        pct_tarde = (df["llego_tarde"] == "Sí").mean() * 100
        c4.metric("% que llegó tarde", f"{pct_tarde:.1f}%")
    else:
        c4.metric("Variables numéricas", f"{len(df.select_dtypes(include='number').columns)}")

    with st.expander("Ver base de datos completa", expanded=False):
        st.dataframe(df, width="stretch", hide_index=True)

    st.markdown("---")
    columnas_analizables = [c for c in df.columns if c.lower() != "id"]
    if not columnas_analizables:
        st.warning("No encontramos columnas analizables en el archivo cargado.")
        return

    col_sel1, col_sel2 = st.columns([2, 1])
    with col_sel1:
        var_seleccionada = st.selectbox(
            "Seleccionamos una variable para analizar su distribución de frecuencias:",
            options=columnas_analizables,
            format_func=_nombre_col,
        )

    es_numerica = pd.api.types.is_numeric_dtype(df[var_seleccionada])
    sugerir_sturges = var_seleccionada in {"tiempo_ida_min", "gasto_semanal_bs", "edad"} or (
        es_numerica and df[var_seleccionada].nunique() > 10
    )

    with col_sel2:
        modo = st.radio(
            "Tipo de tabla:",
            options=["Categorías / Discreta", "Agrupada (Regla de Sturges)"],
            index=1 if (es_numerica and sugerir_sturges) else 0,
            disabled=not es_numerica,
        )

    if es_numerica and modo == "Agrupada (Regla de Sturges)":
        info = tabla_frecuencias_agrupada(df[var_seleccionada])
        st.markdown(
            f"**Parámetros de Sturges:** $n = {info['n']}$ | "
            f"$k = 1 + 3.322 \\cdot \\log_{{10}}({info['n']}) = {info['k_exacto']:.2f} \\approx {info['k']}$ clases | "
            f"Rango $R = {info['rango']:.2f}$ | Amplitud $C = {info['amplitud']:.2f}$"
        )
        col_t, col_g = st.columns([1.1, 1])
        with col_t:
            st.dataframe(info["tabla"], width="stretch", hide_index=True)
        with col_g:
            fig = plotly_histograma_agrupado(
                info,
                titulo=f"Histograma de {_nombre_col(var_seleccionada)}",
                etiqueta_x=_nombre_col(var_seleccionada),
            )
            st.plotly_chart(fig, width="stretch")
    else:
        etiquetas = None
        orden = None
        if var_seleccionada == "anillo":
            etiquetas = ETIQUETAS_ANILLO
            orden = list(range(1, 11))
        elif var_seleccionada == "satisfaccion":
            etiquetas = ETIQUETAS_SATISFACCION
            orden = [1, 2, 3, 4, 5]
        elif var_seleccionada == "trafico":
            etiquetas = ETIQUETAS_TRAFICO
            orden = [1, 2, 3, 4]

        tabla = tabla_frecuencias_cualitativa(df[var_seleccionada], etiquetas=etiquetas, orden_categorias=orden)
        col_t, col_g = st.columns([1.1, 1])
        with col_t:
            st.dataframe(tabla, width="stretch", hide_index=True)
        with col_g:
            fig = plotly_barras_cualitativa(
                tabla,
                titulo=f"Distribución de {_nombre_col(var_seleccionada)}",
                etiqueta_x=_nombre_col(var_seleccionada),
            )
            st.plotly_chart(fig, width="stretch")


def _render_pestana_2(df: pd.DataFrame) -> None:
    """Pestaña 2: Descriptiva, Posición y Forma."""
    st.subheader("2. Estadística Descriptiva, Medidas de Posición y Forma")
    st.write(
        "Comparamos las medidas calculadas con datos sin agrupar y agrupados (Sturges), "
        "verificamos el impacto de los valores atípicos sobre la media y detallamos los cuartiles y la asimetría."
    )

    cols_numericas_pref = [c for c in ["tiempo_ida_min", "gasto_semanal_bs", "edad", "dias_semana"] if c in df.columns]
    if not cols_numericas_pref:
        cols_numericas_pref = [
            c for c in df.select_dtypes(include="number").columns if c.lower() != "id"
        ]

    if not cols_numericas_pref:
        st.warning("No existen columnas numéricas disponibles para calcular medidas descriptivas.")
        return

    excluir_outliers = False
    if "gasto_semanal_bs" in df.columns:
        excluir_outliers = st.checkbox(
            "Excluir valores atípicos de gasto (120 y 200 Bs)",
            value=False,
            help="Permite comprobar en vivo cómo dos valores extremos distorsionan la media y el CV.",
        )

    # Tabla resumen comparativa (sin agrupar)
    filas_resumen = []
    for col in cols_numericas_pref:
        serie = df[col]
        nombre = _nombre_col(col)
        if col == "gasto_semanal_bs" and excluir_outliers:
            serie = serie[~serie.isin([120, 200])]
            nombre = f"{nombre} (sin atípicos)"

        if len(serie.dropna()) < 2:
            continue
        m = calcular_medidas_sin_agrupar(serie)
        filas_resumen.append({
            "Variable": nombre,
            "n": m["n"],
            "Media (x̄)": round(m["media"], 2),
            "Mediana (Md)": round(m["mediana"], 2),
            "Moda (Mo)": m["moda_texto"],
            "S": round(m["desviacion_estandar"], 2),
            "CV (%)": round(m["cv"], 2),
            "Dispersión": m["interpretacion_cv"],
            "As2 Pearson": round(m["as2_pearson"], 3),
            "Forma": m["interpretacion_asimetria"],
        })

    st.markdown("#### Resumen general (datos sin agrupar)")
    st.dataframe(pd.DataFrame(filas_resumen), width="stretch", hide_index=True)

    # Demostración visual de valores atípicos en gasto
    if "gasto_semanal_bs" in df.columns:
        gasto_serie = df["gasto_semanal_bs"]
        if excluir_outliers:
            gasto_serie = gasto_serie[~gasto_serie.isin([120, 200])]
        m_gasto = calcular_medidas_sin_agrupar(gasto_serie)

        col_graf, col_texto = st.columns([1.2, 1])
        with col_graf:
            fig_caja = plotly_caja_con_estadisticos(
                gasto_serie,
                titulo="Gasto semanal: Media vs. Mediana",
                etiqueta_y="Gasto semanal (Bs)",
            )
            st.plotly_chart(fig_caja, width="stretch")
        with col_texto:
            st.markdown("#### Lectura del efecto de atípicos")
            st.metric("Media del gasto", f"{m_gasto['media']:.2f} Bs")
            st.metric("Mediana del gasto", f"{m_gasto['mediana']:.1f} Bs")
            st.metric("Desviación estándar (S)", f"{m_gasto['desviacion_estandar']:.2f} Bs")
            st.metric("Coeficiente de Variación (CV)", f"{m_gasto['cv']:.2f}%")
            st.caption(m_gasto["interpretacion_cv"].replace(" (", " — ").rstrip(")"))
            st.info(
                "Observamos que con los 2 valores extremos (120 y 200 Bs) la media sube a ~25.78 Bs "
                "y el CV supera el 100%, mientras que la mediana permanece estable en 18 Bs, "
                "representando mejor el gasto típico de la mayoría."
            )

    st.markdown("---")
    st.markdown("#### Comparación Sin Agrupar vs. Agrupados y Desglose de Posición ($Q_1, Q_2, Q_3, D_9$) y Forma ($As_2$)")
    var_detalle = st.selectbox(
        "Elegimos una variable numérica para ver el cálculo paso a paso:",
        options=cols_numericas_pref,
        format_func=_nombre_col,
        key="tab2_var_detalle",
    )

    serie_det = df[var_detalle]
    if var_detalle == "gasto_semanal_bs" and excluir_outliers:
        serie_det = serie_det[~serie_det.isin([120, 200])]

    m_sin = calcular_medidas_sin_agrupar(serie_det)
    m_agr = calcular_medidas_agrupadas(serie_det)

    comp_df = pd.DataFrame([
        {"Medida": "Media (x̄)", "Sin agrupar": f"{m_sin['media']:.3f}", "Agrupados (Sturges)": f"{m_agr['media']:.3f}"},
        {"Medida": "Mediana (Md / Q2)", "Sin agrupar": f"{m_sin['mediana']:.3f}", "Agrupados (Sturges)": f"{m_agr['mediana']:.3f}"},
        {"Medida": "Moda (Mo)", "Sin agrupar": str(m_sin["moda_texto"]), "Agrupados (Sturges)": f"{m_agr['moda']:.2f}"},
        {"Medida": "Cuartil 1 (Q1)", "Sin agrupar": f"{m_sin['q1']:.3f}", "Agrupados (Sturges)": f"{m_agr['q1']:.3f}"},
        {"Medida": "Cuartil 3 (Q3)", "Sin agrupar": f"{m_sin['q3']:.3f}", "Agrupados (Sturges)": f"{m_agr['q3']:.3f}"},
        {"Medida": "Decil 9 (D9)", "Sin agrupar": f"{m_sin['d9']:.3f}", "Agrupados (Sturges)": f"{m_agr['d9']:.3f}"},
        {"Medida": "Varianza (S²)", "Sin agrupar": f"{m_sin['varianza']:.3f}", "Agrupados (Sturges)": f"{m_agr['varianza']:.3f}"},
        {"Medida": "Desviación estándar (S)", "Sin agrupar": f"{m_sin['desviacion_estandar']:.3f}", "Agrupados (Sturges)": f"{m_agr['desviacion_estandar']:.3f}"},
        {"Medida": "Coef. de Variación (CV %)", "Sin agrupar": f"{m_sin['cv']:.2f}", "Agrupados (Sturges)": f"{m_agr['cv']:.2f}"},
        {"Medida": "Asimetría de Pearson (As2)", "Sin agrupar": f"{m_sin['as2_pearson']:.3f}", "Agrupados (Sturges)": f"{m_agr['as2_pearson']:.3f}"},
    ])
    st.dataframe(comp_df, width="stretch", hide_index=True)

    st.markdown("**Desglose con la fórmula de datos agrupados:** $Q_k = L_i + \\frac{\\frac{kN}{4} - F_{i-1}}{f_i} \\cdot C$")
    c_q1, c_q2, c_q3, c_as = st.columns(4)
    for col_ui, nombre_q, det in [
        (c_q1, "Q1 (25%)", m_agr["detalle_q1"]),
        (c_q2, "Q2 / Mediana (50%)", m_agr["detalle_q2"]),
        (c_q3, "Q3 (75%)", m_agr["detalle_q3"]),
    ]:
        with col_ui:
            st.markdown(f"**{nombre_q} = {det['valor']:.2f}**")
            st.caption(
                f"Clase: {det['intervalo']}\n\n"
                f"Posición = {det['posicion']:.2f} | $L_i$ = {det['Li']:.2f}\n\n"
                f"$F_{{i-1}}$ = {int(det['Fi_anterior'])} | $f_i$ = {int(det['fi'])} | $C$ = {det['C']:.2f}"
            )
    with c_as:
        st.markdown(f"**As2 (sin agrupar) = {m_sin['as2_pearson']:.3f}**")
        st.caption(
            f"$As_2 = \\frac{{3(\\bar{{x}} - Md)}}{{S}}$\n\n"
            f"As2 (agrupado) = **{m_agr['as2_pearson']:.3f}**\n\n"
            f"Interpretación: **{m_sin['interpretacion_asimetria']}**"
        )


def _render_pestana_3(df: pd.DataFrame) -> None:
    """Pestaña 3: Estadística Bidimensional y Probabilidades."""
    st.subheader("3. Estadística Bidimensional, Probabilidades y Teorema de Bayes")
    st.write(
        "Analizamos la relación entre variables cualitativas mediante tablas de contingencia, "
        "probabilidades conjuntas, unión, condicionales y verificación de independencia."
    )

    df_trabajo = df.copy()
    modos_predefinidos = []
    if {"medio_transporte", "llego_tarde"}.issubset(df.columns):
        modos_predefinidos.append("Medio de transporte vs. Llegó tarde")
    if {"trafico", "llego_tarde"}.issubset(df.columns):
        modos_predefinidos.append("Nivel de tráfico vs. Llegó tarde")
    modos_predefinidos.append("Cruce libre entre dos columnas")

    col_s1, col_s2, col_s3 = st.columns(3)
    with col_s1:
        cruce_sel = st.selectbox("Cruce bidimensional:", options=modos_predefinidos)

    if cruce_sel == "Medio de transporte vs. Llegó tarde":
        col_a, col_b = "medio_transporte", "llego_tarde"
        opciones_a = sorted(df_trabajo[col_a].dropna().unique().tolist())
        opciones_b = sorted(df_trabajo[col_b].dropna().unique().tolist())
        idx_si = opciones_b.index("Sí") if "Sí" in opciones_b else 0
        with col_s2:
            val_a = st.selectbox("Evento A (Medio de transporte):", options=opciones_a, index=0)
        with col_s3:
            val_b = st.selectbox("Evento B (¿Llegó tarde?):", options=opciones_b, index=idx_si)
    elif cruce_sel == "Nivel de tráfico vs. Llegó tarde":
        with col_s1:
            agrupar_trafico = st.checkbox(
                "Agrupar tráfico en 'Alto / Muy alto (3-4)' vs. 'Normal (2)'",
                value=True,
            )
        if agrupar_trafico:
            df_trabajo["trafico_grupo"] = df_trabajo["trafico"].map(
                lambda v: "Alto / Muy alto (3-4)" if v in [3, 4] else ("Normal (2)" if v == 2 else "Bajo (1)")
            )
            col_a, col_b = "trafico_grupo", "llego_tarde"
        else:
            df_trabajo["trafico_etiqueta"] = df_trabajo["trafico"].map(lambda v: ETIQUETAS_TRAFICO.get(v, str(v)))
            col_a, col_b = "trafico_etiqueta", "llego_tarde"

        opciones_a = sorted(df_trabajo[col_a].dropna().unique().tolist())
        opciones_b = sorted(df_trabajo[col_b].dropna().unique().tolist())
        idx_si = opciones_b.index("Sí") if "Sí" in opciones_b else 0
        with col_s2:
            val_a = st.selectbox("Evento A (Percepción del tráfico):", options=opciones_a, index=0)
        with col_s3:
            val_b = st.selectbox("Evento B (¿Llegó tarde?):", options=opciones_b, index=idx_si)
    else:
        cols_disp = [c for c in df_trabajo.columns if c.lower() != "id"]
        with col_s2:
            col_a = st.selectbox("Variable fila (Evento A):", options=cols_disp, index=0, format_func=_nombre_col)
            val_a = st.selectbox("Valor para Evento A:", options=sorted(df_trabajo[col_a].dropna().unique().tolist()))
        with col_s3:
            col_b = st.selectbox("Variable columna (Evento B):", options=cols_disp, index=min(1, len(cols_disp) - 1), format_func=_nombre_col)
            val_b = st.selectbox("Valor para Evento B:", options=sorted(df_trabajo[col_b].dropna().unique().tolist()))

    etiqueta_a = _nombre_col(col_a)
    etiqueta_b = _nombre_col(col_b)
    desc_a = f"{etiqueta_a} = {val_a}"
    desc_b = f"{etiqueta_b} = {val_b}"

    tabla_cruce = tabla_contingencia(df_trabajo, col_a, col_b)
    tabla_cruce.index.name = etiqueta_a
    tabla_cruce.columns.name = etiqueta_b
    prob = calcular_probabilidades_eventos(df_trabajo, col_a, val_a, col_b, val_b)

    col_izq, col_der = st.columns([1.05, 1])
    with col_izq:
        st.markdown("#### Tabla de contingencia con frecuencias marginales")
        tabla_visible = tabla_cruce.reset_index()
        st.dataframe(tabla_visible, width="stretch", hide_index=True)
    with col_der:
        fig_heat = plotly_mapa_calor_contingencia(
            tabla_cruce,
            titulo=f"Mapa de calor: {etiqueta_a} vs. {etiqueta_b}",
            etiqueta_x=etiqueta_b,
            etiqueta_y=etiqueta_a,
        )
        st.plotly_chart(fig_heat, width="stretch")

    st.markdown(f"#### Probabilidades calculadas para $A$: `{desc_a}` y $B$: `{desc_b}`")
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.metric("P(A)", f"{prob['p_a']:.4f}")
        st.caption(f"{prob['n_a']}/{prob['n']} ({prob['p_a'] * 100:.1f}%)")
    with m2:
        st.metric("P(B)", f"{prob['p_b']:.4f}")
        st.caption(f"{prob['n_b']}/{prob['n']} ({prob['p_b'] * 100:.1f}%)")
    with m3:
        n_ac = prob["n"] - prob["n_a"]
        st.metric("P(Aᶜ)", f"{prob['p_a_comp']:.4f}")
        st.caption(f"{n_ac}/{prob['n']} ({prob['p_a_comp'] * 100:.1f}%)")
    with m4:
        n_bc = prob["n"] - prob["n_b"]
        st.metric("P(Bᶜ)", f"{prob['p_b_comp']:.4f}")
        st.caption(f"{n_bc}/{prob['n']} ({prob['p_b_comp'] * 100:.1f}%)")

    m5, m6, m7, m8 = st.columns(4)
    with m5:
        st.metric("P(A ∩ B)", f"{prob['p_inter']:.4f}")
        st.caption(f"{prob['n_inter']}/{prob['n']} ({prob['p_inter'] * 100:.1f}%)")
    with m6:
        st.metric("P(A ∪ B)", f"{prob['p_union']:.4f}")
        st.caption(f"{prob['n_union']}/{prob['n']} ({prob['p_union'] * 100:.1f}%)")
    with m7:
        if pd.notna(prob["p_a_dado_b"]):
            st.metric("P(A | B)", f"{prob['p_a_dado_b']:.4f}")
            st.caption(f"{prob['n_inter']}/{prob['n_b']} ({prob['p_a_dado_b'] * 100:.1f}%)")
        else:
            st.metric("P(A | B)", "N/A")
            st.caption("0 casos en B")
    with m8:
        if pd.notna(prob["p_b_dado_a"]):
            st.metric("P(B | A)", f"{prob['p_b_dado_a']:.4f}")
            st.caption(f"{prob['n_inter']}/{prob['n_a']} ({prob['p_b_dado_a'] * 100:.1f}%)")
        else:
            st.metric("P(B | A)", "N/A")
            st.caption("0 casos en A")

    col_bayes, col_indep = st.columns(2)
    with col_bayes:
        st.info(
            f"**Verificación de Bayes:**\n\n"
            f"$P(A|B) = \\frac{{P(B|A) \\cdot P(A)}}{{P(B)}} = {prob['p_a_dado_b_bayes']:.4f}$ "
            f"(coincide con $P(A|B) = {prob['p_a_dado_b']:.4f}$)."
        )
    with col_indep:
        dif = prob["diferencia_independencia"]
        if prob["son_independientes"]:
            conclusion = "Los eventos son **aproximadamente INDEPENDIENTES**."
        elif 0 < dif < 0.02:
            conclusion = (
                "Son formalmente **DEPENDIENTES**, aunque la diferencia es mínima "
                "(dependencia muy débil en la muestra)."
            )
        else:
            conclusion = "Los eventos son **DEPENDIENTES**."
        st.info(
            f"**Prueba de Independencia:**\n\n"
            f"$P(A \\cap B) = {prob['p_inter']:.4f}$ vs. $P(A)\\cdot P(B) = {prob['producto_marginal']:.4f}$ "
            f"(diferencia = {dif:.4f}). {conclusion}"
        )


def _render_pestana_4(df: pd.DataFrame) -> None:
    """Pestaña 4: Correlación, Regresión Lineal Simple y Pronóstico."""
    st.subheader("4. Correlación, Regresión Lineal Simple y Pronóstico")
    st.write(
        "Modelamos la relación lineal entre dos variables cuantitativas mediante Mínimos Cuadrados "
        "y realizamos pronósticos interactivos."
    )

    cols_num = [c for c in df.select_dtypes(include="number").columns if c.lower() != "id"]
    if len(cols_num) < 2:
        st.warning("Se necesitan al menos dos columnas numéricas para ajustar una regresión lineal.")
        return

    idx_x = cols_num.index("anillo") if "anillo" in cols_num else 0
    idx_y = cols_num.index("tiempo_ida_min") if "tiempo_ida_min" in cols_num else (1 if len(cols_num) > 1 else 0)

    c1, c2 = st.columns(2)
    col_x = c1.selectbox("Variable independiente (X):", options=cols_num, index=idx_x, format_func=_nombre_col)
    col_y = c2.selectbox("Variable dependiente (Y):", options=cols_num, index=idx_y, format_func=_nombre_col)

    if col_x == col_y:
        st.warning("Elijamos dos variables distintas para evaluar correlación y regresión.")
        return

    try:
        modelo = regresion_lineal_simple(df[col_x], df[col_y])
    except ValueError as exc:
        st.error(f"No se pudo ajustar el modelo: {exc}")
        return

    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Covarianza (Sxy)", f"{modelo['covarianza_sxy']:.4f}")
    k2.metric("Pearson (r)", f"{modelo['pearson_r']:.4f}")
    k3.metric("R²", f"{modelo['r2'] * 100:.1f}%")
    k4.metric("Pendiente (b)", f"{modelo['pendiente_b']:.4f}")
    k5.metric("Intercepto (a)", f"{modelo['intercepto_a']:.4f}")

    unidad_y = _unidad_col(col_y)
    sufijo_y = f" {unidad_y}" if unidad_y else ""
    sujeto_x = (
        "por cada anillo adicional de residencia"
        if col_x == "anillo"
        else f"por cada unidad adicional de {_nombre_col(col_x).lower()}"
    )
    accion = "aumenta" if modelo["pendiente_b"] >= 0 else "disminuye"

    st.success(f"**Ecuación estimada:** `{modelo['ecuacion']}` — **{modelo['interpretacion_r']}**")
    st.caption(
        f"**Interpretación de la pendiente:** {sujeto_x}, el {_nombre_col(col_y).lower()} estimado "
        f"{accion} en promedio **{abs(modelo['pendiente_b']):.2f}{sufijo_y}**."
    )

    col_disp, col_pred = st.columns([1.4, 1])
    with col_pred:
        st.markdown("#### Calculadora de pronóstico")
        x_min = float(df[col_x].min())
        x_max = float(df[col_x].max())
        es_entero = bool((df[col_x].dropna() % 1 == 0).all())

        if col_x == "anillo":
            x_nuevo = st.slider(
                "Ingresamos el anillo de residencia (10 = Fuera de los anillos):",
                min_value=1,
                max_value=10,
                value=5,
                step=1,
            )
        elif es_entero and (x_max - x_min) <= 100:
            x_nuevo = st.slider(
                f"Valor de {_nombre_col(col_x)}:",
                min_value=int(x_min),
                max_value=int(x_max),
                value=int(round((x_min + x_max) / 2)),
                step=1,
            )
        else:
            x_nuevo = st.number_input(
                f"Valor de {_nombre_col(col_x)}:",
                value=float(round(df[col_x].mean(), 2)),
            )

        y_est = pronosticar(modelo, float(x_nuevo))
        st.metric(
            label=f"Pronóstico estimado de {_nombre_col(col_y)}",
            value=f"{y_est:.2f}{sufijo_y}",
        )
        st.caption(
            f"Cálculo aplicado: Ŷ = {modelo['intercepto_a']:.4f} + ({modelo['pendiente_b']:.4f}) × {x_nuevo} "
            f"= {y_est:.2f}{sufijo_y}."
        )

    with col_disp:
        fig_reg = plotly_dispersion_regresion(
            df,
            col_x=col_x,
            col_y=col_y,
            modelo=modelo,
            titulo=f"Dispersión y Regresión: {_nombre_col(col_x)} vs. {_nombre_col(col_y)}",
            etiqueta_x=_nombre_col(col_x),
            etiqueta_y=_nombre_col(col_y),
            punto_pronostico=(float(x_nuevo), y_est),
        )
        st.plotly_chart(fig_reg, width="stretch")

    with st.expander("Ver tabla auxiliar de cálculo (Mínimos Cuadrados)", expanded=False):
        datos_aux = df[[col_x, col_y]].dropna()
        vx = pd.to_numeric(datos_aux[col_x], errors="coerce")
        vy = pd.to_numeric(datos_aux[col_y], errors="coerce")
        validos = vx.notna() & vy.notna()
        vx = vx[validos]
        vy = vy[validos]

        x_bar = float(vx.mean())
        y_bar = float(vy.mean())
        dx = vx - x_bar
        dy = vy - y_bar
        dx_dy = dx * dy
        dx2 = dx ** 2
        dy2 = dy ** 2

        tabla_aux = pd.DataFrame({
            "X": [f"{v:g}" for v in vx],
            "Y": [f"{v:g}" for v in vy],
            "X - X̄": [f"{v:.4f}" for v in dx],
            "Y - Ȳ": [f"{v:.4f}" for v in dy],
            "(X - X̄)(Y - Ȳ)": [f"{v:.4f}" for v in dx_dy],
            "(X - X̄)²": [f"{v:.4f}" for v in dx2],
            "(Y - Ȳ)²": [f"{v:.4f}" for v in dy2],
        })
        fila_suma = pd.DataFrame([{
            "X": f"Σ (n={len(vx)})",
            "Y": f"ΣY = {vy.sum():.2f}",
            "X - X̄": f"Σ = {dx.sum():.4f}",
            "Y - Ȳ": f"Σ = {dy.sum():.4f}",
            "(X - X̄)(Y - Ȳ)": f"Σ = {dx_dy.sum():.4f}",
            "(X - X̄)²": f"Σ = {dx2.sum():.4f}",
            "(Y - Ȳ)²": f"Σ = {dy2.sum():.4f}",
        }])
        tabla_aux_total = pd.concat([tabla_aux, fila_suma], ignore_index=True)
        st.dataframe(tabla_aux_total, width="stretch", hide_index=True)
        st.caption(
            f"Medias: X̄ = {x_bar:.4f}, Ȳ = {y_bar:.4f} | "
            f"Sxy = {dx_dy.sum():.4f} / ({len(vx)} - 1) = {modelo['covarianza_sxy']:.4f} | "
            f"b = {dx_dy.sum():.4f} / {dx2.sum():.4f} = {modelo['pendiente_b']:.4f}"
        )


def main() -> None:
    st.set_page_config(
        page_title="Proyecto MAT 202 - Transporte FICCT UAGRM",
        page_icon="📊",
        layout="wide",
    )

    st.title("Análisis Estadístico del Transporte Estudiantil — FICCT (UAGRM)")
    st.caption(
        "Proyecto Final de Probabilidad y Estadística I (MAT 202) | Docente: Ing. Diego Antequera Virhuez | "
        "Tiempo de traslado, gasto semanal y satisfacción"
    )

    df_filtrado, _ = _cargar_datos_barra_lateral()

    if df_filtrado.empty:
        st.warning("Los filtros seleccionados dejaron 0 registros. Ajustemos los filtros en la barra lateral.")
        return

    tab1, tab2, tab3, tab4 = st.tabs([
        "1. Datos y Tablas de Frecuencia",
        "2. Descriptiva, Posición y Forma",
        "3. Bidimensional y Probabilidades",
        "4. Correlación, Regresión y Pronóstico",
    ])

    with tab1:
        _render_pestana_1(df_filtrado)
    with tab2:
        _render_pestana_2(df_filtrado)
    with tab3:
        _render_pestana_3(df_filtrado)
    with tab4:
        _render_pestana_4(df_filtrado)


if __name__ == "__main__":
    main()
