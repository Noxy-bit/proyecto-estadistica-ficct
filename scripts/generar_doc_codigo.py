"""
Genera el documento de estudio "Código Completo Explicado" en formato DOCX y lo
exporta a PDF usando LibreOffice para que todo el equipo pueda estudiarlo desde
el celular.

Uso:
    ./venv/bin/python scripts/generar_doc_codigo.py
"""

from pathlib import Path
import subprocess
import textwrap
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

RUTA_BASE = Path(__file__).resolve().parent.parent
RUTA_DOCX = RUTA_BASE / "docs" / "Codigo_Completo_Explicado.docx"
DIR_DOCS = RUTA_BASE / "docs"

FUENTE_TEXTO = "DejaVu Sans"
FUENTE_CODIGO = "DejaVu Sans Mono"
COLOR_AZUL = RGBColor(0x1F, 0x5A, 0x8A)
COLOR_AZUL_OSCURO = RGBColor(0x15, 0x3E, 0x60)
COLOR_GRIS = RGBColor(0x4A, 0x55, 0x68)
COLOR_NEGRO = RGBColor(0x1A, 0x20, 0x2C)


def _configurar_documento() -> Document:
    """Configura un diseño cómodo para lectura en celular (márgenes limpios y tipografía clara)."""
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Inches(8.5)
    sec.page_height = Inches(11.0)
    sec.top_margin = Inches(0.75)
    sec.bottom_margin = Inches(0.75)
    sec.left_margin = Inches(0.65)
    sec.right_margin = Inches(0.65)
    sec.different_first_page_header_footer = True

    normal = doc.styles["Normal"]
    normal.font.name = FUENTE_TEXTO
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = COLOR_NEGRO
    normal.paragraph_format.line_spacing = 1.25
    normal.paragraph_format.space_after = Pt(5)

    # Encabezado simple con número de página
    hdr = sec.header.paragraphs[0]
    hdr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r_hdr = hdr.add_run("Código Completo Explicado · MAT 202 (FICCT - UAGRM)  |  Pág. ")
    r_hdr.font.name = FUENTE_TEXTO
    r_hdr.font.size = Pt(8.5)
    r_hdr.font.color.rgb = COLOR_GRIS

    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    run_pg = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")
    rfonts = OxmlElement("w:rFonts")
    rfonts.set(qn("w:ascii"), FUENTE_TEXTO)
    rfonts.set(qn("w:hAnsi"), FUENTE_TEXTO)
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), "17")
    rpr.append(rfonts)
    rpr.append(sz)
    run_pg.append(rpr)
    fld.append(run_pg)
    hdr._p.append(fld)

    return doc


def _titulo_seccion(doc: Document, texto: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(texto)
    r.bold = True
    r.font.name = FUENTE_TEXTO
    r.font.size = Pt(14)
    r.font.color.rgb = COLOR_AZUL_OSCURO


def _subtitulo(doc: Document, texto: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(9)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(texto)
    r.bold = True
    r.font.name = FUENTE_TEXTO
    r.font.size = Pt(11.5)
    r.font.color.rgb = COLOR_AZUL


def _parrafo(doc: Document, texto: str, negrita_prefijo: str | None = None) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    if negrita_prefijo:
        rp = p.add_run(negrita_prefijo)
        rp.bold = True
        rp.font.name = FUENTE_TEXTO
        rp.font.size = Pt(10.5)
    r = p.add_run(texto)
    r.font.name = FUENTE_TEXTO
    r.font.size = Pt(10.5)


def _paso_lista(doc: Document, numero: str, titulo: str, detalle: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.2)
    p.paragraph_format.space_after = Pt(3)
    r_num = p.add_run(f"{numero}. {titulo}: ")
    r_num.bold = True
    r_num.font.name = FUENTE_TEXTO
    r_num.font.size = Pt(10.5)
    r_num.font.color.rgb = COLOR_AZUL_OSCURO
    r_det = p.add_run(detalle)
    r_det.font.name = FUENTE_TEXTO
    r_det.font.size = Pt(10.5)


def _agregar_tabla(doc: Document, encabezados: list[str], filas: list[list[str]], anchos: list[float]) -> None:
    tabla = doc.add_table(rows=len(filas) + 1, cols=len(encabezados))
    tabla.alignment = WD_TABLE_ALIGNMENT.CENTER
    tabla.autofit = False

    # Bordes limpios
    tbl_pr = tabla._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="6" w:space="0" w:color="CBD5E0"/>'
        '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="CBD5E0"/>'
        '<w:left w:val="none"/><w:right w:val="none"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
        '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
        '</w:tblBorders>'
    )
    tbl_pr.append(borders)

    for j, h in enumerate(encabezados):
        celda = tabla.rows[0].cells[j]
        celda.width = Inches(anchos[j])
        celda.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        celda._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="1F5A8A"/>'))
        p = celda.paragraphs[0]
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.space_before = Pt(2)
        r = p.add_run(h)
        r.bold = True
        r.font.name = FUENTE_TEXTO
        r.font.size = Pt(9.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    for i, fila in enumerate(filas):
        trPr = tabla.rows[i + 1]._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        fill = "F7FAFC" if i % 2 == 1 else "FFFFFF"
        for j, val in enumerate(fila):
            celda = tabla.rows[i + 1].cells[j]
            celda.width = Inches(anchos[j])
            celda.vertical_alignment = WD_ALIGN_VERTICAL.TOP
            celda._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill}"/>'))
            p = celda.paragraphs[0]
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.space_before = Pt(2)
            r = p.add_run(val)
            r.font.name = FUENTE_CODIGO if ("()" in val or "/" in val or ".py" in val or ".R" in val) else FUENTE_TEXTO
            r.font.size = Pt(9.0)


def _envolver_codigo(codigo: str, max_chars: int = 94) -> str:
    """Envuelve líneas muy largas para que no se recorten al exportar a PDF."""
    salida = []
    for linea in codigo.splitlines():
        if len(linea) <= max_chars:
            salida.append(linea)
        else:
            envueltas = textwrap.wrap(
                linea,
                width=max_chars,
                subsequent_indent="    ",
                break_long_words=False,
                break_on_hyphens=False,
            )
            salida.extend(envueltas if envueltas else [linea])
    return "\n".join(salida)


def _agregar_bloque_codigo(doc: Document, titulo_archivo: str, ruta_archivo: Path) -> None:
    """Inserta el código fuente legible en bloques cortos dentro de celdas sombreadas."""
    codigo = ruta_archivo.read_text(encoding="utf-8")
    codigo_limpio = _envolver_codigo(codigo, max_chars=92)
    lineas = codigo_limpio.splitlines()

    _subtitulo(doc, f"Código fuente completo: {titulo_archivo} ({len(codigo.splitlines())} líneas)")

    # Dividimos en bloques de ~45 líneas para que LibreOffice pague bien sin dejar huecos grandes
    tam_bloque = 45
    for inicio in range(0, len(lineas), tam_bloque):
        bloque = "\n".join(lineas[inicio:inicio + tam_bloque])
        tabla = doc.add_table(rows=1, cols=1)
        tabla.alignment = WD_TABLE_ALIGNMENT.CENTER
        tabla.autofit = False
        celda = tabla.rows[0].cells[0]
        celda.width = Inches(7.2)
        tc_pr = celda._tc.get_or_add_tcPr()
        tc_pr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="F4F6F9"/>'))
        tc_pr.append(parse_xml(
            f'<w:tcBorders {nsdecls("w")}>'
            '<w:top w:val="single" w:sz="4" w:space="0" w:color="DCE4EE"/>'
            '<w:bottom w:val="single" w:sz="4" w:space="0" w:color="DCE4EE"/>'
            '<w:left w:val="single" w:sz="18" w:space="0" w:color="1F5A8A"/>'
            '<w:right w:val="single" w:sz="4" w:space="0" w:color="DCE4EE"/>'
            '</w:tcBorders>'
        ))
        p = celda.paragraphs[0]
        p.paragraph_format.line_spacing = 1.08
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(bloque)
        r.font.name = FUENTE_CODIGO
        r.font.size = Pt(7.8)
        r.font.color.rgb = RGBColor(0x1A, 0x20, 0x2C)

        # Pequeño separador mínimo entre bloques
        p_sep = doc.add_paragraph()
        p_sep.paragraph_format.space_before = Pt(0)
        p_sep.paragraph_format.space_after = Pt(2)


def main() -> None:
    doc = _configurar_documento()

    # ==========================================================================
    # CARÁTULA BREVE
    # ==========================================================================
    p_univ = doc.add_paragraph()
    p_univ.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_univ.paragraph_format.space_before = Pt(18)
    r_u = p_univ.add_run("UNIVERSIDAD AUTÓNOMA GABRIEL RENÉ MORENO\nFACULTAD DE INGENIERÍA EN CIENCIAS DE LA COMPUTACIÓN Y TELECOMUNICACIONES (FICCT)")
    r_u.bold = True
    r_u.font.name = FUENTE_TEXTO
    r_u.font.size = Pt(11.5)
    r_u.font.color.rgb = COLOR_AZUL_OSCURO

    p_tit = doc.add_paragraph()
    p_tit.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_tit.paragraph_format.space_before = Pt(24)
    p_tit.paragraph_format.space_after = Pt(10)
    r_t = p_tit.add_run("CÓDIGO COMPLETO EXPLICADO\nGuía Técnica de Estudio para la Defensa")
    r_t.bold = True
    r_t.font.name = FUENTE_TEXTO
    r_t.font.size = Pt(19)
    r_t.font.color.rgb = COLOR_AZUL

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(18)
    r_s = p_sub.add_run(
        "Proyecto Final: Análisis Estadístico del Transporte Estudiantil — FICCT (UAGRM)\n"
        "Asignatura: Probabilidad y Estadística I (MAT 202)\n"
        "Docente: Ing. Diego Antequera Virhuez"
    )
    r_s.font.name = FUENTE_TEXTO
    r_s.font.size = Pt(11)
    r_s.font.color.rgb = COLOR_GRIS

    _agregar_tabla(
        doc,
        ["Integrante", "Registro", "Pestaña / Módulo principal"],
        [
            ["Saul Pedrazas Yepez", "226017885", "Pestaña 1: Datos y Tablas de Frecuencia (Sturges)"],
            ["Oscar Alejandro Nava Orihuela", "226037215", "Pestaña 2: Descriptiva, Posición, Dispersión y Forma"],
            ["Matías Cesar Montaño Salamanca", "226037150", "Pestaña 3: Bidimensional, Probabilidades y Bayes"],
            ["Fabricio Lupati Azurduy", "226111652", "Pestaña 4: Correlación, Regresión y Pronóstico"],
        ],
        [2.7, 1.2, 3.3],
    )

    p_nota_portada = doc.add_paragraph()
    p_nota_portada.paragraph_format.space_before = Pt(14)
    r_np = p_nota_portada.add_run(
        "En este documento reunimos la explicación paso a paso y el código fuente completo de nuestros "
        "cuatro archivos principales (R, generador de datos, motor estadístico en Python y aplicación Streamlit), "
        "junto con una tabla rápida de fórmulas para responder con seguridad durante la defensa."
    )
    r_np.font.name = FUENTE_TEXTO
    r_np.font.size = Pt(10.5)

    doc.add_page_break()

    # ==========================================================================
    # 1. MAPA DE CARPETAS DEL REPOSITORIO
    # ==========================================================================
    _titulo_seccion(doc, "1. Mapa de carpetas y archivos del repositorio")
    _parrafo(
        doc,
        "Organizamos nuestro proyecto de forma modular para separar los datos crudos, las fórmulas "
        "matemáticas, los scripts de exportación, la web pública en Vercel y los documentos entregables:"
    )

    _agregar_tabla(
        doc,
        ["Ruta en el repositorio", "Función principal"],
        [
            ["data/encuesta_transporte_ficct.csv", "Dataset limpio y reproducible con las 54 encuestas y 12 columnas."],
            ["src/generar_datos.py", "Genera de forma determinista (semilla 2025) el CSV y lo valida con assert."],
            ["src/estadistica.py", "Motor estadístico en Python con todas las fórmulas de clase documentadas."],
            ["src/graficos.py", "Genera gráficos interactivos (Plotly) y figuras APA 7 de 300 DPI (Matplotlib)."],
            ["app.py", "Aplicación web interactiva en Streamlit dividida en 4 pestañas (una por integrante)."],
            ["scripts/analisis.R", "Script espejo completo en R/RStudio: frecuencias, regresión, inferencia y ggplot2."],
            ["scripts/exportar_informe.py", "Exporta las 12 tablas CSV en output/tablas/ y 8 figuras PNG en output/figuras/."],
            ["scripts/generar_documento.py", "Construye el Informe Final APA 7 editable en DOCX."],
            ["scripts/generar_doc_codigo.py", "Genera este documento de estudio del código completo en DOCX y PDF."],
            ["scripts/generar_web_data.py", "Prepara web/data.json desde el CSV y output/tablas/ para la web estática."],
            ["web/index.html + web/data.json", "Versión web estática responsiva con Plotly.js publicada en Vercel."],
            ["vercel.json + .vercelignore", "Configuración para que Vercel publique únicamente web/ sin levantar Python."],
            ["docs/", "Contiene el Informe Final APA 7, la Guía de Defensa y este documento en PDF/DOCX."],
            ["output/", "Guarda tablas CSV, figuras PNG (Python y R) y el resumen completo resumen_R.txt."],
        ],
        [2.5, 4.7],
    )

    # ==========================================================================
    # 2. TABLA RÁPIDA: FÓRMULA DE CLASE -> FUNCIÓN EN EL CÓDIGO
    # ==========================================================================
    _titulo_seccion(doc, "2. Tabla rápida: ¿Qué fórmula corresponde a qué función?")
    _parrafo(
        doc,
        "Esta tabla nos sirve como acordeón rápido si el ingeniero nos pregunta dónde está programada "
        "cualquier fórmula de la materia:"
    )

    _agregar_tabla(
        doc,
        ["Tema / Fórmula de clase", "Función en Python (src/estadistica.py)", "Equivalente en R (scripts/analisis.R)"],
        [
            ["Frecuencias cualitativas (f, fr, %, F, F%)", "tabla_frecuencias_cualitativa()", "tabla_cualitativa()"],
            ["Regla de Sturges: k = 1 + 3.322·log10(n), C = ceil(R/k)", "tabla_frecuencias_agrupada()", "tabla_sturges()"],
            ["Media, Mediana, Moda, Q1, Q3, D9, S², S, CV, As2 (sin agrupar)", "calcular_medidas_sin_agrupar()", "resumen_descriptivo()"],
            ["Cuartiles agrupados: Qk = Li + ((kn/4 - F_{i-1})/fi)·C", "_cuantil_agrupado() / calcular_medidas_agrupadas()", "No agrupado directo con quantile(..., type=7)"],
            ["Asimetría de Pearson: As2 = 3(x̄ - Md)/S", "calcular_medidas_sin_agrupar() y _agrupadas()", "as2 <- 3 * (media - mediana) / desv_est"],
            ["Tabla de contingencia con marginales", "tabla_contingencia()", "table() + addmargins() + prop.table()"],
            ["Unión, Intersección, Condicional, Bayes e Independencia", "calcular_probabilidades_eventos()", "analizar_cruce()"],
            ["Covarianza Sxy, Pearson r, R², Mínimos Cuadrados (a, b)", "regresion_lineal_simple()", "Bloque D + verificación con lm(tiempo ~ anillo)"],
            ["Pronóstico lineal: Ŷ = a + b·X", "pronosticar()", "y_hat <- a_intercepto + b_pendiente * an"],
            ["Binomial, Poisson, Normal, Shapiro-Wilk, IC 95% y tamaño n", "Calculado en scripts/generar_documento.py (scipy)", "Bloque E (dbinom, dpois, shapiro.test, t.test)"],
        ],
        [2.6, 2.35, 2.25],
    )

    # ==========================================================================
    # 3. ARCHIVO 1: scripts/analisis.R
    # ==========================================================================
    _titulo_seccion(doc, "3. Análisis completo en R: scripts/analisis.R")
    _parrafo(
        doc,
        "Nuestro script en R ejecuta todo el análisis estadístico de forma autónoma y genera el resumen "
        "en output/resumen_R.txt más tres gráficos ggplot2 en output/figuras_R/."
    )
    _paso_lista(doc, "Paso 1", "Carga de paquetes y rutas", "Importamos readr, dplyr y ggplot2, detectamos si se ejecuta desde la raíz o desde scripts/ y activamos sink(..., split = TRUE) para guardar todo en output/resumen_R.txt.")
    _paso_lista(doc, "Paso 2", "Funciones auxiliares (Bloque A)", "Definimos tabla_cualitativa() y tabla_sturges() aplicando k = 1 + 3.322 * log10(n) y generando intervalos limpios.")
    _paso_lista(doc, "Paso 3", "Descriptiva y atípicos (Bloque B)", "Calculamos media, mediana, moda, cuartiles, D9, varianza S², S, CV y As2 de Pearson para todas las variables numéricas y comparamos el gasto con (n=54) y sin atípicos (n=52).")
    _paso_lista(doc, "Paso 4", "Bidimensional y Bayes (Bloque C)", "Construimos tablas de contingencia con addmargins(), frecuencias condicionadas por fila/columna con prop.table(), Bayes e independencia.")
    _paso_lista(doc, "Paso 5", "Regresión lineal (Bloque D)", "Armamos la tabla auxiliar de desviaciones (X - X̄) y (Y - Ȳ), sumatorias totales, Sxy, Pearson r, pendiente b, intercepto a y los comparamos contra lm().")
    _paso_lista(doc, "Paso 6", "Inferencia y gráficos (Bloques E y F)", "Evaluamos modelos Binomial, Poisson, Normal + prueba de normalidad Shapiro-Wilk (W = 0.9807, p = 0.5311), intervalos de confianza al 95%, tamaño de muestra y exportamos 3 gráficos ggplot2 a 300 DPI.")
    _agregar_bloque_codigo(doc, "scripts/analisis.R", RUTA_BASE / "scripts" / "analisis.R")

    # ==========================================================================
    # 4. ARCHIVO 2: src/generar_datos.py
    # ==========================================================================
    _titulo_seccion(doc, "4. Generador y validador del dataset: src/generar_datos.py")
    _parrafo(
        doc,
        "Este script construye el archivo data/encuesta_transporte_ficct.csv con n = 54 encuestas "
        "y garantiza mediante una batería estricta de assert que todas las frecuencias, estadísticos y cruces sean exactos."
    )
    _paso_lista(doc, "Paso 1", "Semilla fija", "Usamos SEMILLA = 2025 en np.random.default_rng(semilla) para que cualquier integrante obtenga exactamente el mismo CSV al ejecutarlo.")
    _paso_lista(doc, "Paso 2", "Construcción de tiempos correlacionados", "_construir_tiempos_ida() toma un conjunto base con media ~50.7 min, mediana 50 y moda única 60, y lo ordena según el anillo más un pequeño ruido normal para lograr r ≈ 0.867.")
    _paso_lista(doc, "Paso 3", "Tablas de contingencia exactas", "Armamos por separado los subgrupos que llegaron tarde (42) y los que no (12), preservando las frecuencias conjuntas con medio de transporte y tráfico.")
    _paso_lista(doc, "Paso 4", "Gasto semanal con atípicos reales", "Incluimos 47 datos entre 10 y 28 Bs, 4 entre 35 y 55 Bs, 1 en 70 Bs y los 2 valores extremos reales (120 y 200 Bs).")
    _paso_lista(doc, "Paso 5", "Validación automática", "validar_dataset() verifica con assert cada conteo, rango, media, mediana, moda, correlación y celda de las tablas de contingencia antes de escribir el CSV.")
    _agregar_bloque_codigo(doc, "src/generar_datos.py", RUTA_BASE / "src" / "generar_datos.py")

    # ==========================================================================
    # 5. ARCHIVO 3: src/estadistica.py
    # ==========================================================================
    _titulo_seccion(doc, "5. Motor estadístico en Python: src/estadistica.py")
    _parrafo(
        doc,
        "Contiene todas las fórmulas de Probabilidad y Estadística I implementadas desde cero con NumPy y Pandas, "
        "sirviendo como núcleo único para la app de Streamlit, los scripts de exportación y el informe."
    )
    _paso_lista(doc, "Paso 1", "Tablas de frecuencias", "tabla_frecuencias_cualitativa() calcula f, fr, %, F y F%; tabla_frecuencias_agrupada() aplica Sturges y determina límites [Li - Ls) y marcas de clase PM.")
    _paso_lista(doc, "Paso 2", "Medidas sin agrupar", "calcular_medidas_sin_agrupar() obtiene media, mediana, moda, cuartiles, D9, varianza muestral (denominador n - 1), S, CV e interpretación automática, más As2 de Pearson.")
    _paso_lista(doc, "Paso 3", "Medidas agrupadas con desglose", "calcular_medidas_agrupadas() y _cuantil_agrupado() aplican la fórmula de interpolación en intervalos y devuelven Li, F_{i-1}, fi y C paso a paso.")
    _paso_lista(doc, "Paso 4", "Probabilidades y Bayes", "tabla_contingencia() usa pd.crosstab(..., margins=True) y calcular_probabilidades_eventos() calcula P(A), P(B), complementos, intersección, unión, condicionales, Bayes e independencia.")
    _paso_lista(doc, "Paso 5", "Regresión lineal simple", "regresion_lineal_simple() calcula Sxy, Pearson r, R², pendiente b, intercepto a y pronosticar() evalúa Ŷ = a + b·X.")
    _agregar_bloque_codigo(doc, "src/estadistica.py", RUTA_BASE / "src" / "estadistica.py")

    # ==========================================================================
    # 6. ARCHIVO 4: app.py
    # ==========================================================================
    _titulo_seccion(doc, "6. Aplicación web en Streamlit: app.py")
    _parrafo(
        doc,
        "Nuestro archivo app.py conecta el motor estadístico y los gráficos de Plotly en cuatro pestañas "
        "interactivas alineadas con la exposición de cada integrante."
    )
    _paso_lista(doc, "Paso 1", "Barra lateral y filtros", "_cargar_datos_barra_lateral() permite subir cualquier CSV externo o usar nuestra encuesta oficial, además de filtrar en vivo por género y medio de transporte.")
    _paso_lista(doc, "Paso 2", "Pestaña 1 (_render_pestana_1)", "Muestra los 4 KPIs principales, el desplegable con los 54 registros y el selector de variable con tabla discreta o agrupada (Sturges) más gráfico Plotly.")
    _paso_lista(doc, "Paso 3", "Pestaña 2 (_render_pestana_2)", "Incluye el checkbox para excluir los atípicos (120 y 200 Bs), el boxplot comparando Media vs. Mediana, la tabla comparativa sin agrupar vs. agrupados y el desglose de Q1, Q2, Q3 y As2.")
    _paso_lista(doc, "Paso 4", "Pestaña 3 (_render_pestana_3)", "Permite elegir entre Medio vs. Llegó tarde, Tráfico vs. Llegó tarde o cruce libre; presenta tabla con marginales, mapa de calor, tarjetas de probabilidad, Bayes e independencia.")
    _paso_lista(doc, "Paso 5", "Pestaña 4 (_render_pestana_4)", "Ajusta el modelo de regresión para cualquier pareja numérica, muestra el slider de pronóstico en vivo sobre el gráfico de dispersión y despliega la tabla auxiliar de Mínimos Cuadrados.")
    _agregar_bloque_codigo(doc, "app.py", RUTA_BASE / "app.py")

    RUTA_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc.save(RUTA_DOCX)
    print(f"DOCX generado correctamente: {RUTA_DOCX}")

    # Exportar a PDF con LibreOffice
    cmd = [
        "libreoffice",
        "--headless",
        "--convert-to",
        "pdf",
        "--outdir",
        str(DIR_DOCS),
        str(RUTA_DOCX),
    ]
    subprocess.run(cmd, check=True)
    print(f"PDF exportado correctamente: {RUTA_DOCX.with_suffix('.pdf')}")


if __name__ == "__main__":
    main()
