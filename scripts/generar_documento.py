"""
Genera el Documento Final del proyecto en formato APA 7 (.docx editable)
a partir de los datos reales calculados en output/tablas/, output/resumen_R.txt,
output/figuras/ y output/figuras_R/.

Uso:
    ./venv/bin/python scripts/generar_documento.py
"""

from pathlib import Path
import sys
import math
import pandas as pd
from scipy import stats
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

RUTA_BASE = Path(__file__).resolve().parent.parent
if str(RUTA_BASE) not in sys.path:
    sys.path.insert(0, str(RUTA_BASE))

from src.estadistica import (  # noqa: E402
    calcular_medidas_agrupadas,
    calcular_medidas_sin_agrupar,
    calcular_probabilidades_eventos,
    regresion_lineal_simple,
    tabla_frecuencias_cualitativa,
)

RUTA_CSV = RUTA_BASE / "data" / "encuesta_transporte_ficct.csv"
DIR_TABLAS = RUTA_BASE / "output" / "tablas"
DIR_FIGURAS = RUTA_BASE / "output" / "figuras"
DIR_FIGURAS_R = RUTA_BASE / "output" / "figuras_R"
RUTA_DOCX = RUTA_BASE / "docs" / "Informe_Final_Transporte_FICCT_APA7.docx"

URL_REPO = "https://github.com/Noxy-bit/proyecto-estadistica-ficct"
FUENTE_TEXTO = "DejaVu Serif"
COLOR_AZUL = RGBColor(0x1F, 0x3A, 0x52)
COLOR_GRIS = RGBColor(0x44, 0x44, 0x44)
COLOR_NEGRO = RGBColor(0x11, 0x11, 0x11)


# ==============================================================================
# UTILIDADES DE ESTILO APA 7 EN PYTHON-DOCX
# ==============================================================================

def _configurar_documento() -> Document:
    """Configura márgenes APA 7 (2.54 cm), tamaño Carta, tipografía y encabezado."""
    doc = Document()
    seccion = doc.sections[0]
    seccion.page_width = Inches(8.5)
    seccion.page_height = Inches(11.0)
    seccion.top_margin = Inches(1.0)
    seccion.bottom_margin = Inches(1.0)
    seccion.left_margin = Inches(1.0)
    seccion.right_margin = Inches(1.0)
    seccion.different_first_page_header_footer = True

    # Estilo normal APA 7
    estilo_normal = doc.styles["Normal"]
    estilo_normal.font.name = FUENTE_TEXTO
    estilo_normal.font.size = Pt(11)
    estilo_normal.font.color.rgb = COLOR_NEGRO
    estilo_normal.paragraph_format.line_spacing = 1.5
    estilo_normal.paragraph_format.space_after = Pt(6)
    estilo_normal.paragraph_format.space_before = Pt(0)

    # Número de página arriba a la derecha (páginas >= 2)
    header = seccion.header
    p_hdr = header.paragraphs[0]
    p_hdr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run_lbl = p_hdr.add_run("Transporte Estudiantil FICCT - UAGRM (MAT 202)   |   ")
    run_lbl.font.name = FUENTE_TEXTO
    run_lbl.font.size = Pt(9)
    run_lbl.font.color.rgb = COLOR_GRIS

    fld_simple = OxmlElement("w:fldSimple")
    fld_simple.set(qn("w:instr"), "PAGE")
    run_pg = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")
    rfonts = OxmlElement("w:rFonts")
    rfonts.set(qn("w:ascii"), FUENTE_TEXTO)
    rfonts.set(qn("w:hAnsi"), FUENTE_TEXTO)
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), "18")
    rpr.append(rfonts)
    rpr.append(sz)
    run_pg.append(rpr)
    fld_simple.append(run_pg)
    p_hdr._p.append(fld_simple)

    return doc


def _agregar_titulo_nivel_1(doc: Document, texto: str) -> None:
    """Título principal de capítulo estilo APA 7 (centrado y en negrita)."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(texto)
    r.bold = True
    r.font.name = FUENTE_TEXTO
    r.font.size = Pt(13)
    r.font.color.rgb = COLOR_AZUL


def _agregar_titulo_nivel_2(doc: Document, texto: str) -> None:
    """Subtítulo nivel 2 APA 7 (alineado a la izquierda y en negrita)."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(texto)
    r.bold = True
    r.font.name = FUENTE_TEXTO
    r.font.size = Pt(11.5)
    r.font.color.rgb = COLOR_AZUL


def _agregar_titulo_nivel_3(doc: Document, texto: str) -> None:
    """Subtítulo nivel 3 APA 7 (negrita y cursiva)."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(texto)
    r.bold = True
    r.italic = True
    r.font.name = FUENTE_TEXTO
    r.font.size = Pt(11)
    r.font.color.rgb = COLOR_NEGRO


def _agregar_parrafo(doc: Document, texto: str, negrita_prefijo: str | None = None,
                     justificado: bool = True, sangria_francesa: bool = False) -> None:
    """Agrega un párrafo con formato APA limpio."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY if justificado else WD_ALIGN_PARAGRAPH.LEFT
    if sangria_francesa:
        p.paragraph_format.left_indent = Inches(0.5)
        p.paragraph_format.first_line_indent = Inches(-0.5)
    if negrita_prefijo:
        r_pre = p.add_run(negrita_prefijo)
        r_pre.bold = True
        r_pre.font.name = FUENTE_TEXTO
        r_pre.font.size = Pt(11)
    r = p.add_run(texto)
    r.font.name = FUENTE_TEXTO
    r.font.size = Pt(11)


def _agregar_formula(doc: Document, formula: str, descripcion: str | None = None) -> None:
    """Agrega una fórmula centrada y destacada."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(formula)
    r.bold = True
    r.font.name = FUENTE_TEXTO
    r.font.size = Pt(10.5)
    r.font.color.rgb = COLOR_AZUL
    if descripcion:
        p_desc = doc.add_paragraph()
        p_desc.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_desc.paragraph_format.space_after = Pt(6)
        r_d = p_desc.add_run(descripcion)
        r_d.italic = True
        r_d.font.name = FUENTE_TEXTO
        r_d.font.size = Pt(9.5)
        r_d.font.color.rgb = COLOR_GRIS


def _agregar_viñeta(doc: Document, prefijo: str, texto: str) -> None:
    """Agrega un elemento de lista con viñeta limpia."""
    p = doc.add_paragraph(style="List Bullet")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(3)
    if prefijo:
        r_p = p.add_run(prefijo)
        r_p.bold = True
        r_p.font.name = FUENTE_TEXTO
        r_p.font.size = Pt(10.5)
    r = p.add_run(texto)
    r.font.name = FUENTE_TEXTO
    r.font.size = Pt(10.5)


def _estilizar_celda_borde(celda, top=None, bottom=None, left="none", right="none", shading=None) -> None:
    """Aplica bordes XML estilo APA 7 a una celda."""
    tc_pr = celda._tc.get_or_add_tcPr()
    tc_borders = OxmlElement("w:tcBorders")

    def _edge(tag, spec):
        el = OxmlElement(f"w:{tag}")
        if spec == "none" or spec is None:
            el.set(qn("w:val"), "none")
        else:
            sz, color = spec
            el.set(qn("w:val"), "single")
            el.set(qn("w:sz"), str(sz))
            el.set(qn("w:space"), "0")
            el.set(qn("w:color"), color)
        return el

    tc_borders.append(_edge("top", top))
    tc_borders.append(_edge("bottom", bottom))
    tc_borders.append(_edge("left", left))
    tc_borders.append(_edge("right", right))
    tc_pr.append(tc_borders)

    if shading:
        shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{shading}"/>')
        tc_pr.append(shd)


def _agregar_tabla_apa(
    doc: Document,
    numero: str,
    titulo: str,
    encabezados: list[str],
    filas: list[list[str]],
    nota: str | None = None,
    alinear_izq_cols: set[int] | None = None,
    tamano_fuente: float = 9.5,
) -> None:
    """Inserta una tabla con formato APA 7 (sin bordes verticales, líneas horizontales sobrias)."""
    p_num = doc.add_paragraph()
    p_num.paragraph_format.space_before = Pt(8)
    p_num.paragraph_format.space_after = Pt(1)
    p_num.paragraph_format.keep_with_next = True
    r_num = p_num.add_run(numero)
    r_num.bold = True
    r_num.font.name = FUENTE_TEXTO
    r_num.font.size = Pt(10.5)

    p_tit = doc.add_paragraph()
    p_tit.paragraph_format.space_after = Pt(4)
    p_tit.paragraph_format.keep_with_next = True
    r_tit = p_tit.add_run(titulo)
    r_tit.italic = True
    r_tit.font.name = FUENTE_TEXTO
    r_tit.font.size = Pt(10.5)

    n_cols = len(encabezados)
    n_filas = len(filas)
    tabla = doc.add_table(rows=n_filas + 1, cols=n_cols)
    tabla.alignment = WD_TABLE_ALIGNMENT.CENTER
    tabla.autofit = True

    alinear_izq = alinear_izq_cols if alinear_izq_cols is not None else {0}

    # Cabecera
    row_hdr = tabla.rows[0]
    tr_pr = row_hdr._tr.get_or_add_trPr()
    tr_pr.append(OxmlElement("w:tblHeader"))
    tr_pr.append(OxmlElement("w:cantSplit"))

    for j, col_txt in enumerate(encabezados):
        celda = row_hdr.cells[j]
        celda.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        _estilizar_celda_borde(celda, top=(12, "1F3A52"), bottom=(8, "1F3A52"), shading="F2F5F8")
        p = celda.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT if j in alinear_izq else WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.15
        r = p.add_run(str(col_txt))
        r.bold = True
        r.font.name = FUENTE_TEXTO
        r.font.size = Pt(tamano_fuente)
        r.font.color.rgb = COLOR_AZUL

    # Filas del cuerpo
    for i, fila in enumerate(filas):
        row = tabla.rows[i + 1]
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        es_ultima = i == n_filas - 1
        borde_inf = (12, "1F3A52") if es_ultima else (4, "E0E6ED")
        sombreado = "F9FBFD" if (i % 2 == 1 and not es_ultima) else None

        for j, valor in enumerate(fila):
            celda = row.cells[j]
            celda.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            _estilizar_celda_borde(celda, top="none", bottom=borde_inf, shading=sombreado)
            p = celda.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if j in alinear_izq else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.15
            r = p.add_run(str(valor))
            r.font.name = FUENTE_TEXTO
            r.font.size = Pt(tamano_fuente)
            if str(valor).startswith("Total") or str(valor).startswith("Σ"):
                r.bold = True

    if nota:
        p_nota = doc.add_paragraph()
        p_nota.paragraph_format.space_before = Pt(3)
        p_nota.paragraph_format.space_after = Pt(8)
        r_n1 = p_nota.add_run("Nota. ")
        r_n1.italic = True
        r_n1.font.name = FUENTE_TEXTO
        r_n1.font.size = Pt(9.5)
        r_n2 = p_nota.add_run(nota)
        r_n2.font.name = FUENTE_TEXTO
        r_n2.font.size = Pt(9.5)
        r_n2.font.color.rgb = COLOR_GRIS
    else:
        p_esp = doc.add_paragraph()
        p_esp.paragraph_format.space_after = Pt(4)


def _agregar_figura_apa(
    doc: Document,
    numero: str,
    titulo: str,
    ruta_imagen: Path,
    interpretacion: str,
    ancho_pulgadas: float = 5.6,
) -> None:
    """Inserta una figura con formato APA 7 e interpretación técnica debajo."""
    p_num = doc.add_paragraph()
    p_num.paragraph_format.space_before = Pt(8)
    p_num.paragraph_format.space_after = Pt(1)
    p_num.paragraph_format.keep_with_next = True
    r_num = p_num.add_run(numero)
    r_num.bold = True
    r_num.font.name = FUENTE_TEXTO
    r_num.font.size = Pt(10.5)

    p_tit = doc.add_paragraph()
    p_tit.paragraph_format.space_after = Pt(4)
    p_tit.paragraph_format.keep_with_next = True
    r_tit = p_tit.add_run(titulo)
    r_tit.italic = True
    r_tit.font.name = FUENTE_TEXTO
    r_tit.font.size = Pt(10.5)

    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_after = Pt(4)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(str(ruta_imagen), width=Inches(ancho_pulgadas))

    p_int = doc.add_paragraph()
    p_int.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_int.paragraph_format.space_after = Pt(8)
    r_lbl = p_int.add_run("Interpretación. ")
    r_lbl.italic = True
    r_lbl.bold = True
    r_lbl.font.name = FUENTE_TEXTO
    r_lbl.font.size = Pt(9.5)
    r_txt = p_int.add_run(interpretacion)
    r_txt.font.name = FUENTE_TEXTO
    r_txt.font.size = Pt(9.5)
    r_txt.font.color.rgb = COLOR_GRIS


# ==============================================================================
# SECCIONES DEL INFORME
# ==============================================================================

def _construir_caratula(doc: Document) -> None:
    """Construye la carátula exacta solicitada para el informe."""
    lineas_inst = [
        ("UNIVERSIDAD AUTÓNOMA GABRIEL RENÉ MORENO", 14, True, COLOR_AZUL),
        ("FACULTAD DE INGENIERÍA EN CIENCIAS DE LA COMPUTACIÓN Y TELECOMUNICACIONES (FICCT)", 11.5, True, COLOR_AZUL),
    ]
    for texto, tam, negrita, color in lineas_inst:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(4)
        r = p.add_run(texto)
        r.bold = negrita
        r.font.name = FUENTE_TEXTO
        r.font.size = Pt(tam)
        r.font.color.rgb = color

    p_esp = doc.add_paragraph()
    p_esp.paragraph_format.space_before = Pt(30)

    p_mat = doc.add_paragraph()
    p_mat.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_mat.paragraph_format.space_after = Pt(14)
    r_mat = p_mat.add_run("PROBABILIDAD Y ESTADÍSTICA I (MAT 202)")
    r_mat.bold = True
    r_mat.font.name = FUENTE_TEXTO
    r_mat.font.size = Pt(12.5)
    r_mat.font.color.rgb = COLOR_GRIS

    p_tit = doc.add_paragraph()
    p_tit.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_tit.paragraph_format.space_before = Pt(8)
    p_tit.paragraph_format.space_after = Pt(24)
    p_tit.paragraph_format.line_spacing = 1.35
    r_tit = p_tit.add_run(
        "Análisis Estadístico y Probabilístico del Tiempo de Traslado, "
        "Gasto Semanal y Satisfacción en el Transporte de los Estudiantes de la FICCT - UAGRM"
    )
    r_tit.bold = True
    r_tit.font.name = FUENTE_TEXTO
    r_tit.font.size = Pt(15)
    r_tit.font.color.rgb = COLOR_AZUL

    detalles = [
        ("Carreras: ", "Ingeniería Informática / Ingeniería en Sistemas"),
        ("Docente: ", "Ing. Diego Antequera Virhuez"),
    ]
    for pref, val in detalles:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(6)
        r1 = p.add_run(pref)
        r1.bold = True
        r1.font.name = FUENTE_TEXTO
        r1.font.size = Pt(11.5)
        r2 = p.add_run(val)
        r2.font.name = FUENTE_TEXTO
        r2.font.size = Pt(11.5)

    p_int_tit = doc.add_paragraph()
    p_int_tit.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_int_tit.paragraph_format.space_before = Pt(22)
    p_int_tit.paragraph_format.space_after = Pt(8)
    r_it = p_int_tit.add_run("Integrantes:")
    r_it.bold = True
    r_it.font.name = FUENTE_TEXTO
    r_it.font.size = Pt(11.5)

    integrantes = [
        "1. Saul Pedrazas Yepez — Reg. 226017885",
        "2. Oscar Alejandro Nava Orihuela — Reg. 226037215",
        "3. Matías Cesar Montaño Salamanca — Reg. 226037150",
        "4. Fabricio Lupati Azurduy — Reg. 226111652",
    ]
    for item in integrantes:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(4)
        r = p.add_run(item)
        r.font.name = FUENTE_TEXTO
        r.font.size = Pt(11)

    p_pie = doc.add_paragraph()
    p_pie.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_pie.paragraph_format.space_before = Pt(48)
    r_pie = p_pie.add_run("Santa Cruz de la Sierra, Bolivia — Diciembre de 2026")
    r_pie.bold = True
    r_pie.font.name = FUENTE_TEXTO
    r_pie.font.size = Pt(11)
    r_pie.font.color.rgb = COLOR_GRIS

    doc.add_page_break()


def _construir_indice(doc: Document) -> None:
    """Construye un índice estructurado de contenidos, tablas y figuras."""
    _agregar_titulo_nivel_1(doc, "Índice General")

    entradas = [
        ("I.", "Introducción", "Antecedentes, problema, objeto de estudio, muestra (n = 54) y clasificación de variables"),
        ("II.", "Objetivos", "Objetivo general y objetivos específicos del estudio"),
        ("III.", "Fundamentos Teóricos", "Fórmulas de tabulación, descriptiva, probabilidad, regresión e inferencia"),
        ("IV.", "Análisis Descriptivo y Tabulación de Datos", "Depuración, atípicos, tablas de frecuencia, medidas y gráficos"),
        ("V.", "Estadística Bidimensional, Correlación y Regresión Lineal", "Tablas de contingencia, Bayes, mínimos cuadrados y pronósticos"),
        ("VI.", "Modelos de Probabilidad e Inferencia", "Binomial, Poisson, Normal (Shapiro-Wilk), IC 95% y tamaño de muestra"),
        ("VII.", "Conclusiones y Recomendaciones", "Síntesis de hallazgos y propuestas prácticas"),
        ("VIII.", "Bibliografía", "Referencias bibliográficas en formato APA 7"),
        ("Anexo A.", "Instrumento de Encuesta", "Cuestionario completo de 11 preguntas aplicado a los estudiantes"),
        ("Anexo B.", "Repositorio, Script en R y App Interactiva", "Enlace oficial, resumen de R, figuras R y aplicación en Streamlit"),
    ]
    _agregar_tabla_apa(
        doc,
        numero="Estructura del Documento",
        titulo="Contenido capitular del informe final",
        encabezados=["Sección", "Título", "Contenido principal"],
        filas=[[s, t, d] for s, t, d in entradas],
        alinear_izq_cols={0, 1, 2},
        tamano_fuente=9.5,
    )
    doc.add_page_break()


def main() -> None:
    df = pd.read_csv(RUTA_CSV)
    n = len(df)

    # Leemos tablas reales ya generadas en output/tablas/
    t_medio = pd.read_csv(DIR_TABLAS / "tabla_01_frecuencias_medio_transporte.csv")
    t_anillo = pd.read_csv(DIR_TABLAS / "tabla_02_frecuencias_anillo.csv")
    t_sat = pd.read_csv(DIR_TABLAS / "tabla_03_frecuencias_satisfaccion.csv")
    t_traf = pd.read_csv(DIR_TABLAS / "tabla_04_frecuencias_trafico.csv")
    t_tiempo_st = pd.read_csv(DIR_TABLAS / "tabla_05_frecuencias_tiempo_sturges.csv")
    t_gasto_st = pd.read_csv(DIR_TABLAS / "tabla_06_frecuencias_gasto_sturges.csv")
    t_desc_sin = pd.read_csv(DIR_TABLAS / "tabla_07_resumen_descriptivo_sin_agrupar.csv")
    t_desc_agr = pd.read_csv(DIR_TABLAS / "tabla_08_resumen_descriptivo_agrupado.csv")
    t_cruce_medio = pd.read_csv(DIR_TABLAS / "tabla_09_contingencia_medio_vs_tarde.csv")
    t_cruce_traf = pd.read_csv(DIR_TABLAS / "tabla_10_contingencia_trafico_vs_tarde.csv")

    # Cálculos exactos auxiliares / inferenciales consistentes con output/resumen_R.txt
    prob_micro = calcular_probabilidades_eventos(df, "medio_transporte", "Micro/bus", "llego_tarde", "Sí")
    df_traf = df.copy()
    df_traf["trafico_grupo"] = df_traf["trafico"].map(
        lambda v: "Alto / Muy alto (3-4)" if v in [3, 4] else "Normal (2)"
    )
    prob_traf = calcular_probabilidades_eventos(df_traf, "trafico_grupo", "Alto / Muy alto (3-4)", "llego_tarde", "Sí")
    modelo_reg = regresion_lineal_simple(df["anillo"], df["tiempo_ida_min"])

    x_vals = df["anillo"].to_numpy(dtype=float)
    y_vals = df["tiempo_ida_min"].to_numpy(dtype=float)
    x_bar = float(x_vals.mean())
    y_bar = float(y_vals.mean())
    sum_prod = float(((x_vals - x_bar) * (y_vals - y_bar)).sum())
    sum_dx2 = float(((x_vals - x_bar) ** 2).sum())
    sum_dy2 = float(((y_vals - y_bar) ** 2).sum())

    # Inferencia exacta (verificada contra output/resumen_R.txt)
    p_tarde = float((df["llego_tarde"] == "Sí").mean())
    p_trufi = float((df["medio_transporte"] == "Trufi").mean())
    p_micro = float((df["medio_transporte"] == "Micro/bus").mean())
    lambda_trufi = 40.0 * p_trufi

    media_t = float(df["tiempo_ida_min"].mean())
    sd_t = float(df["tiempo_ida_min"].std(ddof=1))
    shapiro_w, shapiro_p = stats.shapiro(df["tiempo_ida_min"])

    gasto_sin_atipicos = df.loc[~df["gasto_semanal_bs"].isin([120, 200]), "gasto_semanal_bs"]
    ic_tiempo = stats.t.interval(0.95, df=n - 1, loc=media_t, scale=sd_t / math.sqrt(n))
    ic_gasto_comp = stats.t.interval(
        0.95, df=n - 1, loc=float(df["gasto_semanal_bs"].mean()),
        scale=float(df["gasto_semanal_bs"].std(ddof=1)) / math.sqrt(n)
    )
    ic_gasto_sin = stats.t.interval(
        0.95, df=len(gasto_sin_atipicos) - 1, loc=float(gasto_sin_atipicos.mean()),
        scale=float(gasto_sin_atipicos.std(ddof=1)) / math.sqrt(len(gasto_sin_atipicos))
    )
    z_95 = float(stats.norm.ppf(0.975))
    ee_tarde = math.sqrt(p_tarde * (1.0 - p_tarde) / n)
    ic_p_tarde = (p_tarde - z_95 * ee_tarde, p_tarde + z_95 * ee_tarde)
    ee_micro = math.sqrt(p_micro * (1.0 - p_micro) / n)
    ic_p_micro = (p_micro - z_95 * ee_micro, p_micro + z_95 * ee_micro)

    n_media_t = math.ceil((z_95 * sd_t / 4.0) ** 2)
    n_prop_cons = math.ceil((z_95 ** 2 * 0.5 * 0.5) / (0.05 ** 2))
    n_prop_pil = math.ceil((z_95 ** 2 * p_tarde * (1.0 - p_tarde)) / (0.05 ** 2))

    # ==========================================================================
    # CREACIÓN DEL DOCUMENTO
    # ==========================================================================
    doc = _configurar_documento()
    _construir_caratula(doc)
    _construir_indice(doc)

    # --------------------------------------------------------------------------
    # I. INTRODUCCIÓN
    # --------------------------------------------------------------------------
    _agregar_titulo_nivel_1(doc, "I. Introducción")

    _agregar_titulo_nivel_2(doc, "1.1 Antecedentes")
    _agregar_parrafo(
        doc,
        "El desplazamiento diario hacia las instalaciones universitarias representa una variable determinante en el "
        "rendimiento académico, la puntualidad y la economía personal de los estudiantes en Santa Cruz de la Sierra. "
        "Debido a la estructura urbana concéntrica en anillos de la ciudad y a la alta dependencia del transporte público "
        "colectivo (principalmente líneas de micro/bus y trufis), quienes cursamos carreras tecnológicas en la "
        "Universidad Autónoma Gabriel René Moreno (UAGRM) enfrentamos tiempos de traslado variables y congestión "
        "vehicular frecuente en horas pico."
    )

    _agregar_titulo_nivel_2(doc, "1.2 Planteamiento del problema y justificación")
    _agregar_parrafo(
        doc,
        "Aunque la problemática del transporte estudiantil es percibida cotidianamente en las aulas, muchas veces "
        "carecemos de evidencia cuantitativa ordenada que mida con rigor cuánto tiempo invierten los estudiantes en su "
        "traslado, cuánto gastan por semana, qué grado de satisfacción reportan y en qué medida la distancia geográfica "
        "o el nivel de tráfico explican los retrasos académicos. Con este estudio aplicamos de forma integral las "
        "herramientas de Probabilidad y Estadística I (MAT 202) sobre una muestra real de la facultad para transformar "
        "percepciones cotidianas en indicadores verificables."
    )

    _agregar_titulo_nivel_2(doc, "1.3 Organización objeto de estudio")
    _agregar_parrafo(
        doc,
        "Nuestra investigación se enmarca en la Facultad de Ingeniería en Ciencias de la Computación y "
        "Telecomunicaciones (FICCT) de la UAGRM, ubicada en la ciudad de Santa Cruz de la Sierra, Bolivia, "
        "considerando específicamente a estudiantes de las carreras de Ingeniería Informática e Ingeniería en Sistemas."
    )

    _agregar_titulo_nivel_2(doc, "1.4 Población, muestra, unidad de análisis y metodología reproducible")
    _agregar_viñeta(doc, "Población objetivo: ", "Estudiantes regulares de la FICCT - UAGRM que se trasladan presencialmente al campus universitario.")
    _agregar_viñeta(doc, "Muestra recolectada: ", f"n = {n} estudiantes encuestados mediante cuestionario estructurado (38 de género masculino y 16 de género femenino).")
    _agregar_viñeta(doc, "Unidad de análisis: ", "Cada estudiante universitario de la FICCT encuestado durante el período de estudio.")
    _agregar_parrafo(
        doc,
        "Para garantizar transparencia y reproducibilidad total en el cálculo, realizamos el procesamiento completo "
        "con nuestros scripts propios desarrollados en R (scripts/analisis.R) y en Python junto con una aplicación "
        "web interactiva en Streamlit (app.py). Todo el código fuente, el conjunto de datos y las salidas generadas "
        f"se encuentran disponibles en nuestro repositorio público oficial: {URL_REPO}."
    )

    _agregar_titulo_nivel_2(doc, "1.5 Clasificación de variables")
    _agregar_parrafo(
        doc,
        "El instrumento aplicado recogió 11 variables de análisis (además del identificador de registro). En la Tabla 1 "
        "presentamos la clasificación estadística de cada una según su naturaleza y escala de medición."
    )

    vars_filas = [
        ["1", "genero", "Cualitativa nominal", "Masculino, Femenino"],
        ["2", "edad", "Cuantitativa discreta (razón)", "Enteros de 17 a 27 años"],
        ["3", "anillo", "Cuantitativa discreta / ordinal", "1 al 9 (anillo) y 10 (Fuera de los anillos)"],
        ["4", "ocupacion", "Cualitativa nominal", "Estudiante, Independiente, Dependiente"],
        ["5", "medio_transporte", "Cualitativa nominal", "Micro/bus, Trufi, Moto propia"],
        ["6", "dias_semana", "Cuantitativa discreta (razón)", "5, 6 o 7 días por semana"],
        ["7", "tiempo_ida_min", "Cuantitativa continua (razón)", "Minutos por trayecto de ida (20 a 90 min)"],
        ["8", "gasto_semanal_bs", "Cuantitativa continua (razón)", "Bolivianos por semana (10 a 200 Bs)"],
        ["9", "satisfaccion", "Cualitativa ordinal", "Escala Likert de 1 (Nada) a 5 (Muy satisfecho)"],
        ["10", "trafico", "Cualitativa ordinal", "Escala de 1 (Bajo) a 4 (Muy alto)"],
        ["11", "llego_tarde", "Cualitativa nominal dicotómica", "Sí, No"],
    ]
    _agregar_tabla_apa(
        doc,
        numero="Tabla 1",
        titulo="Clasificación estadística de las 11 variables analizadas en la encuesta",
        encabezados=["N.º", "Variable", "Tipo y escala de medición", "Valores observados / dominio"],
        filas=vars_filas,
        alinear_izq_cols={1, 2, 3},
        tamano_fuente=9.0,
    )

    # --------------------------------------------------------------------------
    # II. OBJETIVOS
    # --------------------------------------------------------------------------
    _agregar_titulo_nivel_1(doc, "II. Objetivos")

    _agregar_titulo_nivel_2(doc, "2.1 Objetivo general")
    _agregar_parrafo(
        doc,
        "Analizar mediante métodos estadísticos descriptivos, probabilísticos e inferenciales el tiempo de traslado, "
        "el gasto semanal y el nivel de satisfacción en el transporte de los estudiantes de la FICCT - UAGRM a partir "
        "de una muestra de n = 54 encuestados."
    )

    _agregar_titulo_nivel_2(doc, "2.2 Objetivos específicos")
    _agregar_viñeta(doc, "Tabulación y organización: ", "Construir tablas de frecuencias cualitativas y tablas de intervalos agrupados mediante la Regla de Sturges para resumir las 11 variables del estudio.")
    _agregar_viñeta(doc, "Descripción univariante y atípicos: ", "Calcular medidas de tendencia central, posición (cuartiles y decil 9), dispersión y forma (As₂ de Pearson), demostrando el efecto de valores atípicos reales en el gasto semanal.")
    _agregar_viñeta(doc, "Análisis bidimensional y probabilidad: ", "Evaluar tablas de contingencia, probabilidades condicionales, independencia estadística y Teorema de Bayes entre el medio de transporte, el tráfico y la puntualidad.")
    _agregar_viñeta(doc, "Correlación y regresión lineal: ", "Medir la relación entre el anillo de residencia y el tiempo de viaje de ida mediante covarianza, coeficiente de Pearson y recta de mínimos cuadrados.")
    _agregar_viñeta(doc, "Modelos de probabilidad e inferencia: ", "Aplicar distribuciones Binomial, Poisson y Normal (validada con Shapiro-Wilk), construir intervalos de confianza al 95% y determinar tamaños de muestra óptimos.")

    # --------------------------------------------------------------------------
    # III. FUNDAMENTOS TEÓRICOS
    # --------------------------------------------------------------------------
    _agregar_titulo_nivel_1(doc, "III. Fundamentos Teóricos")

    _agregar_parrafo(
        doc,
        "La estadística descriptiva nos permite organizar, tabular y resumir las características observables de una "
        "muestra mediante indicadores numéricos y gráficos, mientras que la estadística inferencial nos brinda herramientas "
        "para generalizar conclusiones hacia la población mediante modelos probabilísticos e intervalos de confianza "
        "(Walpole et al., 2012; Anderson et al., 2019)."
    )

    _agregar_titulo_nivel_2(doc, "3.1 Tabulación con Regla de Sturges")
    _agregar_parrafo(
        doc,
        "Para variables cuantitativas continuas o con amplio rango, determinamos el número óptimo de intervalos k "
        "mediante la Regla de Sturges y definimos la amplitud C cubriendo el rango R = x_max − x_min:"
    )
    _agregar_formula(doc, "k = 1 + 3.322 · log₁₀(n)       |       C = ⌈ R / k ⌉       |       PMᵢ = (Lᵢ + Lₛ) / 2")

    _agregar_titulo_nivel_2(doc, "3.2 Tendencia central, posición, dispersión y forma")
    _agregar_parrafo(
        doc,
        "Complementamos la media aritmética (x̄), la mediana (Md) y la moda (Mo) con medidas de posición no central "
        "para datos agrupados (cuartiles Q₁, Q₂, Q₃ y decil D₉), dispersión muestral con denominador n − 1 y el "
        "Segundo Coeficiente de Asimetría de Pearson (As₂):"
    )
    _agregar_formula(
        doc,
        "Qₖ = Lᵢ + [ (k·n/4 − Fᵢ₋₁) / fᵢ ] · C       |       S² = Σ(xᵢ − x̄)² / (n − 1)       |       CV = (S / x̄) · 100%",
        "Criterio de CV: < 20% baja dispersión (homogéneo); 20%–40% moderada; > 40% alta dispersión (heterogéneo).",
    )
    _agregar_formula(
        doc,
        "As₂ = 3 · (x̄ − Md) / S",
        "As₂ > 0 indica sesgo positivo (cola derecha); As₂ < 0 sesgo negativo; As₂ ≈ 0 distribución simétrica.",
    )

    _agregar_titulo_nivel_2(doc, "3.3 Probabilidad bidimensional, Bayes, correlación y regresión")
    _agregar_parrafo(
        doc,
        "A partir de tablas de contingencia verificamos la regla de la adición, las probabilidades condicionales, "
        "el Teorema de Bayes y la condición de independencia P(A ∩ B) = P(A)·P(B). Para dos variables cuantitativas "
        "estimamos la covarianza muestral (Sₓᵧ), el coeficiente de correlación lineal de Pearson (r) y la recta de "
        "regresión por Mínimos Cuadrados Ordinarios:"
    )
    _agregar_formula(
        doc,
        "P(A|B) = [ P(B|A) · P(A) ] / P(B)       |       r = Sₓᵧ / (Sₓ · Sᵧ)",
    )
    _agregar_formula(
        doc,
        "b = Σ(xᵢ − x̄)(yᵢ − ȳ) / Σ(xᵢ − x̄)²       |       a = ȳ − b·x̄       |       Ŷ = a + b·X",
    )

    _agregar_titulo_nivel_2(doc, "3.4 Modelos probabilísticos e inferencia")
    _agregar_parrafo(
        doc,
        "Para modelar fenómenos discretos empleamos las distribuciones Binomial B(n, p) y de Poisson P(λ = n·p); para "
        "variables continuas contrastamos la normalidad mediante la prueba de Shapiro-Wilk (H₀: los datos provienen de "
        "una distribución normal) y construimos intervalos de confianza al 95% con t-Student para medias y Z normal para "
        "proporciones, además del cálculo del tamaño de muestra n (Devore, 2016)."
    )

    # --------------------------------------------------------------------------
    # IV. ANÁLISIS DESCRIPTIVO Y TABULACIÓN DE DATOS
    # --------------------------------------------------------------------------
    _agregar_titulo_nivel_1(doc, "IV. Análisis Descriptivo y Tabulación de Datos")

    _agregar_titulo_nivel_2(doc, "4.1 Depuración de datos y tratamiento de valores atípicos")
    _agregar_parrafo(
        doc,
        "Verificamos la integridad completa de los 54 registros sin datos faltantes ni errores de codificación. "
        "En la variable gasto semanal en transporte identificamos exactamente dos valores atípicos reales: 120 Bs y "
        "200 Bs semanales (correspondientes a estudiantes que asumen costos particulares de movilidad/combustible). "
        "Mantuvimos ambos casos en la muestra oficial y realizamos un análisis paralelo excluyéndolos (n = 52) para "
        "demostrar cuantitativamente cómo distorsionan la media y la desviación estándar frente a la estabilidad de la mediana."
    )

    _agregar_titulo_nivel_2(doc, "4.2 Tablas de frecuencia cualitativas y agrupadas")
    _agregar_parrafo(
        doc,
        "En la muestra total de n = 54 estudiantes, el 70.37% (38) son de género masculino y el 29.63% (16) femenino; "
        "el 81.48% (44) se dedica exclusivamente al estudio, el 12.96% (7) combina estudios con trabajo independiente y "
        "el 5.56% (3) tiene trabajo dependiente. Respecto a la frecuencia de asistencia, 33 estudiantes (61.11%) asisten "
        "5 días por semana, 16 (29.63%) asisten 6 días y 5 (9.26%) asisten los 7 días. Asimismo, 42 estudiantes (77.78%) "
        "declararon haber llegado tarde alguna vez por culpa del transporte frente a 12 (22.22%) que no."
    )

    # Tabla 2: Medio de transporte
    _agregar_tabla_apa(
        doc,
        numero="Tabla 2",
        titulo="Distribución de frecuencias del medio de transporte principal (n = 54)",
        encabezados=["Medio de transporte", "f", "fr", "%", "F", "F%"],
        filas=[[r["Categoría"], int(r["f"]), f"{r['fr']:.4f}", f"{r['%']:.2f}%", int(r["F"]), f"{r['F%']:.2f}%"]
               for _, r in t_medio.iterrows()],
    )

    # Tabla 3: Anillo de residencia
    _agregar_tabla_apa(
        doc,
        numero="Tabla 3",
        titulo="Distribución de frecuencias por anillo de residencia (n = 54)",
        encabezados=["Anillo de residencia", "f", "fr", "%", "F", "F%"],
        filas=[[r["Categoría"], int(r["f"]), f"{r['fr']:.4f}", f"{r['%']:.2f}%", int(r["F"]), f"{r['F%']:.2f}%"]
               for _, r in t_anillo.iterrows()],
        nota="Los anillos 4, 5 y la zona fuera de los anillos (10) concentran al 70.36% de los estudiantes encuestados.",
    )

    # Tabla 4: Satisfacción y Tráfico combinados o individuales
    _agregar_tabla_apa(
        doc,
        numero="Tabla 4",
        titulo="Distribución de frecuencias del nivel de satisfacción con el transporte (n = 54)",
        encabezados=["Nivel de satisfacción", "f", "fr", "%", "F", "F%"],
        filas=[[r["Categoría"], int(r["f"]), f"{r['fr']:.4f}", f"{r['%']:.2f}%", int(r["F"]), f"{r['F%']:.2f}%"]
               for _, r in t_sat.iterrows()],
        nota="Ningún estudiante reportó estar 'Muy satisfecho' (nivel 5). El 88.89% se ubica entre Nada y Poco satisfecho.",
    )

    _agregar_tabla_apa(
        doc,
        numero="Tabla 5",
        titulo="Distribución de frecuencias de la percepción del tráfico vehicular (n = 54)",
        encabezados=["Nivel de tráfico", "f", "fr", "%", "F", "F%"],
        filas=[[r["Categoría"], int(r["f"]), f"{r['fr']:.4f}", f"{r['%']:.2f}%", int(r["F"]), f"{r['F%']:.2f}%"]
               for _, r in t_traf.iterrows()],
        nota="El 85.19% de la muestra (46 estudiantes) percibe un tráfico Alto o Muy alto.",
    )

    # Tablas Sturges: Tiempo y Gasto
    _agregar_parrafo(
        doc,
        "Aplicando la Regla de Sturges para n = 54 obtenemos k = 1 + 3.322 · log₁₀(54) = 6.755 ≈ 7 intervalos de clase. "
        "Para el tiempo de traslado (rango R = 70 min) resulta una amplitud exacta C = 10 min; para el gasto semanal "
        "(rango R = 190 Bs) resulta una amplitud redondeada C = 28 Bs."
    )

    _agregar_tabla_apa(
        doc,
        numero="Tabla 6",
        titulo="Tabla de frecuencias agrupadas para el tiempo de traslado de ida (Regla de Sturges, k = 7, C = 10)",
        encabezados=["Intervalo (min)", "Lᵢ", "Lₛ", "PMᵢ", "fᵢ", "Fᵢ", "hᵢ", "Hᵢ", "%", "F%"],
        filas=[[r["Intervalo"], f"{r['Li']:g}", f"{r['Ls']:g}", f"{r['PM']:g}",
                int(r["fi"]), int(r["Fi"]), f"{r['hi']:.4f}", f"{r['Hi']:.4f}",
                f"{r['%']:.2f}%", f"{r['F%']:.2f}%"]
               for _, r in t_tiempo_st.iterrows()],
    )

    _agregar_tabla_apa(
        doc,
        numero="Tabla 7",
        titulo="Tabla de frecuencias agrupadas para el gasto semanal en transporte (Regla de Sturges, k = 7, C = 28)",
        encabezados=["Intervalo (Bs)", "Lᵢ", "Lₛ", "PMᵢ", "fᵢ", "Fᵢ", "hᵢ", "Hᵢ", "%", "F%"],
        filas=[[r["Intervalo"], f"{r['Li']:g}", f"{r['Ls']:g}", f"{r['PM']:g}",
                int(r["fi"]), int(r["Fi"]), f"{r['hi']:.4f}", f"{r['Hi']:.4f}",
                f"{r['%']:.2f}%", f"{r['F%']:.2f}%"]
               for _, r in t_gasto_st.iterrows()],
        nota="El 88.89% de los encuestados (48 estudiantes) se concentra en el primer intervalo [10 - 38) Bs.",
    )

    _agregar_titulo_nivel_2(doc, "4.3 Medidas descriptivas: comparación sin agrupar vs. agrupados")
    _agregar_parrafo(
        doc,
        "En las Tablas 8 y 9 resumimos las medidas de tendencia central, posición, dispersión y asimetría de Pearson "
        "calculadas tanto sobre los datos originales (sin agrupar) como sobre los intervalos de Sturges."
    )

    _agregar_tabla_apa(
        doc,
        numero="Tabla 8",
        titulo="Resumen de medidas descriptivas calculadas sin agrupar",
        encabezados=["Variable", "n", "Media", "Md", "Mo", "Q₁", "Q₃", "D₉", "S²", "S", "CV (%)", "As₂"],
        filas=[[r["Variable"], int(r["n"]), f"{r['Media']:.2f}", f"{r['Mediana']:.1f}", str(r["Moda"]),
                f"{r['Q1']:.1f}", f"{r['Q3']:.1f}", f"{r['D9']:.1f}", f"{r['Varianza_S2']:.2f}",
                f"{r['Desv_Est_S']:.2f}", f"{r['CV_%']:.2f}", f"{r['As2_Pearson']:.3f}"]
               for _, r in t_desc_sin.iterrows()],
        nota="La exclusión de los 2 atípicos de gasto reduce la media de 25.78 a 20.62 Bs y el CV de 115.38% a 53.77%, mientras la mediana permanece en 18.0 Bs.",
        tamano_fuente=8.0,
    )

    _agregar_tabla_apa(
        doc,
        numero="Tabla 9",
        titulo="Resumen de medidas descriptivas calculadas con datos agrupados (Sturges)",
        encabezados=["Variable", "n", "Media", "Md (Q₂)", "Mo", "Q₁", "Q₃", "D₉", "S²", "S", "CV (%)", "As₂"],
        filas=[[r["Variable"], int(r["n"]), f"{r['Media_agrupada']:.2f}", f"{r['Mediana_agrupada']:.2f}",
                f"{r['Moda_agrupada']:.2f}", f"{r['Q1_agrupado']:.2f}", f"{r['Q3_agrupado']:.2f}",
                f"{r['D9_agrupado']:.2f}", f"{r['Varianza_S2_agrupada']:.2f}",
                f"{r['Desv_Est_S_agrupada']:.2f}", f"{r['CV_%_agrupado']:.2f}", f"{r['As2_agrupado']:.3f}"]
               for _, r in t_desc_agr.iterrows()],
        tamano_fuente=8.0,
    )

    _agregar_titulo_nivel_2(doc, "4.4 Representación gráfica e interpretación")
    _agregar_figura_apa(
        doc,
        numero="Figura 1",
        titulo="Distribución del medio de transporte principal utilizado por los encuestados (n = 54)",
        ruta_imagen=DIR_FIGURAS / "fig_01_medio_transporte.png",
        interpretacion=(
            "El micro/bus domina ampliamente con 48 estudiantes (88.9%), seguido del trufi con 5 (9.3%) y "
            "únicamente 1 estudiante con motocicleta propia (1.9%)."
        ),
    )
    _agregar_figura_apa(
        doc,
        numero="Figura 2",
        titulo="Distribución de los estudiantes según su anillo de residencia (n = 54)",
        ruta_imagen=DIR_FIGURAS / "fig_02_anillo_residencia.png",
        interpretacion=(
            "Se observa una fuerte concentración en el 4.º anillo (13), 5.º anillo (13) y fuera de los anillos (12), "
            "lo que evidencia que más de dos tercios residen en zonas intermedias o periféricas."
        ),
    )
    _agregar_figura_apa(
        doc,
        numero="Figura 3",
        titulo="Nivel de satisfacción con el transporte público estudiantil (n = 54)",
        ruta_imagen=DIR_FIGURAS / "fig_03_satisfaccion_transporte.png",
        interpretacion=(
            "La categoría predominante es 'Poco satisfecho' (32 estudiantes, 59.3%), seguida de 'Muy poco' (13, 24.1%). "
            "Solo 6 estudiantes (11.1%) manifestaron estar satisfechos."
        ),
    )
    _agregar_figura_apa(
        doc,
        numero="Figura 4",
        titulo="Histograma del tiempo de traslado de ida agrupado por Regla de Sturges (n = 54)",
        ruta_imagen=DIR_FIGURAS / "fig_04_histograma_tiempo_ida.png",
        interpretacion=(
            "Los intervalos modales se ubican entre 40 y 70 minutos (33 estudiantes en total). La media sin agrupar es "
            "50.70 min, la mediana 50.0 min y la desviación estándar 16.25 min (CV = 32.05%, dispersión moderada)."
        ),
    )
    _agregar_figura_apa(
        doc,
        numero="Figura 5",
        titulo="Comparación del gasto semanal con y sin valores atípicos (120 y 200 Bs)",
        ruta_imagen=DIR_FIGURAS / "fig_05_boxplot_gasto_atipicos.png",
        interpretacion=(
            "La presencia de dos valores atípicos reales (120 y 200 Bs) eleva la media de 20.62 Bs a 25.78 Bs y dispara "
            "la asimetría positiva (As₂ = 0.785), mientras la mediana permanece inalterada en 18.0 Bs."
        ),
    )

    # --------------------------------------------------------------------------
    # V. ESTADÍSTICA BIDIMENSIONAL, CORRELACIÓN Y REGRESIÓN LINEAL
    # --------------------------------------------------------------------------
    _agregar_titulo_nivel_1(doc, "V. Estadística Bidimensional, Correlación y Regresión Lineal")

    _agregar_titulo_nivel_2(doc, "5.1 Tablas de contingencia, probabilidades y Teorema de Bayes")
    _agregar_parrafo(
        doc,
        "Analizamos de forma conjunta la relación entre el medio de transporte y las llegadas tarde (Tabla 10), "
        "así como entre la percepción del tráfico y las llegadas tarde (Tabla 11)."
    )

    _agregar_tabla_apa(
        doc,
        numero="Tabla 10",
        titulo="Tabla de contingencia: Medio de transporte vs. ¿Llegó tarde?",
        encabezados=["Medio de transporte", "No", "Sí", "Total"],
        filas=[[r["medio_transporte"], int(r["No"]), int(r["Sí"]), int(r["Total"])]
               for _, r in t_cruce_medio.iterrows()],
    )

    _agregar_tabla_apa(
        doc,
        numero="Tabla 11",
        titulo="Tabla de contingencia: Percepción del tráfico vs. ¿Llegó tarde?",
        encabezados=["Percepción del tráfico", "No", "Sí", "Total"],
        filas=[[r["trafico_grupo"], int(r["No"]), int(r["Sí"]), int(r["Total"])]
               for _, r in t_cruce_traf.iterrows()],
    )

    filas_prob = [
        [
            "A: Usa Micro/bus | B: Llegó tarde (Sí)",
            f"{prob_micro['p_a']:.4f} (48/54)",
            f"{prob_micro['p_b']:.4f} (42/54)",
            f"{prob_micro['p_inter']:.4f} (38/54)",
            f"{prob_micro['p_union']:.4f} (52/54)",
            f"{prob_micro['p_a_dado_b']:.4f} (38/42)",
            f"{prob_micro['p_b_dado_a']:.4f} (38/48)",
            f"{prob_micro['diferencia_independencia']:.4f}",
        ],
        [
            "A: Tráfico Alto/Muy alto | B: Llegó tarde (Sí)",
            f"{prob_traf['p_a']:.4f} (46/54)",
            f"{prob_traf['p_b']:.4f} (42/54)",
            f"{prob_traf['p_inter']:.4f} (37/54)",
            f"{prob_traf['p_union']:.4f} (51/54)",
            f"{prob_traf['p_a_dado_b']:.4f} (37/42)",
            f"{prob_traf['p_b_dado_a']:.4f} (37/46)",
            f"{prob_traf['diferencia_independencia']:.4f}",
        ],
    ]
    _agregar_tabla_apa(
        doc,
        numero="Tabla 12",
        titulo="Resumen de probabilidades simples, conjuntas, condicionales y prueba de independencia",
        encabezados=["Cruce analizado", "P(A)", "P(B)", "P(A∩B)", "P(A∪B)", "P(A|B)", "P(B|A)", "|P(A∩B)−P(A)P(B)|"],
        filas=filas_prob,
        nota=(
            "En ambos casos comprobamos el Teorema de Bayes: P(A|B) = [P(B|A)·P(A)] / P(B) coincide exactamente "
            "con 0.9048 (Micro/bus) y 0.8810 (Tráfico Alto/Muy alto). Para Micro/bus vs. tardanza la diferencia respecto "
            "al producto marginal es 0.0123 (< 0.02), lo que refleja una dependencia muy débil en la muestra; para "
            "tráfico Alto/Muy alto la probabilidad condicional de llegar tarde sube a 80.43% frente al 62.50% en tráfico Normal."
        ),
        tamano_fuente=8.0,
    )

    _agregar_figura_apa(
        doc,
        numero="Figura 6",
        titulo="Mapa de calor de contingencia: Medio de transporte vs. ¿Llegó tarde?",
        ruta_imagen=DIR_FIGURAS / "fig_06_heatmap_medio_vs_tarde.png",
        interpretacion=(
            "Se aprecia la concentración de 38 estudiantes que viajan en micro/bus y reportaron haber llegado tarde, "
            "mientras que el único estudiante en motocicleta propia no registró tardanzas."
        ),
        ancho_pulgadas=5.2,
    )
    _agregar_figura_apa(
        doc,
        numero="Figura 7",
        titulo="Mapa de calor de contingencia: Percepción del tráfico vs. ¿Llegó tarde?",
        ruta_imagen=DIR_FIGURAS / "fig_07_heatmap_trafico_vs_tarde.png",
        interpretacion=(
            "De los 46 estudiantes que perciben tráfico Alto o Muy alto, 37 llegaron tarde (80.43%), consolidando "
            "al congestionamiento vial como factor asociado a los retrasos."
        ),
        ancho_pulgadas=5.2,
    )

    _agregar_titulo_nivel_2(doc, "5.2 Correlación y Regresión Lineal Simple (Anillo vs. Tiempo de ida)")
    _agregar_parrafo(
        doc,
        "Evaluamos la relación lineal entre la distancia geográfica medida por el anillo de residencia (X, tomando 10 "
        "para fuera de los anillos) y el tiempo de traslado de ida en minutos (Y). En la Tabla 13 presentamos una vista "
        "resumida de nuestra tabla auxiliar de mínimos cuadrados junto con las sumatorias totales sobre los 54 registros."
    )

    # Tabla auxiliar resumida (primeras 5 filas + fila de sumatorias totales)
    filas_aux_doc = []
    for idx in range(5):
        xi = float(x_vals[idx])
        yi = float(y_vals[idx])
        dxi = xi - x_bar
        dyi = yi - y_bar
        filas_aux_doc.append([
            str(int(df.loc[idx, "id"])),
            f"{xi:g}",
            f"{yi:g}",
            f"{dxi:.4f}",
            f"{dyi:.4f}",
            f"{dxi * dyi:.4f}",
            f"{dxi ** 2:.4f}",
            f"{dyi ** 2:.4f}",
        ])
    filas_aux_doc.append(["...", "...", "...", "...", "...", "...", "...", "..."])
    filas_aux_doc.append([
        f"Σ (n={n})",
        f"{x_vals.sum():.0f} (X̄={x_bar:.4f})",
        f"{y_vals.sum():.0f} (Ȳ={y_bar:.4f})",
        "0.0000",
        "0.0000",
        f"{sum_prod:.4f}",
        f"{sum_dx2:.4f}",
        f"{sum_dy2:.4f}",
    ])

    _agregar_tabla_apa(
        doc,
        numero="Tabla 13",
        titulo="Resumen de la tabla auxiliar de cálculo por Mínimos Cuadrados (X = anillo, Y = tiempo_ida_min)",
        encabezados=["ID", "X", "Y", "X − X̄", "Y − Ȳ", "(X − X̄)(Y − Ȳ)", "(X − X̄)²", "(Y − Ȳ)²"],
        filas=filas_aux_doc,
        nota="La tabla completa de las 54 observaciones se encuentra implementada y visible en scripts/analisis.R y en la Pestaña 4 de nuestra aplicación web.",
        tamano_fuente=8.5,
    )

    _agregar_parrafo(
        doc,
        f"Con las sumatorias anteriores obtenemos la covarianza muestral Sₓᵧ = {sum_prod:.4f} / 53 = {modelo_reg['covarianza_sxy']:.4f} "
        f"y el coeficiente de correlación de Pearson r = {modelo_reg['pearson_r']:.4f} (R² = {modelo_reg['r2'] * 100:.2f}%), "
        "lo cual indica una correlación positiva muy fuerte: a mayor anillo de residencia, mayor es el tiempo de traslado. "
        f"La pendiente estimada es b = {modelo_reg['pendiente_b']:.4f} y el intercepto a = {modelo_reg['intercepto_a']:.4f}."
    )
    _agregar_formula(
        doc,
        f"Ŷ = {modelo_reg['intercepto_a']:.4f} + {modelo_reg['pendiente_b']:.4f} · X",
        "Por cada anillo adicional que el estudiante se aleja del centro, el tiempo estimado de ida aumenta en promedio 5.41 minutos.",
    )

    filas_pron = [
        ["4.º anillo", "4", f"{modelo_reg['intercepto_a'] + modelo_reg['pendiente_b'] * 4:.2f} min"],
        ["5.º anillo", "5", f"{modelo_reg['intercepto_a'] + modelo_reg['pendiente_b'] * 5:.2f} min"],
        ["Fuera de los anillos", "10", f"{modelo_reg['intercepto_a'] + modelo_reg['pendiente_b'] * 10:.2f} min"],
    ]
    _agregar_tabla_apa(
        doc,
        numero="Tabla 14",
        titulo="Pronósticos puntuales del tiempo de traslado de ida según anillo de residencia",
        encabezados=["Ubicación de referencia", "Valor X", "Tiempo estimado (Ŷ)"],
        filas=filas_pron,
        alinear_izq_cols={0},
    )

    _agregar_figura_apa(
        doc,
        numero="Figura 8",
        titulo="Diagrama de dispersión y recta de regresión lineal: Anillo vs. Tiempo de traslado",
        ruta_imagen=DIR_FIGURAS / "fig_08_regresion_anillo_tiempo.png",
        interpretacion=(
            "La nube de puntos sigue claramente una trayectoria ascendente ajustada por Ŷ = 18.6474 + 5.4095·X, "
            "explicando el 75.19% de la variabilidad total del tiempo de traslado."
        ),
    )

    # --------------------------------------------------------------------------
    # VI. MODELOS DE PROBABILIDAD E INFERENCIA
    # --------------------------------------------------------------------------
    _agregar_titulo_nivel_1(doc, "VI. Modelos de Probabilidad e Inferencia")

    _agregar_titulo_nivel_2(doc, "6.1 Distribuciones Binomial, Poisson y Normal (Prueba de Shapiro-Wilk)")
    _agregar_parrafo(
        doc,
        "A partir de los parámetros empíricos obtenidos en nuestro script en R (output/resumen_R.txt), evaluamos tres "
        "modelos probabilísticos coherentes con el comportamiento del transporte en la FICCT:"
    )

    p_bin_eq8 = float(stats.binom.pmf(8, 10, p_tarde))
    p_bin_ge8 = float(1.0 - stats.binom.cdf(7, 10, p_tarde))
    p_bin_le5 = float(stats.binom.cdf(5, 10, p_tarde))

    p_pois_eq3 = float(stats.poisson.pmf(3, lambda_trufi))
    p_pois_le2 = float(stats.poisson.cdf(2, lambda_trufi))
    p_pois_ge5 = float(1.0 - stats.poisson.cdf(4, lambda_trufi))

    p_norm_gt60 = float(1.0 - stats.norm.cdf(60.0, loc=media_t, scale=sd_t))
    p_norm_30_60 = float(stats.norm.cdf(60.0, loc=media_t, scale=sd_t) - stats.norm.cdf(30.0, loc=media_t, scale=sd_t))

    filas_modelos = [
        [
            "Binomial",
            f"n = 10 estudiantes, p = P(llegó tarde) = {p_tarde:.4f}",
            f"E(X) = {10 * p_tarde:.2f}; DE = {math.sqrt(10 * p_tarde * (1 - p_tarde)):.4f}",
            f"P(X = 8) = {p_bin_eq8:.4f} | P(X ≥ 8) = {p_bin_ge8:.4f} | P(X ≤ 5) = {p_bin_le5:.4f}",
        ],
        [
            "Poisson",
            f"n = 40 estudiantes, p = P(Trufi) = {p_trufi:.4f} → λ = {lambda_trufi:.4f}",
            f"E(X) = {lambda_trufi:.4f}; DE = {math.sqrt(lambda_trufi):.4f}",
            f"P(X = 3) = {p_pois_eq3:.4f} | P(X ≤ 2) = {p_pois_le2:.4f} | P(X ≥ 5) = {p_pois_ge5:.4f}",
        ],
        [
            "Normal (Tiempo ida)",
            f"μ ≈ {media_t:.2f} min, σ ≈ {sd_t:.2f} min",
            f"Shapiro-Wilk: W = {shapiro_w:.4f}, p = {shapiro_p:.4f} (No se rechaza normalidad)",
            f"P(T > 60) = {p_norm_gt60:.4f} (28.37%) | P(30 ≤ T ≤ 60) = {p_norm_30_60:.4f} (61.50%)",
        ],
    ]
    _agregar_tabla_apa(
        doc,
        numero="Tabla 15",
        titulo="Resultados de los modelos probabilísticos Binomial, Poisson y Normal",
        encabezados=["Modelo", "Parámetros", "Validación / Esperado", "Probabilidades calculadas"],
        filas=filas_modelos,
        alinear_izq_cols={0, 1, 2, 3},
        tamano_fuente=8.5,
    )

    _agregar_titulo_nivel_2(doc, "6.2 Intervalos de Confianza al 95% y tamaño de muestra")
    _agregar_parrafo(
        doc,
        "Construimos los intervalos de confianza al 95% utilizando la distribución t-Student (53 y 51 grados de libertad) "
        "para medias y la aproximación Normal Z (Z₀.₉₇₅ = 1.96) para proporciones, además del cálculo del tamaño de "
        "muestra necesario para futuras réplicas del estudio."
    )

    filas_ic = [
        ["Media — Tiempo de traslado de ida (n = 54)", "t-Student (gl = 53)", f"{media_t:.2f} min", f"[{ic_tiempo[0]:.2f} ; {ic_tiempo[1]:.2f}] min"],
        ["Media — Gasto semanal completo (n = 54)", "t-Student (gl = 53)", f"{df['gasto_semanal_bs'].mean():.2f} Bs", f"[{ic_gasto_comp[0]:.2f} ; {ic_gasto_comp[1]:.2f}] Bs"],
        ["Media — Gasto semanal sin atípicos (n = 52)", "t-Student (gl = 51)", f"{gasto_sin_atipicos.mean():.2f} Bs", f"[{ic_gasto_sin[0]:.2f} ; {ic_gasto_sin[1]:.2f}] Bs"],
        ["Proporción — Estudiantes que llegaron tarde (42/54)", "Normal Z", f"{p_tarde * 100:.2f}%", f"[{ic_p_tarde[0] * 100:.2f}% ; {ic_p_tarde[1] * 100:.2f}%]"],
        ["Proporción — Estudiantes que usan Micro/bus (48/54)", "Normal Z", f"{p_micro * 100:.2f}%", f"[{ic_p_micro[0] * 100:.2f}% ; {ic_p_micro[1] * 100:.2f}%]"],
    ]
    _agregar_tabla_apa(
        doc,
        numero="Tabla 16",
        titulo="Intervalos de Confianza al 95% para medias y proporciones poblacionales",
        encabezados=["Parámetro estimado", "Distribución", "Estimación puntual", "Intervalo de Confianza (95%)"],
        filas=filas_ic,
        alinear_izq_cols={0, 1},
        tamano_fuente=9.0,
    )

    _agregar_parrafo(
        doc,
        f"Respecto al tamaño de muestra al 95% de confianza (Z = 1.96): para estimar el tiempo medio de traslado con "
        f"un error máximo de ±4.0 minutos (S = {sd_t:.2f} min) se requieren n = {n_media_t} estudiantes; para estimar "
        f"una proporción con margen de error de ±5% se requieren n = {n_prop_cons} encuestados bajo el criterio "
        f"conservador (p = 0.50), o n = {n_prop_pil} utilizando nuestra proporción piloto de llegadas tarde (p = {p_tarde:.4f})."
    )

    # --------------------------------------------------------------------------
    # VII. CONCLUSIONES Y RECOMENDACIONES
    # --------------------------------------------------------------------------
    _agregar_titulo_nivel_1(doc, "VII. Conclusiones y Recomendaciones")

    _agregar_titulo_nivel_2(doc, "7.1 Conclusiones")
    _agregar_viñeta(
        doc,
        "Dependencia del transporte colectivo e insatisfacción: ",
        "El 88.89% de los estudiantes encuestados utiliza micro/bus como medio principal y el 88.89% califica su "
        "satisfacción entre Nada y Poco satisfecho, sin registrarse ningún caso en el nivel máximo (5)."
    )
    _agregar_viñeta(
        doc,
        "Impacto de atípicos sobre el gasto: ",
        "El gasto semanal típico está representado por la mediana de 18.0 Bs (moda 20 Bs), ya que los dos casos "
        "atípicos reales (120 y 200 Bs) desplazan la media a 25.78 Bs y elevan el coeficiente de variación a 115.38%."
    )
    _agregar_viñeta(
        doc,
        "Tráfico y retrasos académicos: ",
        "El 77.78% de los estudiantes llegó tarde al menos una vez por fallas o demoras en el transporte; cuando el "
        "tráfico percibido es Alto o Muy alto (85.19% de la muestra), la tasa de tardanza alcanza el 80.43%."
    )
    _agregar_viñeta(
        doc,
        "Relación distancia–tiempo y validez inferencial: ",
        "Existe una correlación positiva muy fuerte entre el anillo de residencia y el tiempo de ida (r = 0.8671, "
        "R² = 75.19%), incrementándose en promedio 5.41 min por anillo. Además, la prueba de Shapiro-Wilk (W = 0.9807, "
        "p = 0.5311) respalda el uso del modelo Normal para estimar el tiempo de traslado poblacional ([46.27 ; 55.14] min al 95%)."
    )

    _agregar_titulo_nivel_2(doc, "7.2 Recomendaciones")
    _agregar_viñeta(
        doc,
        "Para los estudiantes: ",
        "Planificar la salida considerando los pronósticos del modelo según su anillo de residencia (al menos 45 a 55 min "
        "desde el 4.º–5.º anillo y más de 70 min fuera de los anillos) y prever un margen extra en horarios de tráfico alto."
    )
    _agregar_viñeta(
        doc,
        "Para la facultad (FICCT - UAGRM): ",
        "Considerar una tolerancia inicial razonable de 10 a 15 minutos en las primeras cátedras de la mañana y "
        "gestionar coordinación de horarios o líneas de transporte universitario directo en zonas periféricas."
    )
    _agregar_viñeta(
        doc,
        "Para futuros estudios: ",
        "Ampliar el tamaño muestral al menos a n = 64 para estimar tiempos medios con error de ±4 minutos (o n = 266 "
        "para proporciones con ±5%) e incorporar el turno de asistencia (mañana, tarde o noche) como variable explicativa adicional."
    )

    # --------------------------------------------------------------------------
    # VIII. BIBLIOGRAFÍA (APA 7)
    # --------------------------------------------------------------------------
    _agregar_titulo_nivel_1(doc, "VIII. Bibliografía")

    referencias = [
        "Anderson, D. R., Sweeney, D. J., & Williams, T. A. (2019). Estadística para administración y economía (13.ª ed.). Cengage Learning.",
        "Devore, J. L. (2016). Probabilidad y estadística para ingeniería y ciencias (9.ª ed.). Cengage Learning.",
        "Lind, D. A., Marchal, W. G., & Wathen, S. A. (2019). Estadística aplicada a los negocios y la economía (17.ª ed.). McGraw-Hill Education.",
        "Moya Calderón, R. (2015). Estadística descriptiva: Conceptos y aplicaciones. Editorial San Marcos.",
        "Universidad Autónoma Gabriel René Moreno [UAGRM]. (2024). Guía académica de la Facultad de Ingeniería en Ciencias de la Computación y Telecomunicaciones (FICCT). UAGRM.",
        "Walpole, R. E., Myers, R. H., Myers, S. L., & Ye, K. (2012). Probabilidad y estadística para ingeniería y ciencias (9.ª ed.). Pearson Educación.",
    ]
    for ref in referencias:
        _agregar_parrafo(doc, ref, justificado=False, sangria_francesa=True)

    # --------------------------------------------------------------------------
    # ANEXOS
    # --------------------------------------------------------------------------
    doc.add_page_break()
    _agregar_titulo_nivel_1(doc, "Anexos")

    _agregar_titulo_nivel_2(doc, "Anexo A. Instrumento de encuesta aplicado (11 preguntas)")
    _agregar_parrafo(
        doc,
        "A continuación presentamos las 11 preguntas que conformaron el cuestionario estructurado aplicado a los "
        "54 estudiantes de la FICCT - UAGRM:"
    )
    preguntas = [
        "1. ¿Cuál es su género? (Masculino / Femenino)",
        "2. ¿Cuál es su edad actual en años cumplidos?",
        "3. ¿En qué anillo de la ciudad reside? (1 al 9, o 10 si vive fuera de los anillos)",
        "4. ¿Cuál es su ocupación actual? (Solo estudiante / Estudiante con trabajo independiente / Estudiante y trabajador dependiente)",
        "5. ¿Cuál es su medio de transporte principal para asistir a la facultad? (Micro/bus / Trufi / Moto propia / Otro)",
        "6. ¿Cuántos días a la semana asiste presencialmente a la FICCT? (5, 6 o 7 días)",
        "7. ¿Cuánto tiempo demora normalmente en su traslado de ida hacia la universidad (en minutos)?",
        "8. ¿Cuál es su gasto semanal aproximado en transporte universitario (en bolivianos, Bs)?",
        "9. ¿Cuál es su nivel de satisfacción con el transporte utilizado? (Escala 1 = Nada satisfecho a 5 = Muy satisfecho)",
        "10. ¿Cómo percibe el nivel de tráfico vehicular en su ruta habitual? (1 = Bajo, 2 = Normal, 3 = Alto, 4 = Muy alto)",
        "11. ¿Ha llegado tarde alguna vez a clases debido a demoras o fallas del transporte? (Sí / No)",
    ]
    for preg in preguntas:
        _agregar_parrafo(doc, preg, justificado=False)

    _agregar_titulo_nivel_2(doc, "Anexo B. Repositorio oficial, ejecución en R y aplicación web interactiva")
    _agregar_parrafo(
        doc,
        f"Todo nuestro proyecto se encuentra publicado de forma abierta en GitHub ({URL_REPO}), incluyendo el dataset "
        "reproducible (data/encuesta_transporte_ficct.csv), el motor estadístico en Python (src/estadistica.py), el "
        "tablero interactivo en Streamlit (app.py) con cuatro pestañas —una por integrante— y tabla auxiliar de "
        "mínimos cuadrados, además del script espejo en R (scripts/analisis.R) cuya salida completa fue archivada en "
        "output/resumen_R.txt."
    )

    _agregar_figura_apa(
        doc,
        numero="Figura B1",
        titulo="Histograma del tiempo de traslado de ida generado en R con ggplot2",
        ruta_imagen=DIR_FIGURAS_R / "r_fig_01_histograma_tiempo.png",
        interpretacion=(
            "Gráfica generada por scripts/analisis.R que contrasta los intervalos de Sturges (k = 7) junto con las "
            "líneas verticales de media (50.70 min) y mediana (50.0 min)."
        ),
        ancho_pulgadas=5.2,
    )
    _agregar_figura_apa(
        doc,
        numero="Figura B2",
        titulo="Diagrama de cajas del gasto semanal con y sin atípicos generado en R con ggplot2",
        ruta_imagen=DIR_FIGURAS_R / "r_fig_02_boxplot_gasto.png",
        interpretacion=(
            "Comparación visual generada en R donde el rombo naranja muestra el desplazamiento de la media frente "
            "a la estabilidad de la mediana (18 Bs)."
        ),
        ancho_pulgadas=5.2,
    )
    _agregar_figura_apa(
        doc,
        numero="Figura B3",
        titulo="Dispersión y recta de regresión lineal generada en R con ggplot2",
        ruta_imagen=DIR_FIGURAS_R / "r_fig_03_dispersion_regresion.png",
        interpretacion=(
            "Recta ajustada mediante geom_smooth(method = 'lm') en R, confirmando exactamente los coeficientes "
            "a = 18.6474, b = 5.4095 y r = 0.8671."
        ),
        ancho_pulgadas=5.2,
    )

    RUTA_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc.save(RUTA_DOCX)
    print(f"Documento DOCX generado correctamente en: {RUTA_DOCX}")


if __name__ == "__main__":
    main()
