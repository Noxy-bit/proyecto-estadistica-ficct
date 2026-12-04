"""
Convierte docs/guia_defensa_4_integrantes.md a un documento limpio en formato
DOCX (docs/Guia_Defensa_4_Integrantes.docx) y lo exporta a PDF
(docs/Guia_Defensa_4_Integrantes.pdf) con LibreOffice.

Uso:
    ./venv/bin/python scripts/exportar_guia_pdf.py
"""

from pathlib import Path
import re
import subprocess
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

RUTA_BASE = Path(__file__).resolve().parent.parent
RUTA_MD = RUTA_BASE / "docs" / "guia_defensa_4_integrantes.md"
RUTA_DOCX = RUTA_BASE / "docs" / "Guia_Defensa_4_Integrantes.docx"
DIR_DOCS = RUTA_BASE / "docs"

FUENTE_TEXTO = "DejaVu Sans"
FUENTE_CODIGO = "DejaVu Sans Mono"
COLOR_AZUL = RGBColor(0x1F, 0x5A, 0x8A)
COLOR_AZUL_OSCURO = RGBColor(0x15, 0x3E, 0x60)
COLOR_GRIS = RGBColor(0x4A, 0x55, 0x68)
COLOR_NEGRO = RGBColor(0x1A, 0x20, 0x2C)


def _limpiar_latex(texto: str) -> str:
    """Convierte expresiones LaTeX simples del Markdown a notación Unicode limpia."""
    reemplazos = [
        (r"\\implies", "⇒"),
        (r"\\approx", "≈"),
        (r"\\cdot", "·"),
        (r"\\times", "×"),
        (r"\\cap", "∩"),
        (r"\\cup", "∪"),
        (r"\\sum_\{j=1\}\^\{i\}", "Σ(j=1..i)"),
        (r"\\sum", "Σ"),
        (r"\\bar\{x\}", "x̄"),
        (r"\\bar\{y\}", "ȳ"),
        (r"\\hat\{Y\}", "Ŷ"),
        (r"\\log_\{10\}", "log₁₀"),
        (r"\\lceil\s*(.*?)\s*\\rceil", r"⌈\1⌉"),
        (r"\\text\{([^}]*)\}", r"\1"),
        (r"\\quad", "   "),
        (r"\\qquad", "     "),
        (r"x_\{\\max\}", "x_max"),
        (r"x_\{\\min\}", "x_min"),
        (r"F_\{i-1\}", "Fᵢ₋₁"),
        (r"fr_i", "frᵢ"),
        (r"f_i", "fᵢ"),
        (r"f_j", "fⱼ"),
        (r"F_i", "Fᵢ"),
        (r"PM_i", "PMᵢ"),
        (r"L_i", "Lᵢ"),
        (r"L_s", "Lₛ"),
        (r"Q_k", "Qₖ"),
        (r"Q_1", "Q₁"),
        (r"Q_2", "Q₂"),
        (r"Q_3", "Q₃"),
        (r"As_2", "As₂"),
        (r"S_\{xy\}", "Sₓᵧ"),
        (r"S_x", "Sₓ"),
        (r"S_y", "Sᵧ"),
        (r"x_i", "xᵢ"),
        (r"y_i", "yᵢ"),
        (r"A\^c", "Aᶜ"),
        (r"S\^2", "S²"),
        (r"\\frac\{([^}]*)\}\{([^}]*)\}", r"(\1) / (\2)"),
    ]

    # Manejo especial para fracciones anidadas comunes en Q_k
    texto = texto.replace(
        r"\frac{\frac{k \cdot n}{4} - F_{i-1}}{f_i}",
        "[(k·n / 4) − Fᵢ₋₁] / fᵢ",
    )
    texto = texto.replace(
        r"\frac{\sum (x_i - \bar{x})(y_i - \bar{y})}{\sum (x_i - \bar{x})^2}",
        "Σ(xᵢ − x̄)(yᵢ − ȳ) / Σ(xᵢ − x̄)²",
    )
    texto = texto.replace(r"(x_i - \bar{x})^2", "(xᵢ − x̄)²")
    texto = texto.replace(r"\sum (x_i - \bar{x})^2", "Σ(xᵢ − x̄)²")
    texto = texto.replace(r"\sqrt{S^2}", "√(S²)")

    for patron, rep in reemplazos:
        texto = re.sub(patron, rep, texto)

    texto = texto.replace("$$", "").replace("$", "")
    return re.sub(r"\s{2,}", " ", texto).strip()


def _agregar_runs_formateados(parrafo, texto: str, tamano: float = 10.5) -> None:
    """Renderiza **negrita**, *cursiva* y `código` dentro de un párrafo."""
    texto = _limpiar_latex(texto)
    patron = re.compile(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)")
    partes = patron.split(texto)
    for parte in partes:
        if not parte:
            continue
        if parte.startswith("**") and parte.endswith("**"):
            r = parrafo.add_run(parte[2:-2])
            r.bold = True
            r.font.name = FUENTE_TEXTO
            r.font.size = Pt(tamano)
        elif parte.startswith("*") and parte.endswith("*"):
            r = parrafo.add_run(parte[1:-1])
            r.italic = True
            r.font.name = FUENTE_TEXTO
            r.font.size = Pt(tamano)
        elif parte.startswith("`") and parte.endswith("`"):
            r = parrafo.add_run(parte[1:-1])
            r.font.name = FUENTE_CODIGO
            r.font.size = Pt(tamano - 0.5)
            r.font.color.rgb = COLOR_AZUL_OSCURO
        else:
            r = parrafo.add_run(parte)
            r.font.name = FUENTE_TEXTO
            r.font.size = Pt(tamano)


def _configurar_documento() -> Document:
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Inches(8.5)
    sec.page_height = Inches(11.0)
    sec.top_margin = Inches(0.75)
    sec.bottom_margin = Inches(0.75)
    sec.left_margin = Inches(0.75)
    sec.right_margin = Inches(0.75)
    sec.different_first_page_header_footer = True

    normal = doc.styles["Normal"]
    normal.font.name = FUENTE_TEXTO
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = COLOR_NEGRO
    normal.paragraph_format.line_spacing = 1.28
    normal.paragraph_format.space_after = Pt(4)

    hdr = sec.header.paragraphs[0]
    hdr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    rh = hdr.add_run("Guía de Estudio y Defensa · MAT 202 (FICCT - UAGRM)  |  Pág. ")
    rh.font.name = FUENTE_TEXTO
    rh.font.size = Pt(8.5)
    rh.font.color.rgb = COLOR_GRIS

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


def _agregar_tabla_md(doc: Document, lineas_tabla: list[str]) -> None:
    filas_raw = []
    for ln in lineas_tabla:
        celdas = [c.strip() for c in ln.strip().strip("|").split("|")]
        # Saltar fila separadora | :--- | :--- |
        if all(re.match(r"^:?-{2,}:?$", c) for c in celdas):
            continue
        filas_raw.append([_limpiar_latex(c.replace("**", "").replace("`", "")) for c in celdas])

    if not filas_raw:
        return

    encabezados = filas_raw[0]
    filas = filas_raw[1:]
    anchos = [1.85, 0.95, 1.15, 3.05] if len(encabezados) == 4 else [7.0 / len(encabezados)] * len(encabezados)

    tabla = doc.add_table(rows=len(filas) + 1, cols=len(encabezados))
    tabla.alignment = WD_TABLE_ALIGNMENT.CENTER
    tabla.autofit = False

    tbl_pr = tabla._tbl.tblPr
    tbl_pr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="6" w:space="0" w:color="CBD5E0"/>'
        '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="CBD5E0"/>'
        '<w:left w:val="none"/><w:right w:val="none"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
        '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
        '</w:tblBorders>'
    ))

    for j, h in enumerate(encabezados):
        celda = tabla.rows[0].cells[j]
        celda.width = Inches(anchos[j])
        celda.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        celda._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="1F5A8A"/>'))
        p = celda.paragraphs[0]
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(h)
        r.bold = True
        r.font.name = FUENTE_TEXTO
        r.font.size = Pt(9.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    for i, fila in enumerate(filas):
        tabla.rows[i + 1]._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        fill = "F7FAFC" if i % 2 == 1 else "FFFFFF"
        for j, val in enumerate(fila):
            celda = tabla.rows[i + 1].cells[j]
            celda.width = Inches(anchos[j])
            celda.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            celda._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill}"/>'))
            p = celda.paragraphs[0]
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.space_after = Pt(3)
            r = p.add_run(val)
            r.bold = (j == 0)
            r.font.name = FUENTE_TEXTO
            r.font.size = Pt(9.2)

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_after = Pt(4)


def main() -> None:
    if not RUTA_MD.exists():
        raise FileNotFoundError(f"No existe {RUTA_MD}")

    lineas = RUTA_MD.read_text(encoding="utf-8").splitlines()
    doc = _configurar_documento()

    i = 0
    while i < len(lineas):
        linea = lineas[i].rstrip()
        stripped = linea.strip()

        if not stripped:
            i += 1
            continue

        # Separador horizontal
        if stripped == "---":
            p_hr = doc.add_paragraph()
            p_hr.paragraph_format.space_before = Pt(2)
            p_hr.paragraph_format.space_after = Pt(4)
            pPr = p_hr._p.get_or_add_pPr()
            pPr.append(parse_xml(
                f'<w:pBdr {nsdecls("w")}>'
                '<w:bottom w:val="single" w:sz="6" w:space="1" w:color="CBD5E0"/>'
                '</w:pBdr>'
            ))
            i += 1
            continue

        # Tablas Markdown
        if stripped.startswith("|"):
            bloque_tabla = []
            while i < len(lineas) and lineas[i].strip().startswith("|"):
                bloque_tabla.append(lineas[i])
                i += 1
            _agregar_tabla_md(doc, bloque_tabla)
            continue

        # Bloques de ecuación $$ ... $$
        if stripped.startswith("$$") and stripped.endswith("$$"):
            p_eq = doc.add_paragraph()
            p_eq.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_eq.paragraph_format.space_before = Pt(3)
            p_eq.paragraph_format.space_after = Pt(5)
            r_eq = p_eq.add_run(_limpiar_latex(stripped))
            r_eq.bold = True
            r_eq.font.name = FUENTE_TEXTO
            r_eq.font.size = Pt(10.5)
            r_eq.font.color.rgb = COLOR_AZUL_OSCURO
            i += 1
            continue

        # Encabezados
        if stripped.startswith("# "):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(8)
            r = p.add_run(stripped[2:].strip())
            r.bold = True
            r.font.name = FUENTE_TEXTO
            r.font.size = Pt(16)
            r.font.color.rgb = COLOR_AZUL_OSCURO
            i += 1
            continue

        if stripped.startswith("## "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.keep_with_next = True
            r = p.add_run(_limpiar_latex(stripped[3:].strip()))
            r.bold = True
            r.font.name = FUENTE_TEXTO
            r.font.size = Pt(13)
            r.font.color.rgb = COLOR_AZUL
            i += 1
            continue

        if stripped.startswith("### "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(7)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.keep_with_next = True
            r = p.add_run(_limpiar_latex(stripped[4:].strip()))
            r.bold = True
            r.font.name = FUENTE_TEXTO
            r.font.size = Pt(11)
            r.font.color.rgb = COLOR_AZUL_OSCURO
            i += 1
            continue

        # Viñetas
        if stripped.startswith("- "):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.28)
            p.paragraph_format.first_line_indent = Inches(-0.14)
            p.paragraph_format.space_after = Pt(3)
            r_bul = p.add_run("• ")
            r_bul.bold = True
            r_bul.font.name = FUENTE_TEXTO
            r_bul.font.color.rgb = COLOR_AZUL
            _agregar_runs_formateados(p, stripped[2:].strip(), tamano=10.2)
            i += 1
            continue

        # Lista numerada o respuesta indentada
        if re.match(r"^\d+\.\s+", stripped):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.22)
            p.paragraph_format.space_after = Pt(3)
            if "*Respuesta:*" in (lineas[i + 1] if i + 1 < len(lineas) else ""):
                p.paragraph_format.keep_with_next = True
            _agregar_runs_formateados(p, stripped, tamano=10.2)
            i += 1
            continue

        if linea.startswith("   ") and stripped.startswith("*Respuesta:*"):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.42)
            p.paragraph_format.space_after = Pt(5)
            _agregar_runs_formateados(p, stripped, tamano=10.0)
            i += 1
            continue

        # Párrafo normal
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(4)
        _agregar_runs_formateados(p, stripped, tamano=10.5)
        i += 1

    RUTA_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc.save(RUTA_DOCX)
    print(f"DOCX generado correctamente: {RUTA_DOCX}")

    subprocess.run(
        [
            "libreoffice",
            "--headless",
            "--convert-to",
            "pdf",
            "--outdir",
            str(DIR_DOCS),
            str(RUTA_DOCX),
        ],
        check=True,
    )
    print(f"PDF exportado correctamente: {RUTA_DOCX.with_suffix('.pdf')}")


if __name__ == "__main__":
    main()
