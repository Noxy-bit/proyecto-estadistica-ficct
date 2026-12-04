"""
Motor estadístico del proyecto de Probabilidad y Estadística I (MAT 202).

Todas las funciones están implementadas usando las fórmulas vistas en clase,
con nombres claros y comentarios en español para facilitar el estudio y la defensa.
"""

import math
from typing import Any, Iterable
import numpy as np
import pandas as pd


# ==============================================================================
# 1. TABLAS DE FRECUENCIAS (CUALITATIVAS Y CUANTITATIVAS AGRUPADAS)
# ==============================================================================

def tabla_frecuencias_cualitativa(
    serie: pd.Series,
    etiquetas: dict[Any, str] | None = None,
    orden_categorias: list[Any] | None = None,
) -> pd.DataFrame:
    """
    Construye la tabla de frecuencias para una variable cualitativa o discreta.

    Columnas devueltas:
      - Categoría: valor o etiqueta de la categoría
      - f: frecuencia absoluta
      - fr: frecuencia relativa (f / n)
      - %: frecuencia porcentual (fr * 100)
      - F: frecuencia absoluta acumulada
      - F%: frecuencia porcentual acumulada
    """
    limpia = serie.dropna()
    n = len(limpia)
    if n == 0:
        return pd.DataFrame(columns=["Categoría", "f", "fr", "%", "F", "F%"])

    conteo = limpia.value_counts()

    if orden_categorias is not None:
        # Incluimos las categorías en el orden especificado (incluso si f = 0)
        indices = list(orden_categorias)
        for idx in conteo.index:
            if idx not in indices:
                indices.append(idx)
        conteo = conteo.reindex(indices, fill_value=0)
    else:
        # Si es numérica discreta, ordenamos por valor; si es texto, por frecuencia descendente
        if pd.api.types.is_numeric_dtype(limpia):
            conteo = conteo.sort_index()

    filas = []
    acum_f = 0
    for cat, f in conteo.items():
        f_int = int(f)
        acum_f += f_int
        fr = f_int / n
        nombre_cat = etiquetas.get(cat, cat) if etiquetas else cat
        filas.append({
            "Categoría": str(nombre_cat),
            "f": f_int,
            "fr": round(fr, 4),
            "%": round(fr * 100, 2),
            "F": acum_f,
            "F%": round((acum_f / n) * 100, 2),
        })

    return pd.DataFrame(filas)


def tabla_frecuencias_agrupada(serie: pd.Series) -> dict[str, Any]:
    """
    Construye la tabla de frecuencias agrupadas usando la Regla de Sturges:
      - k = 1 + 3.322 * log10(n)
      - R = xmax - xmin
      - C = amplitud de clase

    Devuelve un diccionario con:
      - tabla: DataFrame con Intervalo, Li, Ls, PM, fi, Fi, hi, Hi, %, F%
      - n, k_exacto, k, minimo, maximo, rango, amplitud
    """
    datos = pd.to_numeric(serie.dropna(), errors="coerce").dropna().to_numpy(dtype=float)
    n = len(datos)
    if n == 0:
        raise ValueError("La serie no contiene datos numéricos válidos.")

    x_min = float(np.min(datos))
    x_max = float(np.max(datos))
    rango = x_max - x_min

    # Regla de Sturges
    k_exacto = 1.0 + 3.322 * math.log10(n)
    k = max(1, round(k_exacto))

    # Calculamos la amplitud C buscando intervalos limpios
    if rango == 0:
        amplitud = 1.0
        k = 1
    else:
        es_entero = bool(np.all(np.isclose(datos, np.round(datos))))
        if es_entero and rango >= k:
            amplitud = float(math.ceil(rango / k))
        else:
            amplitud = rango / k

    filas = []
    f_acum = 0
    li = x_min

    for i in range(k):
        ls = li + amplitud
        # Última clase: aseguramos incluir el máximo exacto
        if i == k - 1:
            ls_efectivo = max(ls, x_max)
            mascara = (datos >= li) & (datos <= ls_efectivo + 1e-9)
            etiqueta = f"[{_fmt_num(li)} - {_fmt_num(ls_efectivo)}]"
            ls_mostrar = ls_efectivo
        else:
            mascara = (datos >= li) & (datos < ls)
            etiqueta = f"[{_fmt_num(li)} - {_fmt_num(ls)})"
            ls_mostrar = ls

        fi = int(np.sum(mascara))
        f_acum += fi
        hi = fi / n
        hi_acum = f_acum / n
        pm = (li + ls_mostrar) / 2.0

        filas.append({
            "Intervalo": etiqueta,
            "Li": round(li, 4),
            "Ls": round(ls_mostrar, 4),
            "PM": round(pm, 4),
            "fi": fi,
            "Fi": f_acum,
            "hi": round(hi, 4),
            "Hi": round(hi_acum, 4),
            "%": round(hi * 100, 2),
            "F%": round(hi_acum * 100, 2),
        })
        li = ls

    return {
        "tabla": pd.DataFrame(filas),
        "n": n,
        "k_exacto": k_exacto,
        "k": k,
        "minimo": x_min,
        "maximo": x_max,
        "rango": rango,
        "amplitud": amplitud,
    }


def _fmt_num(valor: float) -> str:
    """Formatea un número eliminando decimales innecesarios si es entero."""
    if abs(valor - round(valor)) < 1e-6:
        return str(int(round(valor)))
    return f"{valor:.2f}"


# ==============================================================================
# 2. MEDIDAS DESCRIPTIVAS: TENDENCIA CENTRAL, POSICIÓN, DISPERSIÓN Y FORMA
# ==============================================================================

def interpretar_cv(cv: float) -> str:
    """Interpreta el Coeficiente de Variación según el criterio de clase."""
    if np.isnan(cv):
        return "No aplica (media igual a cero)"
    if cv < 20.0:
        return "Baja dispersión (datos homogéneos)"
    if cv <= 40.0:
        return "Dispersión moderada"
    return "Alta dispersión (datos heterogéneos)"


def interpretar_asimetria(as2: float) -> str:
    """Interpreta el Segundo Coeficiente de Asimetría de Pearson (As2)."""
    if np.isnan(as2):
        return "No aplica (desviación estándar cero)"
    if as2 > 0.05:
        return "Asimétrica positiva (sesgo hacia la derecha)"
    if as2 < -0.05:
        return "Asimétrica negativa (sesgo hacia la izquierda)"
    return "Aproximadamente simétrica"


def calcular_medidas_sin_agrupar(serie: pd.Series) -> dict[str, Any]:
    """
    Calcula todas las medidas descriptivas para datos sin agrupar:
      - Media, Mediana, Moda
      - Cuartiles (Q1, Q2, Q3) y Decil 9 (D9)
      - Rango, Varianza muestral (S^2, con n-1), Desviación estándar (S), CV
      - Segundo Coeficiente de Asimetría de Pearson (As2)
    """
    datos = pd.to_numeric(serie.dropna(), errors="coerce").dropna().to_numpy(dtype=float)
    n = len(datos)
    if n == 0:
        raise ValueError("La serie no contiene datos numéricos válidos.")

    media = float(np.mean(datos))
    mediana = float(np.median(datos))

    # Moda muestral (puede haber una o más; si todas tienen frecuencia 1, no hay moda única)
    valores, conteos = np.unique(datos, return_counts=True)
    max_freq = int(np.max(conteos))
    if max_freq == 1 and len(valores) > 1:
        modas = []
        moda_texto = "Sin moda (todos únicos)"
    else:
        modas = [float(v) for v, c in zip(valores, conteos) if c == max_freq]
        moda_texto = ", ".join(_fmt_num(m) for m in modas)

    # Cuartiles y Decil 9
    q1, q2, q3 = [float(q) for q in np.percentile(datos, [25, 50, 75])]
    d9 = float(np.percentile(datos, 90))

    # Dispersión muestral (ddof=1 -> denominador n - 1)
    rango = float(np.max(datos) - np.min(datos))
    if n > 1:
        varianza = float(np.sum((datos - media) ** 2) / (n - 1))
        desv_est = math.sqrt(varianza)
    else:
        varianza = 0.0
        desv_est = 0.0

    cv = (desv_est / media) * 100.0 if media != 0 else float("nan")

    # Forma: Segundo Coeficiente de Asimetría de Pearson: As2 = 3 * (media - mediana) / S
    as2 = (3.0 * (media - mediana)) / desv_est if desv_est > 0 else float("nan")

    return {
        "n": n,
        "minimo": float(np.min(datos)),
        "maximo": float(np.max(datos)),
        "media": media,
        "mediana": mediana,
        "modas": modas,
        "moda_texto": moda_texto,
        "q1": q1,
        "q2": q2,
        "q3": q3,
        "d9": d9,
        "rango": rango,
        "varianza": varianza,
        "desviacion_estandar": desv_est,
        "cv": cv,
        "interpretacion_cv": interpretar_cv(cv),
        "as2_pearson": as2,
        "interpretacion_asimetria": interpretar_asimetria(as2),
    }


def _cuantil_agrupado(tabla: pd.DataFrame, n: int, posicion: float) -> dict[str, Any]:
    """
    Aplica la fórmula de cuantiles para datos agrupados:
      X_p = Li + ((posicion - F_{i-1}) / fi) * C
    Devuelve el valor calculado y los componentes paso a paso.
    """
    for idx, fila in tabla.iterrows():
        if fila["Fi"] >= posicion:
            li = float(fila["Li"])
            ls = float(fila["Ls"])
            c = ls - li
            fi = float(fila["fi"])
            fi_ant = float(tabla.loc[idx - 1, "Fi"]) if idx > 0 else 0.0
            valor = li + ((posicion - fi_ant) / fi) * c if fi > 0 else li
            return {
                "valor": float(valor),
                "intervalo": fila["Intervalo"],
                "posicion": float(posicion),
                "Li": li,
                "Fi_anterior": fi_ant,
                "fi": fi,
                "C": c,
            }

    ultima = tabla.iloc[-1]
    return {
        "valor": float(ultima["Ls"]),
        "intervalo": ultima["Intervalo"],
        "posicion": float(posicion),
        "Li": float(ultima["Li"]),
        "Fi_anterior": 0.0,
        "fi": float(ultima["fi"]),
        "C": float(ultima["Ls"] - ultima["Li"]),
    }


def calcular_medidas_agrupadas(serie: pd.Series) -> dict[str, Any]:
    """
    Calcula las medidas descriptivas sobre la tabla agrupada de Sturges:
      - Media agrupada: sum(fi * PMi) / n
      - Mediana agrupada y Moda agrupada
      - Q1, Q2, Q3 y D9 con fórmula de datos agrupados y desglose paso a paso
      - Varianza agrupada (n-1), S, CV y As2 de Pearson
    """
    res_tabla = tabla_frecuencias_agrupada(serie)
    tabla = res_tabla["tabla"]
    n = res_tabla["n"]

    # Media agrupada
    media = float((tabla["fi"] * tabla["PM"]).sum() / n)

    # Cuartiles y Decil 9 con fórmula de datos agrupados
    detalle_q1 = _cuantil_agrupado(tabla, n, (1 * n) / 4.0)
    detalle_q2 = _cuantil_agrupado(tabla, n, (2 * n) / 4.0)
    detalle_q3 = _cuantil_agrupado(tabla, n, (3 * n) / 4.0)
    detalle_d9 = _cuantil_agrupado(tabla, n, (9 * n) / 10.0)
    mediana = detalle_q2["valor"]

    # Moda agrupada: Mo = Li + (d1 / (d1 + d2)) * C
    idx_modal = int(tabla["fi"].idxmax())
    fila_modal = tabla.loc[idx_modal]
    f_modal = float(fila_modal["fi"])
    f_ant = float(tabla.loc[idx_modal - 1, "fi"]) if idx_modal > 0 else 0.0
    f_sig = float(tabla.loc[idx_modal + 1, "fi"]) if idx_modal < len(tabla) - 1 else 0.0
    d1 = f_modal - f_ant
    d2 = f_modal - f_sig
    c_modal = float(fila_modal["Ls"] - fila_modal["Li"])
    moda = float(fila_modal["Li"]) + (d1 / (d1 + d2)) * c_modal if (d1 + d2) > 0 else float(fila_modal["PM"])

    # Varianza y desviación estándar muestral agrupadas
    if n > 1:
        varianza = float((tabla["fi"] * ((tabla["PM"] - media) ** 2)).sum() / (n - 1))
        desv_est = math.sqrt(varianza)
    else:
        varianza = 0.0
        desv_est = 0.0

    cv = (desv_est / media) * 100.0 if media != 0 else float("nan")
    as2 = (3.0 * (media - mediana)) / desv_est if desv_est > 0 else float("nan")

    return {
        "n": n,
        "tabla_info": res_tabla,
        "media": media,
        "mediana": mediana,
        "moda": moda,
        "clase_modal": fila_modal["Intervalo"],
        "q1": detalle_q1["valor"],
        "q2": detalle_q2["valor"],
        "q3": detalle_q3["valor"],
        "d9": detalle_d9["valor"],
        "detalle_q1": detalle_q1,
        "detalle_q2": detalle_q2,
        "detalle_q3": detalle_q3,
        "detalle_d9": detalle_d9,
        "varianza": varianza,
        "desviacion_estandar": desv_est,
        "cv": cv,
        "interpretacion_cv": interpretar_cv(cv),
        "as2_pearson": as2,
        "interpretacion_asimetria": interpretar_asimetria(as2),
    }


# ==============================================================================
# 3. ESTADÍSTICA BIDIMENSIONAL Y PROBABILIDADES
# ==============================================================================

def tabla_contingencia(
    df: pd.DataFrame,
    col_fila: str,
    col_col: str,
) -> pd.DataFrame:
    """
    Construye una tabla de contingencia con totales marginales de filas y columnas.
    """
    return pd.crosstab(
        df[col_fila],
        df[col_col],
        margins=True,
        margins_name="Total",
    )


def _mascara_valores(serie: pd.Series, valores: Any) -> pd.Series:
    """Genera una máscara booleana tanto para un valor único como para una lista de valores."""
    if isinstance(valores, (list, tuple, set)):
        return serie.isin(list(valores))
    return serie == valores


def calcular_probabilidades_eventos(
    df: pd.DataFrame,
    col_a: str,
    valores_a: Any,
    col_b: str,
    valores_b: Any,
) -> dict[str, Any]:
    """
    Calcula las probabilidades fundamentales entre dos eventos A y B:
      - P(A), P(B), P(A^c), P(B^c)
      - P(A ∩ B), P(A ∪ B)
      - Condicionales P(A|B) y P(B|A)
      - Verificación del Teorema de Bayes e Independencia estadística
    """
    n = len(df)
    if n == 0:
        raise ValueError("El DataFrame está vacío.")

    mascara_a = _mascara_valores(df[col_a], valores_a)
    mascara_b = _mascara_valores(df[col_b], valores_b)

    n_a = int(mascara_a.sum())
    n_b = int(mascara_b.sum())
    n_inter = int((mascara_a & mascara_b).sum())
    n_union = int((mascara_a | mascara_b).sum())

    p_a = n_a / n
    p_b = n_b / n
    p_a_comp = 1.0 - p_a
    p_b_comp = 1.0 - p_b
    p_inter = n_inter / n
    p_union = p_a + p_b - p_inter

    p_a_dado_b = (p_inter / p_b) if p_b > 0 else float("nan")
    p_b_dado_a = (p_inter / p_a) if p_a > 0 else float("nan")

    # Teorema de Bayes: P(A|B) = [P(B|A) * P(A)] / P(B)
    p_a_dado_b_bayes = ((p_b_dado_a * p_a) / p_b) if (p_b > 0 and not np.isnan(p_b_dado_a)) else float("nan")

    # Prueba de independencia: P(A ∩ B) == P(A) * P(B)
    producto_marginal = p_a * p_b
    diferencia_indep = abs(p_inter - producto_marginal)
    son_independientes = diferencia_indep < 0.01

    return {
        "n": n,
        "n_a": n_a,
        "n_b": n_b,
        "n_inter": n_inter,
        "n_union": n_union,
        "p_a": p_a,
        "p_b": p_b,
        "p_a_comp": p_a_comp,
        "p_b_comp": p_b_comp,
        "p_inter": p_inter,
        "p_union": p_union,
        "p_a_dado_b": p_a_dado_b,
        "p_b_dado_a": p_b_dado_a,
        "p_a_dado_b_bayes": p_a_dado_b_bayes,
        "producto_marginal": producto_marginal,
        "diferencia_independencia": diferencia_indep,
        "son_independientes": son_independientes,
    }


# ==============================================================================
# 4. CORRELACIÓN Y REGRESIÓN LINEAL SIMPLE (MÍNIMOS CUADRADOS)
# ==============================================================================

def interpretar_pearson(r: float) -> str:
    """Interpreta dirección e intensidad del coeficiente de correlación de Pearson (r)."""
    if np.isnan(r):
        return "No se pudo calcular la correlación"

    abs_r = abs(r)
    if abs_r < 0.05:
        return "Correlación prácticamente nula"

    direccion = "positiva (directa)" if r > 0 else "negativa (inversa)"
    if abs_r >= 0.80:
        intensidad = "muy fuerte"
    elif abs_r >= 0.60:
        intensidad = "fuerte"
    elif abs_r >= 0.40:
        intensidad = "moderada"
    elif abs_r >= 0.20:
        intensidad = "débil"
    else:
        intensidad = "muy débil"

    return f"Correlación {direccion} {intensidad}"


def regresion_lineal_simple(x: pd.Series, y: pd.Series) -> dict[str, Any]:
    """
    Ajusta una recta de regresión lineal simple por Mínimos Cuadrados: Y_hat = a + b*X.

    Fórmulas:
      - Covarianza muestral: Sxy = sum((xi - x_bar)*(yi - y_bar)) / (n - 1)
      - Correlación de Pearson: r = Sxy / (Sx * Sy)
      - Pendiente: b = sum((xi - x_bar)*(yi - y_bar)) / sum((xi - x_bar)^2)
      - Intercepto: a = y_bar - b * x_bar
    """
    df_par = pd.DataFrame({
        "x": pd.to_numeric(x, errors="coerce"),
        "y": pd.to_numeric(y, errors="coerce"),
    }).dropna()

    n = len(df_par)
    if n < 2:
        raise ValueError("Se necesitan al menos 2 pares numéricos válidos para regresión.")

    vx = df_par["x"].to_numpy(dtype=float)
    vy = df_par["y"].to_numpy(dtype=float)

    x_media = float(np.mean(vx))
    y_media = float(np.mean(vy))

    dx = vx - x_media
    dy = vy - y_media

    sxx = float(np.sum(dx ** 2))
    syy = float(np.sum(dy ** 2))
    sxy_suma = float(np.sum(dx * dy))

    covarianza = sxy_suma / (n - 1)
    sx = math.sqrt(sxx / (n - 1))
    sy = math.sqrt(syy / (n - 1))

    r = covarianza / (sx * sy) if (sx > 0 and sy > 0) else float("nan")
    r2 = r ** 2 if not np.isnan(r) else float("nan")

    if sxx == 0:
        raise ValueError("La variable independiente X no tiene variación (Sxx = 0).")

    pendiente_b = sxy_suma / sxx
    intercepto_a = y_media - pendiente_b * x_media

    signo = "+" if pendiente_b >= 0 else "-"
    ecuacion = f"Ŷ = {intercepto_a:.4f} {signo} {abs(pendiente_b):.4f}·X"

    return {
        "n": n,
        "x_media": x_media,
        "y_media": y_media,
        "sx": sx,
        "sy": sy,
        "covarianza_sxy": covarianza,
        "pearson_r": r,
        "r2": r2,
        "interpretacion_r": interpretar_pearson(r),
        "pendiente_b": pendiente_b,
        "intercepto_a": intercepto_a,
        "ecuacion": ecuacion,
    }


def pronosticar(modelo: dict[str, Any], x_nuevo: float) -> float:
    """Evalúa la recta estimada Y_hat = a + b * x_nuevo."""
    return float(modelo["intercepto_a"] + modelo["pendiente_b"] * x_nuevo)
