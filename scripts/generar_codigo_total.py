"""
Genera un documento compilado con el código fuente completo y verbatim de todos
los archivos de código y configuración del repositorio en formato DOCX
(docs/Codigo_Fuente_Total_Proyecto.docx) y lo exporta a PDF mediante LibreOffice
(docs/Codigo_Fuente_Total_Proyecto.pdf).

Excluye explícitamente venv/, .git/, output/, docs/, web/data.json y data/*.csv
para mantener el documento 100% enfocado en el código fuente limpio.

Uso:
    ./venv/bin/python scripts/generar_codigo_total.py
"""

from pathlib import Path
import subprocess
from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

RUTA_BASE = Path(__file__).resolve().parent.parent
DIR_DOCS = RUTA_BASE / "docs"
RUTA_DOCX = DIR_DOCS / "Codigo_Fuente_Total_Proyecto.docx"
RUTA_PDF = DIR_DOCS / "Codigo_Fuente_Total_Proyecto.pdf"

FUENTE_TEXTO = "DejaVu Sans"
FUENTE_CODIGO = "DejaVu Sans Mono"

COLOR_AZUL = RGBColor(0x1F, 0x5A, 0x8A)
COLOR_AZUL_OSCURO = RGBColor(0x15, 0x3E, 0x60)
COLOR_GRIS = RGBColor(0x4A, 0x55, 0x68)
COLOR_LINEA_NUM = RGBColor(0x64, 0x74, 0x8B)
COLOR_NEGRO = RGBColor(0x1A, 0x20, 0x2C)
COLOR_BLANCO = RGBColor(0xFF, 0xFF, 0xFF)

# Lista exacta y ordenada de archivos de código y configuración reales del repositorio.
# Se excluyen venv/, .git/, output/, docs/, web/data.json y data/*.csv.
ARCHIVOS_FUENTE: list[tuple[str, str]] = [
    ("scripts/analisis.R", "Script estadístico completo en R / ggplot2"),
    ("app.py", "Aplicación web interactiva en Streamlit (4 pestañas)"),
    ("src/__init__.py", "Inicialización del paquete Python src"),
    ("src/generar_datos.py", "Generador y validador determinista del dataset CSV"),
    ("src/estadistica.py", "Motor estadístico en Python (fórmulas de MAT 202)"),
    ("src/graficos.py", "Gráficos interactivos Plotly y figuras APA 7 Matplotlib"),
    ("scripts/exportar_informe.py", "Exportador de tablas CSV y figuras PNG para el informe"),
    ("scripts/generar_web_data.py", "Generador de datos estáticos para el visor web"),
    ("scripts/generar_documento.py", "Constructor del Informe Final APA 7 en DOCX"),
    ("scripts/generar_doc_codigo.py", "Generador de la guía Código Completo Explicado"),
    ("scripts/exportar_guia_pdf.py", "Exportador de la Guía de Defensa a DOCX y PDF"),
    ("web/index.html", "Interfaz web estática responsiva con Plotly.js (Vercel)"),
    ("requirements.txt", "Dependencias de Python del proyecto"),
    ("vercel.json", "Configuración de despliegue estático en Vercel"),
    (".vercelignore", "Reglas de exclusión para despliegues en Vercel"),
]

INTEGRANTES: list[tuple[str, str, str]] = [
    ("Saul Pedrazas Yepez", "226017885", "Pestaña 1: Datos y Tablas de Frecuencia (Sturges)"),
    ("Oscar Alejandro Nava Orihuela", "226037215", "Pestaña 2: Descriptiva, Posición, Dispersión y Forma"),
    ("Matías Cesar Montaño Salamanca", "226037150", "Pestaña 3: Bidimensional, Probabilidades y Bayes"),
    ("Fabricio Lupati Azurduy", "226111652", "Pestaña 4: Correlación, Regresión y Pronóstico"),
]


def _agregar_campo_xml(parrafo, instruccion: str, fuente: str, tamano_pt: float, color_hex: str) -> None:
    """Inserta un campo dinámico OOXML (como PAGE o NUMPAGES) en un párrafo."""
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), instruccion)
    run_pg = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")

    rfonts = OxmlElement("w:rFonts")
    rfonts.set(qn("w:ascii"), fuente)
    rfonts.set(qn("w:hAnsi"), fuente)
    rfonts.set(qn("w:cs"), fuente)

    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), str(int(tamano_pt * 2)))
    sz_cs = OxmlElement("w:szCs")
    sz_cs.set(qn("w:val"), str(int(tamano_pt * 2)))

    color = OxmlElement("w:color")
    color.set(qn("w:val"), color_hex)

    rpr.append(rfonts)
    rpr.append(sz)
    rpr.append(sz_cs)
    rpr.append(color)
    run_pg.append(rpr)
    fld.append(run_pg)
    parrafo._p.append(fld)


def _configurar_fuente_xml(estilo_o_run, fuente: str) -> None:
    """Asegura el mapeo explícito de fuentes ascii/hAnsi/cs para LibreOffice."""
    rpr = estilo_o_run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    rfonts.set(qn("w:ascii"), fuente)
    rfonts.set(qn("w:hAnsi"), fuente)
    rfonts.set(qn("w:cs"), fuente)


def _configurar_documento() -> Document:
    """Configura márgenes, encabezados, pies de página y estilos base."""
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Inches(8.5)
    sec.page_height = Inches(11.0)
    sec.top_margin = Inches(0.65)
    sec.bottom_margin = Inches(0.65)
    sec.left_margin = Inches(0.55)
    sec.right_margin = Inches(0.55)
    sec.header_distance = Inches(0.32)
    sec.footer_distance = Inches(0.32)
    sec.different_first_page_header_footer = True

    normal = doc.styles["Normal"]
    normal.font.name = FUENTE_TEXTO
    normal.font.size = Pt(10)
    normal.font.color.rgb = COLOR_NEGRO
    normal.paragraph_format.line_spacing = 1.2
    normal.paragraph_format.space_after = Pt(4)
    _configurar_fuente_xml(normal, FUENTE_TEXTO)

    # Estilo dedicado para líneas de código fuente en 8.5 pt monoespaciado
    estilo_cod = doc.styles.add_style("CodigoFuente", WD_STYLE_TYPE.PARAGRAPH)
    estilo_cod.base_style = normal
    estilo_cod.font.name = FUENTE_CODIGO
    estilo_cod.font.size = Pt(8.5)
    estilo_cod.font.color.rgb = COLOR_NEGRO
    estilo_cod.paragraph_format.line_spacing = 1.12
    estilo_cod.paragraph_format.space_before = Pt(0)
    estilo_cod.paragraph_format.space_after = Pt(0)
    estilo_cod.paragraph_format.left_indent = Inches(0.52)
    estilo_cod.paragraph_format.first_line_indent = Inches(-0.52)
    _configurar_fuente_xml(estilo_cod, FUENTE_CODIGO)

    ppr_cod = estilo_cod._element.get_or_add_pPr()
    ppr_cod.append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="F8FAFC"/>'))
    ppr_cod.append(
        parse_xml(
            f'<w:pBdr {nsdecls("w")}>'
            '<w:left w:val="single" w:sz="18" w:space="6" w:color="1F5A8A"/>'
            '<w:right w:val="single" w:sz="4" w:space="4" w:color="E2E8F0"/>'
            "</w:pBdr>"
        )
    )

    # Encabezado (páginas 2+)
    hdr = sec.header.paragraphs[0]
    hdr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r_hdr = hdr.add_run("Código Fuente Total del Proyecto · MAT 202 (FICCT - UAGRM)   |   Pág. ")
    r_hdr.font.name = FUENTE_TEXTO
    r_hdr.font.size = Pt(8)
    r_hdr.font.color.rgb = COLOR_GRIS
    _agregar_campo_xml(hdr, "PAGE", FUENTE_TEXTO, 8, "4A5568")
    r_de = hdr.add_run(" de ")
    r_de.font.name = FUENTE_TEXTO
    r_de.font.size = Pt(8)
    r_de.font.color.rgb = COLOR_GRIS
    _agregar_campo_xml(hdr, "NUMPAGES", FUENTE_TEXTO, 8, "4A5568")

    # Pie de página (páginas 2+)
    ftr = sec.footer.paragraphs[0]
    ftr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_ftr = ftr.add_run("Análisis Estadístico del Transporte Estudiantil — FICCT (UAGRM) · Ing. Diego Antequera Virhuez")
    r_ftr.font.name = FUENTE_TEXTO
    r_ftr.font.size = Pt(7.5)
    r_ftr.font.color.rgb = COLOR_LINEA_NUM

    return doc


def _agregar_tabla_estilizada(
    doc: Document,
    encabezados: list[str],
    filas: list[list[str]],
    anchos: list[float],
    alineaciones_col: list[WD_ALIGN_PARAGRAPH] | None = None,
    ultima_fila_total: bool = False,
) -> None:
    """Crea una tabla limpia con cabecera azul institucional y filas alternadas."""
    tabla = doc.add_table(rows=len(filas) + 1, cols=len(encabezados))
    tabla.alignment = WD_TABLE_ALIGNMENT.CENTER
    tabla.autofit = False

    tbl_pr = tabla._tbl.tblPr
    tbl_pr.append(
        parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            '<w:top w:val="single" w:sz="6" w:space="0" w:color="CBD5E0"/>'
            '<w:bottom w:val="single" w:sz="8" w:space="0" w:color="1F5A8A"/>'
            '<w:left w:val="none"/><w:right w:val="none"/>'
            '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
            '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
            "</w:tblBorders>"
        )
    )

    for j, titulo in enumerate(encabezados):
        celda = tabla.rows[0].cells[j]
        celda.width = Inches(anchos[j])
        celda.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        celda._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="153E60"/>'))
        p = celda.paragraphs[0]
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(3)
        if alineaciones_col:
            p.alignment = alineaciones_col[j]
        r = p.add_run(titulo)
        r.bold = True
        r.font.name = FUENTE_TEXTO
        r.font.size = Pt(9)
        r.font.color.rgb = COLOR_BLANCO

    for i, fila in enumerate(filas):
        tr_pr = tabla.rows[i + 1]._tr.get_or_add_trPr()
        tr_pr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        es_total = ultima_fila_total and (i == len(filas) - 1)
        fill = "E6EFF7" if es_total else ("F7FAFC" if i % 2 == 1 else "FFFFFF")
        for j, val in enumerate(fila):
            celda = tabla.rows[i + 1].cells[j]
            celda.width = Inches(anchos[j])
            celda.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            celda._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill}"/>'))
            p = celda.paragraphs[0]
            p.paragraph_format.space_before = Pt(2.5)
            p.paragraph_format.space_after = Pt(2.5)
            if alineaciones_col:
                p.alignment = alineaciones_col[j]
            es_ruta = ("/" in val or val.endswith((".py", ".R", ".html", ".txt", ".json", ".vercelignore"))) and not es_total
            r = p.add_run(val)
            r.bold = es_total
            r.font.name = FUENTE_CODIGO if es_ruta else FUENTE_TEXTO
            r.font.size = Pt(8.5 if es_ruta else 9)
            r.font.color.rgb = COLOR_AZUL_OSCURO if es_total else COLOR_NEGRO


def _cargar_archivos_desde_disco() -> list[dict]:
    """Lee verbatim todos los archivos definidos en ARCHIVOS_FUENTE desde el disco."""
    prohibidos = ("venv/", ".git/", "output/", "docs/", "web/data.json")
    cargados: list[dict] = []

    for ruta_rel, descripcion in ARCHIVOS_FUENTE:
        if any(ruta_rel.startswith(p) or ruta_rel == p for p in prohibidos) or ruta_rel.endswith(".csv"):
            raise ValueError(f"Ruta excluida detectada en la lista de entrada: {ruta_rel}")

        ruta_abs = RUTA_BASE / ruta_rel
        if not ruta_abs.is_file():
            raise FileNotFoundError(f"No se encontró el archivo fuente requerido: {ruta_abs}")

        contenido = ruta_abs.read_text(encoding="utf-8")
        lineas = contenido.splitlines()
        cargados.append(
            {
                "ruta_rel": ruta_rel,
                "descripcion": descripcion,
                "lineas": lineas,
                "num_lineas": len(lineas),
            }
        )

    return cargados


def _construir_caratula(doc: Document, archivos: list[dict]) -> None:
    """Construye la carátula institucional breve en la página 1."""
    total_archivos = len(archivos)
    total_lineas = sum(a["num_lineas"] for a in archivos)

    p_univ = doc.add_paragraph()
    p_univ.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_univ.paragraph_format.space_before = Pt(22)
    p_univ.paragraph_format.space_after = Pt(8)
    r_u = p_univ.add_run(
        "UNIVERSIDAD AUTÓNOMA GABRIEL RENÉ MORENO\n"
        "FACULTAD DE INGENIERÍA EN CIENCIAS DE LA COMPUTACIÓN Y TELECOMUNICACIONES (FICCT)"
    )
    r_u.bold = True
    r_u.font.name = FUENTE_TEXTO
    r_u.font.size = Pt(11.5)
    r_u.font.color.rgb = COLOR_AZUL_OSCURO

    p_tit = doc.add_paragraph()
    p_tit.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_tit.paragraph_format.space_before = Pt(24)
    p_tit.paragraph_format.space_after = Pt(8)
    r_t = p_tit.add_run("CÓDIGO FUENTE TOTAL DEL PROYECTO")
    r_t.bold = True
    r_t.font.name = FUENTE_TEXTO
    r_t.font.size = Pt(20)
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

    p_eq = doc.add_paragraph()
    p_eq.paragraph_format.space_before = Pt(6)
    p_eq.paragraph_format.space_after = Pt(6)
    p_eq.paragraph_format.keep_with_next = True
    r_eq = p_eq.add_run("Integrantes del equipo:")
    r_eq.bold = True
    r_eq.font.name = FUENTE_TEXTO
    r_eq.font.size = Pt(10.5)
    r_eq.font.color.rgb = COLOR_AZUL_OSCURO

    _agregar_tabla_estilizada(
        doc,
        ["Integrante", "Registro", "Módulo principal"],
        [[nombre, reg, mod] for nombre, reg, mod in INTEGRANTES],
        [2.65, 1.15, 3.60],
    )

    p_res = doc.add_paragraph()
    p_res.paragraph_format.space_before = Pt(18)
    p_res.paragraph_format.space_after = Pt(4)
    p_res.paragraph_format.line_spacing = 1.3
    ppr_res = p_res._p.get_or_add_pPr()
    ppr_res.append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="F1F5F9"/>'))
    ppr_res.append(
        parse_xml(
            f'<w:pBdr {nsdecls("w")}>'
            '<w:left w:val="single" w:sz="18" w:space="8" w:color="1F5A8A"/>'
            '<w:top w:val="single" w:sz="4" w:space="6" w:color="CBD5E0"/>'
            '<w:bottom w:val="single" w:sz="4" w:space="6" w:color="CBD5E0"/>'
            '<w:right w:val="single" w:sz="4" w:space="8" w:color="CBD5E0"/>'
            "</w:pBdr>"
        )
    )
    r_r1 = p_res.add_run("Alcance del compilado:\n")
    r_r1.bold = True
    r_r1.font.name = FUENTE_TEXTO
    r_r1.font.size = Pt(10)
    r_r1.font.color.rgb = COLOR_AZUL_OSCURO

    r_r2 = p_res.add_run(
        f"Este documento reúne de forma íntegra y verbatim los {total_archivos} archivos de código fuente y "
        f"configuración del repositorio ({total_lineas:,} líneas reales leídas directamente desde el disco, sin "
        "resúmenes ni omisiones). Se excluyen artefactos generados, datos y carpetas de entorno "
        "(venv/, .git/, output/, docs/, web/data.json y data/*.csv)."
    )
    r_r2.font.name = FUENTE_TEXTO
    r_r2.font.size = Pt(9.5)
    r_r2.font.color.rgb = COLOR_NEGRO

    p_pie = doc.add_paragraph()
    p_pie.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_pie.paragraph_format.space_before = Pt(28)
    r_pie = p_pie.add_run("Santa Cruz de la Sierra, Bolivia · Gestión 2026")
    r_pie.font.name = FUENTE_TEXTO
    r_pie.font.size = Pt(10)
    r_pie.font.color.rgb = COLOR_GRIS


def _construir_indice(doc: Document, archivos: list[dict]) -> None:
    """Construye el índice general con la ruta exacta y líneas de cada archivo."""
    p_tit = doc.add_paragraph()
    p_tit.paragraph_format.page_break_before = True
    p_tit.paragraph_format.space_before = Pt(4)
    p_tit.paragraph_format.space_after = Pt(6)
    p_tit.paragraph_format.keep_with_next = True
    r_tit = p_tit.add_run("Índice de Archivos de Código y Configuración")
    r_tit.bold = True
    r_tit.font.name = FUENTE_TEXTO
    r_tit.font.size = Pt(14)
    r_tit.font.color.rgb = COLOR_AZUL_OSCURO

    p_desc = doc.add_paragraph()
    p_desc.paragraph_format.space_after = Pt(8)
    p_desc.paragraph_format.keep_with_next = True
    r_d = p_desc.add_run(
        "Listado ordenado de todos los archivos incluidos verbatim a continuación, con su ruta exacta "
        "en el repositorio y su conteo exacto de líneas:"
    )
    r_d.font.name = FUENTE_TEXTO
    r_d.font.size = Pt(9.5)
    r_d.font.color.rgb = COLOR_GRIS

    filas = [
        [f"{idx:02d}", a["ruta_rel"], a["descripcion"], f"{a['num_lineas']:,}"]
        for idx, a in enumerate(archivos, start=1)
    ]
    total_lineas = sum(a["num_lineas"] for a in archivos)
    filas.append(["—", "TOTAL GENERAL", f"{len(archivos)} archivos incluidos verbatim", f"{total_lineas:,}"])

    _agregar_tabla_estilizada(
        doc,
        ["N.°", "Ruta exacta del archivo", "Descripción / Propósito", "Líneas"],
        filas,
        [0.45, 2.55, 3.65, 0.75],
        alineaciones_col=[
            WD_ALIGN_PARAGRAPH.CENTER,
            WD_ALIGN_PARAGRAPH.LEFT,
            WD_ALIGN_PARAGRAPH.LEFT,
            WD_ALIGN_PARAGRAPH.RIGHT,
        ],
        ultima_fila_total=True,
    )


def _agregar_archivo_codigo(doc: Document, indice: int, total: int, archivo: dict) -> None:
    """Agrega un archivo completo con encabezado de ruta y numeración de líneas verbatim."""
    ruta_rel = archivo["ruta_rel"]
    descripcion = archivo["descripcion"]
    lineas = archivo["lineas"]
    num_lineas = archivo["num_lineas"]

    # Encabezado de archivo en barra azul oscura (inicia página nueva sin dejar blancos)
    p_hdr = doc.add_paragraph()
    p_hdr.paragraph_format.page_break_before = True
    p_hdr.paragraph_format.space_before = Pt(0)
    p_hdr.paragraph_format.space_after = Pt(2)
    p_hdr.paragraph_format.keep_with_next = True
    ppr = p_hdr._p.get_or_add_pPr()
    ppr.append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="153E60"/>'))
    ppr.append(
        parse_xml(
            f'<w:pBdr {nsdecls("w")}>'
            '<w:top w:val="single" w:sz="6" w:space="5" w:color="153E60"/>'
            '<w:bottom w:val="single" w:sz="6" w:space="5" w:color="153E60"/>'
            '<w:left w:val="single" w:sz="12" w:space="6" w:color="153E60"/>'
            '<w:right w:val="single" w:sz="6" w:space="6" w:color="153E60"/>'
            "</w:pBdr>"
        )
    )
    r_idx = p_hdr.add_run(f"[{indice:02d}/{total:02d}]  ")
    r_idx.bold = True
    r_idx.font.name = FUENTE_CODIGO
    r_idx.font.size = Pt(10.5)
    r_idx.font.color.rgb = RGBColor(0x93, 0xC5, 0xFD)

    r_ruta = p_hdr.add_run(ruta_rel)
    r_ruta.bold = True
    r_ruta.font.name = FUENTE_CODIGO
    r_ruta.font.size = Pt(11)
    r_ruta.font.color.rgb = COLOR_BLANCO

    # Sub-barra informativa con descripción y conteo exacto de líneas
    p_meta = doc.add_paragraph()
    p_meta.paragraph_format.space_before = Pt(0)
    p_meta.paragraph_format.space_after = Pt(6)
    p_meta.paragraph_format.keep_with_next = True
    ppr_meta = p_meta._p.get_or_add_pPr()
    ppr_meta.append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="E6EFF7"/>'))
    ppr_meta.append(
        parse_xml(
            f'<w:pBdr {nsdecls("w")}>'
            '<w:left w:val="single" w:sz="18" w:space="6" w:color="1F5A8A"/>'
            '<w:bottom w:val="single" w:sz="4" w:space="3" w:color="CBD5E0"/>'
            '<w:right w:val="single" w:sz="4" w:space="4" w:color="CBD5E0"/>'
            "</w:pBdr>"
        )
    )
    r_meta = p_meta.add_run(f"{descripcion}   ·   {num_lineas} líneas (UTF-8, verbatim)")
    r_meta.font.name = FUENTE_TEXTO
    r_meta.font.size = Pt(8.5)
    r_meta.font.color.rgb = COLOR_AZUL_OSCURO

    # Cada línea del archivo como párrafo monoespaciado de 8.5 pt con su número de línea
    estilo_cod = doc.styles["CodigoFuente"]
    for n, linea in enumerate(lineas, start=1):
        p_lin = doc.add_paragraph(style=estilo_cod)
        r_num = p_lin.add_run(f"{n:4d} | ")
        r_num.font.name = FUENTE_CODIGO
        r_num.font.size = Pt(8.5)
        r_num.font.color.rgb = COLOR_LINEA_NUM

        if linea:
            r_cod = p_lin.add_run(linea)
            r_cod.font.name = FUENTE_CODIGO
            r_cod.font.size = Pt(8.5)
            r_cod.font.color.rgb = COLOR_NEGRO


def main() -> None:
    archivos = _cargar_archivos_desde_disco()
    total_archivos = len(archivos)
    total_lineas = sum(a["num_lineas"] for a in archivos)

    doc = _configurar_documento()
    _construir_caratula(doc, archivos)
    _construir_indice(doc, archivos)

    for idx, archivo in enumerate(archivos, start=1):
        _agregar_archivo_codigo(doc, idx, total_archivos, archivo)

    DIR_DOCS.mkdir(parents=True, exist_ok=True)
    doc.save(RUTA_DOCX)
    print(f"DOCX generado: {RUTA_DOCX} ({total_archivos} archivos, {total_lineas} líneas)")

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
    print(f"PDF exportado: {RUTA_PDF}")


if __name__ == "__main__":
    main()
