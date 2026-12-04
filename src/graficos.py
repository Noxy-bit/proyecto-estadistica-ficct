"""
Módulo de visualización del proyecto (MAT 202).

Incluye:
  - Gráficos interactivos con Plotly para la aplicación web en Streamlit.
  - Gráficos estáticos de alta resolución (300 DPI) con Matplotlib/Seaborn
    para insertar directamente en el informe APA 7.
"""

from pathlib import Path
from typing import Any
import matplotlib
matplotlib.use("Agg")  # Backend sin ventana para generar PNG sin errores
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import seaborn as sns


PALETA_AZUL = "#1f5a8a"
PALETA_ACENTO = "#d95f02"
PALETA_VERDE = "#1b9e77"


# ==============================================================================
# 1. GRÁFICOS INTERACTIVOS CON PLOTLY (PARA STREAMLIT)
# ==============================================================================

def plotly_barras_cualitativa(
    tabla: pd.DataFrame,
    titulo: str,
    etiqueta_x: str,
) -> go.Figure:
    """Gráfico de barras interactivo para variables cualitativas o discretas."""
    fig = px.bar(
        tabla,
        x="Categoría",
        y="f",
        text=tabla.apply(lambda r: f"{int(r['f'])} ({r['%']:.1f}%)", axis=1),
        title=titulo,
        labels={"Categoría": etiqueta_x, "f": "Frecuencia absoluta (f)"},
        color_discrete_sequence=[PALETA_AZUL],
    )
    fig.update_traces(textposition="outside", cliponaxis=False)
    fig.update_layout(
        template="plotly_white",
        yaxis_title="Frecuencia absoluta (f)",
        xaxis_title=etiqueta_x,
        margin=dict(t=60, b=40, l=40, r=20),
    )
    return fig


def plotly_histograma_agrupado(
    tabla_info: dict[str, Any],
    titulo: str,
    etiqueta_x: str,
) -> go.Figure:
    """Histograma de frecuencias agrupadas según la Regla de Sturges."""
    tabla = tabla_info["tabla"]
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=tabla["Intervalo"],
            y=tabla["fi"],
            text=tabla.apply(lambda r: f"{int(r['fi'])} ({r['%']:.1f}%)", axis=1),
            textposition="outside",
            marker_color=PALETA_AZUL,
            name="Frecuencia (fi)",
        )
    )
    fig.update_layout(
        template="plotly_white",
        title=titulo,
        xaxis_title=f"{etiqueta_x} (Intervalos de Sturges, k={tabla_info['k']})",
        yaxis_title="Frecuencia absoluta (fi)",
        bargap=0.05,
        margin=dict(t=60, b=40, l=40, r=20),
    )
    return fig


def plotly_caja_con_estadisticos(
    serie: pd.Series,
    titulo: str,
    etiqueta_y: str,
) -> go.Figure:
    """Diagrama de caja interactivo marcando la Media y la Mediana."""
    datos = pd.to_numeric(serie.dropna(), errors="coerce").dropna()
    media = float(datos.mean())
    mediana = float(datos.median())

    fig = go.Figure()
    fig.add_trace(
        go.Box(
            y=datos,
            name=etiqueta_y,
            boxpoints="all",
            jitter=0.25,
            pointpos=-1.6,
            marker_color=PALETA_AZUL,
            line_color=PALETA_AZUL,
        )
    )
    fig.add_hline(
        y=media,
        line_dash="dash",
        line_color=PALETA_ACENTO,
        annotation_text=f"Media = {media:.2f}",
        annotation_position="top right",
    )
    fig.add_hline(
        y=mediana,
        line_dash="dot",
        line_color=PALETA_VERDE,
        annotation_text=f"Mediana = {mediana:.2f}",
        annotation_position="bottom right",
    )
    fig.update_layout(
        template="plotly_white",
        title=titulo,
        yaxis_title=etiqueta_y,
        showlegend=False,
        margin=dict(t=60, b=30, l=40, r=20),
    )
    return fig


def plotly_mapa_calor_contingencia(
    tabla_cruce: pd.DataFrame,
    titulo: str,
    etiqueta_x: str | None = None,
    etiqueta_y: str | None = None,
) -> go.Figure:
    """Mapa de calor de frecuencias conjuntas (sin la fila/columna Total)."""
    cuerpo = tabla_cruce.drop(index="Total", errors="ignore").drop(columns="Total", errors="ignore")
    eje_x = etiqueta_x or str(cuerpo.columns.name or "Columna")
    eje_y = etiqueta_y or str(cuerpo.index.name or "Fila")
    fig = px.imshow(
        cuerpo,
        text_auto=True,
        color_continuous_scale="Blues",
        title=titulo,
        aspect="auto",
        labels=dict(x=eje_x, y=eje_y, color="f"),
    )
    fig.update_layout(
        template="plotly_white",
        xaxis_title=eje_x,
        yaxis_title=eje_y,
        margin=dict(t=60, b=40, l=40, r=20),
        coloraxis_colorbar_title="f",
    )
    return fig


def plotly_dispersion_regresion(
    df: pd.DataFrame,
    col_x: str,
    col_y: str,
    modelo: dict[str, Any],
    titulo: str,
    etiqueta_x: str,
    etiqueta_y: str,
    punto_pronostico: tuple[float, float] | None = None,
) -> go.Figure:
    """Diagrama de dispersión con la recta de mínimos cuadrados y el punto de pronóstico."""
    datos = df[[col_x, col_y]].dropna()
    x_vals = pd.to_numeric(datos[col_x], errors="coerce")
    y_vals = pd.to_numeric(datos[col_y], errors="coerce")

    x_min_linea = float(x_vals.min())
    x_max_linea = float(x_vals.max())
    if punto_pronostico is not None:
        x_min_linea = min(x_min_linea, punto_pronostico[0])
        x_max_linea = max(x_max_linea, punto_pronostico[0])

    x_linea = np.linspace(x_min_linea, x_max_linea, 100)
    y_linea = modelo["intercepto_a"] + modelo["pendiente_b"] * x_linea

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=x_vals,
            y=y_vals,
            mode="markers",
            name="Estudiantes observados",
            marker=dict(size=9, color=PALETA_AZUL, opacity=0.75),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=x_linea,
            y=y_linea,
            mode="lines",
            name=modelo["ecuacion"],
            line=dict(color=PALETA_ACENTO, width=3),
        )
    )
    if punto_pronostico is not None:
        xp, yp = punto_pronostico
        fig.add_trace(
            go.Scatter(
                x=[xp],
                y=[yp],
                mode="markers+text",
                name="Pronóstico",
                text=["Pronóstico"],
                textposition="top center",
                marker=dict(
                    size=16,
                    symbol="star",
                    color=PALETA_VERDE,
                    line=dict(color="#111111", width=1.5),
                ),
            )
        )

    fig.update_layout(
        template="plotly_white",
        title=f"{titulo} (r = {modelo['pearson_r']:.4f})",
        xaxis_title=etiqueta_x,
        yaxis_title=etiqueta_y,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
        margin=dict(t=75, b=40, l=40, r=20),
    )
    if col_x == "anillo":
        fig.update_xaxes(
            tickmode="array",
            tickvals=list(range(1, 11)),
            ticktext=[str(i) for i in range(1, 10)] + ["10 (Fuera)"],
        )
    return fig


# ==============================================================================
# 2. GRÁFICOS ESTÁTICOS DE 300 DPI CON MATPLOTLIB (PARA INFORME APA 7)
# ==============================================================================

def _configurar_estilo_apa() -> None:
    """Aplica estilo limpio y legible adecuado para informes académicos APA 7."""
    sns.set_theme(style="whitegrid", context="paper")
    plt.rcParams.update({
        "figure.dpi": 300,
        "savefig.dpi": 300,
        "font.size": 10,
        "axes.titlesize": 11,
        "axes.titleweight": "bold",
        "axes.labelsize": 10,
        "axes.edgecolor": "#444444",
    })


def guardar_barras_cualitativa_png(
    tabla: pd.DataFrame,
    ruta_salida: Path,
    titulo: str,
    etiqueta_x: str,
) -> Path:
    """Guarda un gráfico de barras limpio en PNG (300 DPI)."""
    _configurar_estilo_apa()
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    barras = ax.bar(tabla["Categoría"], tabla["f"], color=PALETA_AZUL, edgecolor="#163e5f", width=0.6)

    for barra, (_, fila) in zip(barras, tabla.iterrows()):
        altura = barra.get_height()
        ax.text(
            barra.get_x() + barra.get_width() / 2,
            altura + 0.5,
            f"{int(fila['f'])} ({fila['%']:.1f}%)",
            ha="center",
            va="bottom",
            fontsize=8.5,
        )

    ax.set_title(titulo, pad=12)
    ax.set_xlabel(etiqueta_x)
    ax.set_ylabel("Frecuencia absoluta (f)")
    ax.set_ylim(0, max(tabla["f"].max() * 1.18, 5))
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.xticks(rotation=15 if len(tabla) > 4 else 0)
    plt.tight_layout()
    fig.savefig(ruta_salida, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return ruta_salida


def guardar_histograma_agrupado_png(
    tabla_info: dict[str, Any],
    ruta_salida: Path,
    titulo: str,
    etiqueta_x: str,
) -> Path:
    """Guarda el histograma de frecuencias agrupadas (Sturges) en PNG (300 DPI)."""
    _configurar_estilo_apa()
    tabla = tabla_info["tabla"]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    barras = ax.bar(tabla["Intervalo"], tabla["fi"], color=PALETA_AZUL, edgecolor="white", width=0.92)

    for barra, (_, fila) in zip(barras, tabla.iterrows()):
        altura = barra.get_height()
        ax.text(
            barra.get_x() + barra.get_width() / 2,
            altura + 0.3,
            f"{int(fila['fi'])}\n({fila['%']:.1f}%)",
            ha="center",
            va="bottom",
            fontsize=8,
        )

    ax.set_title(titulo, pad=12)
    ax.set_xlabel(f"{etiqueta_x} (Sturges k = {tabla_info['k']})")
    ax.set_ylabel("Frecuencia absoluta (fi)")
    ax.set_ylim(0, max(tabla["fi"].max() * 1.22, 5))
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.xticks(rotation=20)
    plt.tight_layout()
    fig.savefig(ruta_salida, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return ruta_salida


def guardar_boxplot_gasto_png(
    gasto_completo: pd.Series,
    gasto_sin_atipicos: pd.Series,
    ruta_salida: Path,
) -> Path:
    """
    Compara el gasto semanal con y sin los valores atípicos (120 y 200 Bs)
    para ilustrar el efecto de los outliers sobre la media frente a la mediana.
    """
    _configurar_estilo_apa()
    fig, ejes = plt.subplots(1, 2, figsize=(8.5, 4.2))

    series = [
        (gasto_completo, "Con atípicos (n = 54)"),
        (gasto_sin_atipicos, f"Sin atípicos (n = {len(gasto_sin_atipicos)})"),
    ]

    for ax, (serie, subtitulo) in zip(ejes, series):
        ax.boxplot(serie.dropna(), vert=True, patch_artist=True,
                   boxprops=dict(facecolor="#a6bddb", color=PALETA_AZUL),
                   medianprops=dict(color=PALETA_VERDE, linewidth=2))
        media = float(serie.mean())
        mediana = float(serie.median())
        ax.axhline(media, color=PALETA_ACENTO, linestyle="--", linewidth=1.4, label=f"Media: {media:.2f} Bs")
        ax.axhline(mediana, color=PALETA_VERDE, linestyle=":", linewidth=1.6, label=f"Mediana: {mediana:.1f} Bs")
        ax.set_title(subtitulo)
        ax.set_ylabel("Gasto semanal (Bs)")
        ax.set_xticks([])
        ax.legend(loc="upper right", fontsize=8.5)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    fig.suptitle("Efecto de los valores atípicos en el gasto semanal de transporte", fontsize=11.5, fontweight="bold")
    plt.tight_layout()
    fig.savefig(ruta_salida, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return ruta_salida


def guardar_mapa_calor_contingencia_png(
    tabla_cruce: pd.DataFrame,
    ruta_salida: Path,
    titulo: str,
    etiqueta_x: str | None = None,
    etiqueta_y: str | None = None,
) -> Path:
    """Guarda un mapa de calor de la tabla de contingencia en PNG (300 DPI)."""
    _configurar_estilo_apa()
    cuerpo = tabla_cruce.drop(index="Total", errors="ignore").drop(columns="Total", errors="ignore")
    eje_x = etiqueta_x or str(cuerpo.columns.name or "Columna")
    eje_y = etiqueta_y or str(cuerpo.index.name or "Fila")

    fig, ax = plt.subplots(figsize=(6.8, 4.2))
    sns.heatmap(cuerpo, annot=True, fmt="d", cmap="Blues", cbar_kws={"label": "Estudiantes"}, ax=ax)
    ax.set_title(titulo, pad=12)
    ax.set_xlabel(eje_x)
    ax.set_ylabel(eje_y)
    plt.tight_layout()
    fig.savefig(ruta_salida, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return ruta_salida


def guardar_dispersion_regresion_png(
    df: pd.DataFrame,
    col_x: str,
    col_y: str,
    modelo: dict[str, Any],
    ruta_salida: Path,
    titulo: str,
    etiqueta_x: str,
    etiqueta_y: str,
) -> Path:
    """Guarda el diagrama de dispersión con la recta de mínimos cuadrados en PNG (300 DPI)."""
    _configurar_estilo_apa()
    datos = df[[col_x, col_y]].dropna()
    x_vals = pd.to_numeric(datos[col_x], errors="coerce")
    y_vals = pd.to_numeric(datos[col_y], errors="coerce")

    fig, ax = plt.subplots(figsize=(7.5, 4.8))
    ax.scatter(x_vals, y_vals, color=PALETA_AZUL, alpha=0.75, edgecolors="white", s=55, label="Encuestados")

    x_linea = np.linspace(float(x_vals.min()), float(x_vals.max()), 100)
    y_linea = modelo["intercepto_a"] + modelo["pendiente_b"] * x_linea
    ax.plot(x_linea, y_linea, color=PALETA_ACENTO, linewidth=2.2, label=f"{modelo['ecuacion']}\nr = {modelo['pearson_r']:.4f}")

    ax.set_title(titulo, pad=12)
    ax.set_xlabel(etiqueta_x)
    ax.set_ylabel(etiqueta_y)
    if col_x == "anillo":
        ax.set_xticks(list(range(1, 11)))
        ax.set_xticklabels([str(i) for i in range(1, 10)] + ["10 (Fuera)"], rotation=15)
    ax.legend(loc="upper left", fontsize=9)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout()
    fig.savefig(ruta_salida, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return ruta_salida
