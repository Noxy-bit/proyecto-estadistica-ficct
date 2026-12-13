#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Genera el informe final APA 7 listo para empastar (DOCX y PDF) usando únicamente
las salidas verificadas del corte oficial n = 31.

Dependencias: python-docx, pandas, matplotlib, pillow, qrcode[pil], opencv-python-headless,
cairosvg y LibreOffice para la exportación a PDF.
"""

from pathlib import Path
import math
import re
import subprocess
import sys

import cv2
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import qrcode
from qrcode.constants import ERROR_CORRECT_H
from PIL import Image, ImageDraw, ImageFont
import cairosvg

from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[1]
FINAL_DIR = ROOT / "informe_final"
FIG_DIR = FINAL_DIR / "figuras"
TABLAS = ROOT / "salidas_verificadas" / "tablas"
GRAFICOS = ROOT / "salidas_verificadas" / "graficos"
ASSETS = ROOT / "assets"
DOCX_PATH = FINAL_DIR / "Informe_Final_Transporte_FICCT_MAT202_SC.docx"
PDF_PATH = FINAL_DIR / "Informe_Final_Transporte_FICCT_MAT202_SC.pdf"
QR_PATH = ASSETS / "qr_repo_github.png"
REPO_URL = "https://github.com/Noxy-bit/proyecto-estadistica-ficct"
FONT = "Times New Roman"

FIG_DIR.mkdir(parents=True, exist_ok=True)


def fmt(x, dec=2):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "—"
    try:
        v = float(x)
    except Exception:
        return str(x)
    return f"{v:.{dec}f}".replace(".", ",")


def fmt0(x):
    try:
        return str(int(float(x)))
    except Exception:
        return str(x)


def fmt_p(x):
    v = float(x)
    if v < 0.001:
        mant, exp = f"{v:.2e}".split("e")
        sup = str(int(exp)).translate(str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻"))
        return f"{mant.replace('.', ',')} × 10{sup}"
    return fmt(v, 3)


def cargar_csv(nombre, **kwargs):
    return pd.read_csv(TABLAS / nombre, **kwargs)


def generar_flujo_datos():
    out = FIG_DIR / "flujo_datos.png"
    fig, ax = plt.subplots(figsize=(6.3, 2.35), dpi=300)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3)
    ax.axis("off")
    pasos = [
        (0.55, "Google Forms", "recolección de\nrespuestas"),
        (3.05, "CSV", "respaldo original\nn = 31"),
        (5.55, "R + stats", "limpieza, tablas\ny modelos"),
        (8.05, "Shiny", "reproducción e\ninterfaz interactiva"),
    ]
    for x, titulo, detalle in pasos:
        caja = FancyBboxPatch((x, 0.55), 1.55, 1.85,
                              boxstyle="round,pad=0.08,rounding_size=0.12",
                              linewidth=1.4, edgecolor="#222222", facecolor="#F3F6F8")
        ax.add_patch(caja)
        ax.text(x + 0.775, 1.92, titulo, ha="center", va="center", fontsize=8.7,
                fontweight="bold", color="#111111")
        ax.text(x + 0.775, 1.17, detalle, ha="center", va="center", fontsize=7.8,
                color="#333333", linespacing=1.35)
    for x in [2.18, 4.68, 7.18]:
        ax.add_patch(FancyArrowPatch((x, 1.48), (x + 0.72, 1.48), arrowstyle="-|>",
                                     mutation_scale=14, linewidth=1.3, color="#222222"))
    ax.text(5, 0.22, "Trazabilidad del corte oficial: cada tabla y figura proviene del CSV verificado.",
            ha="center", va="center", fontsize=7.3, color="#444444")
    fig.tight_layout(pad=0.25)
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return out


def generar_qr():
    """Genera QR 1000×1000, ECC H, con la marca GitHub centrada, y valida lectura."""
    qr = qrcode.QRCode(error_correction=ERROR_CORRECT_H, border=4, box_size=20)
    qr.add_data(REPO_URL)
    qr.make(fit=True)
    matrix = qr.get_matrix()
    modules = len(matrix)
    box = 20
    size = modules * box
    canvas_side = 1000
    margin = (canvas_side - size) // 2
    img = Image.new("RGB", (canvas_side, canvas_side), "white")
    draw = ImageDraw.Draw(img)
    for r, row in enumerate(matrix):
        for c, dark in enumerate(row):
            if dark:
                x0 = margin + c * box
                y0 = margin + r * box
                draw.rectangle((x0, y0, x0 + box - 1, y0 + box - 1), fill="black")

    center = canvas_side // 2
    circle_r = 108
    draw.ellipse((center - circle_r, center - circle_r, center + circle_r, center + circle_r),
                 fill="white", outline="#D0D7DE", width=5)

    github_path = (
        "M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 "
        "0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 "
        "3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 "
        "1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 "
        "0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 "
        "1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 "
        "2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 "
        "2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12"
    )
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path fill="#24292F" d="{github_path}"/></svg>'
    logo_tmp = FIG_DIR / "_github_mark.png"
    cairosvg.svg2png(bytestring=svg.encode("utf-8"), write_to=str(logo_tmp), output_width=150, output_height=150)
    logo = Image.open(logo_tmp).convert("RGBA")
    img.paste(logo, (center - 75, center - 75), logo)
    img.save(QR_PATH, optimize=True)
    logo_tmp.unlink(missing_ok=True)

    arr = cv2.imread(str(QR_PATH))
    detector = cv2.QRCodeDetector()
    value, _, _ = detector.detectAndDecode(arr)
    if value != REPO_URL:
        raise RuntimeError(f"El QR no validó correctamente. Decodificado: {value!r}")
    print(f"QR validado: {value}")
    return QR_PATH


def generar_consola_r():
    """Renderiza la salida verificada real de Rscript como imagen nítida para el Anexo A."""
    txt_path = FIG_DIR / "r_consola_salida.txt"
    out = FIG_DIR / "r_consola_verificada.png"
    raw_lines = txt_path.read_text(encoding="utf-8").splitlines()
    # Filtrar ruta temporal larga manteniendo la trazabilidad limpia
    lines = ["$ Rscript -e 'r <- completar_analisis(analizar_encuesta(\"datos/encuesta_original_31.csv\"))'"]
    for ln in raw_lines:
        if ln.startswith(("TABLAS Y TEXTO:", "GRAFICOS:")):
            prefix, val = ln.split(":", 1)
            parts = val.strip().split("/")
            lines.append(f"{prefix}: /tmp/test_n31/{'/'.join(parts[-2:])}")
        else:
            lines.append(ln)

    font_mono = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 22)
    font_hdr = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 22)
    pad_x, pad_y = 38, 30
    line_h = 31
    w = 1720
    h = 74 + pad_y * 2 + line_h * len(lines)
    img = Image.new("RGB", (w, h), (30, 35, 42))
    draw = ImageDraw.Draw(img)
    # Barra superior de ventana
    draw.rectangle([0, 0, w, 58], fill=(22, 26, 32))
    draw.line([(0, 58), (w, 58)], fill=(58, 66, 78), width=2)
    for idx, col in enumerate(((205, 92, 92), (218, 165, 32), (82, 168, 118))):
        cx = 34 + idx * 28
        draw.ellipse([cx - 8, 21, cx + 8, 37], fill=col)
    draw.text((130, 17), "Terminal — Rscript verificacion oficial corte n = 31", fill=(214, 220, 228), font=font_hdr)

    y = 58 + pad_y
    for i, ln in enumerate(lines):
        if i == 0:
            col = (196, 152, 118)
        elif ln.startswith(("ANALISIS EJECUTADO", "=== ")):
            col = (255, 255, 255)
        else:
            col = (224, 228, 234)
        draw.text((pad_x, y), ln, fill=col, font=font_hdr if i == 0 or ln.startswith(("ANALISIS", "===")) else font_mono)
        y += line_h
    img.save(out, dpi=(300, 300))
    return out


def set_cell_margins(cell, top=60, start=80, bottom=60, end=80):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcMar = tcPr.first_child_found_in("w:tcMar")
    if tcMar is None:
        tcMar = OxmlElement("w:tcMar")
        tcPr.append(tcMar)
    for m, v in [("top", top), ("start", start), ("bottom", bottom), ("end", end)]:
        node = tcMar.find(qn("w:" + m))
        if node is None:
            node = OxmlElement("w:" + m)
            tcMar.append(node)
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")


def set_repeat_table_header(row):
    trPr = row._tr.get_or_add_trPr()
    tblHeader = OxmlElement("w:tblHeader")
    tblHeader.set(qn("w:val"), "true")
    trPr.append(tblHeader)


def prevent_row_split(row):
    trPr = row._tr.get_or_add_trPr()
    cant = OxmlElement("w:cantSplit")
    trPr.append(cant)


def set_table_borders(table):
    tblPr = table._tbl.tblPr
    borders = tblPr.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tblPr.append(borders)
    specs = {
        "top": ("single", "12", "000000"),
        "bottom": ("single", "12", "000000"),
        "insideH": ("single", "4", "BFBFBF"),
        "left": ("nil", "0", "auto"),
        "right": ("nil", "0", "auto"),
        "insideV": ("nil", "0", "auto"),
    }
    for edge, (val, sz, color) in specs.items():
        el = borders.find(qn("w:" + edge))
        if el is None:
            el = OxmlElement("w:" + edge)
            borders.append(el)
        el.set(qn("w:val"), val)
        el.set(qn("w:sz"), sz)
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)


def set_run_font(run, size=12, bold=None, italic=None, font=FONT, color_rgb=None):
    run.font.name = font
    run._element.rPr.rFonts.set(qn("w:eastAsia"), font)
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color_rgb is not None:
        run.font.color.rgb = color_rgb


def para_text(paragraph, text, size=12, bold=False, italic=False, color_rgb=None):
    run = paragraph.add_run(text)
    set_run_font(run, size=size, bold=bold, italic=italic, color_rgb=color_rgb)
    return run


def set_section_page_borders(section, border_val=None, color=None, space=18):
    """Aplica o desactiva w:pgBorders en una sección específica respetando el orden OOXML."""
    sectPr = section._sectPr
    existing = sectPr.find(qn("w:pgBorders"))
    if existing is not None:
        sectPr.remove(existing)
    pgBorders = OxmlElement("w:pgBorders")
    if border_val and color:
        pgBorders.set(qn("w:offsetFrom"), "text")
        for edge in ("top", "left", "bottom", "right"):
            el = OxmlElement(f"w:{edge}")
            el.set(qn("w:val"), border_val)
            el.set(qn("w:sz"), "6")
            el.set(qn("w:space"), str(space))
            el.set(qn("w:color"), color)
            pgBorders.append(el)
    else:
        for edge in ("top", "left", "bottom", "right"):
            el = OxmlElement(f"w:{edge}")
            el.set(qn("w:val"), "none")
            pgBorders.append(el)
    # Insertar justo después de pgMar (o pgSz) para cumplir el esquema OOXML
    pgMar = sectPr.find(qn("w:pgMar"))
    if pgMar is not None:
        pgMar.addnext(pgBorders)
    else:
        sectPr.append(pgBorders)


def add_page_field(paragraph, size=10, color_rgb=RGBColor(0x1F, 0x29, 0x37)):
    run = paragraph.add_run()
    set_run_font(run, size, color_rgb=color_rgb)
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_end)


def configurar_documento():
    doc = Document()
    sec0 = doc.sections[0]
    sec0.page_width = Cm(21.59)
    sec0.page_height = Cm(27.94)
    sec0.top_margin = Cm(2.2)
    sec0.bottom_margin = Cm(2.2)
    sec0.right_margin = Cm(2.54)
    sec0.left_margin = Cm(3.5)
    sec0.header_distance = Cm(1.27)
    sec0.footer_distance = Cm(1.27)
    sec0.different_first_page_header_footer = False
    set_section_page_borders(sec0, border_val="double", color="1B365D", space=16)

    styles = doc.styles
    for name in ["Normal", "Heading 1", "Heading 2", "Heading 3", "Title"]:
        st = styles[name]
        st.font.name = FONT
        st.font.size = Pt(12)
        st._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
        st.paragraph_format.widow_control = True
    normal = styles["Normal"]
    normal.paragraph_format.line_spacing = 2
    normal.paragraph_format.space_after = Pt(0)
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.widow_control = True

    styles["Heading 1"].font.bold = True
    styles["Heading 1"].font.size = Pt(12)
    styles["Heading 1"].font.color.rgb = RGBColor(0, 0, 0)
    styles["Heading 1"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    styles["Heading 1"].paragraph_format.space_before = Pt(14)
    styles["Heading 1"].paragraph_format.space_after = Pt(4)
    styles["Heading 1"].paragraph_format.line_spacing = 2
    styles["Heading 1"].paragraph_format.keep_with_next = True
    styles["Heading 1"].paragraph_format.keep_together = True
    styles["Heading 1"].paragraph_format.widow_control = True

    styles["Heading 2"].font.bold = True
    styles["Heading 2"].font.size = Pt(12)
    styles["Heading 2"].font.color.rgb = RGBColor(0, 0, 0)
    styles["Heading 2"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    styles["Heading 2"].paragraph_format.space_before = Pt(12)
    styles["Heading 2"].paragraph_format.space_after = Pt(0)
    styles["Heading 2"].paragraph_format.line_spacing = 2
    styles["Heading 2"].paragraph_format.keep_with_next = True
    styles["Heading 2"].paragraph_format.keep_together = True
    styles["Heading 2"].paragraph_format.widow_control = True

    styles["Heading 3"].font.bold = True
    styles["Heading 3"].font.color.rgb = RGBColor(0, 0, 0)
    styles["Heading 3"].font.italic = True
    styles["Heading 3"].font.size = Pt(12)
    styles["Heading 3"].paragraph_format.space_before = Pt(8)
    styles["Heading 3"].paragraph_format.space_after = Pt(0)
    styles["Heading 3"].paragraph_format.line_spacing = 2
    styles["Heading 3"].paragraph_format.keep_with_next = True
    styles["Heading 3"].paragraph_format.keep_together = True
    styles["Heading 3"].paragraph_format.widow_control = True

    return doc


def add_body(doc, text, indent=True, align=WD_ALIGN_PARAGRAPH.LEFT, keep_with_next=False):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.line_spacing = 2
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.widow_control = True
    p.paragraph_format.keep_with_next = keep_with_next
    if indent:
        p.paragraph_format.first_line_indent = Cm(1.27)
    para_text(p, text, 12)
    return p


def add_h1(doc, text, page_break=False):
    p = doc.add_heading(text, level=1)
    p.paragraph_format.page_break_before = page_break
    if page_break:
        p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.keep_together = True
    p.paragraph_format.widow_control = True
    return p


def add_h2(doc, text, page_break=False):
    p = doc.add_heading(text, level=2)
    p.paragraph_format.page_break_before = page_break
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.keep_together = True
    p.paragraph_format.widow_control = True
    return p


def add_h3(doc, text):
    p = doc.add_heading(text, level=3)
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.keep_together = True
    p.paragraph_format.widow_control = True
    return p


def add_equation(doc, text, keep_with_next=True):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = keep_with_next
    p.paragraph_format.keep_together = True
    p.paragraph_format.widow_control = True
    r = p.add_run(text)
    set_run_font(r, 12, italic=True, font="Cambria Math")
    return p


def add_note(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.keep_together = True
    p.paragraph_format.widow_control = True
    r = p.add_run("Nota. ")
    set_run_font(r, 9.5, italic=True)
    r2 = p.add_run(text)
    set_run_font(r2, 9.5)
    return p


def add_caption(doc, kind, number, title):
    p1 = doc.add_paragraph()
    p1.paragraph_format.line_spacing = 1.15
    p1.paragraph_format.space_before = Pt(6)
    p1.paragraph_format.space_after = Pt(0)
    p1.paragraph_format.keep_with_next = True
    p1.paragraph_format.keep_together = True
    p1.paragraph_format.widow_control = True
    para_text(p1, f"{kind} {number}", 12, bold=True)
    p2 = doc.add_paragraph()
    p2.paragraph_format.line_spacing = 1.15
    p2.paragraph_format.space_before = Pt(0)
    p2.paragraph_format.space_after = Pt(3)
    p2.paragraph_format.keep_with_next = True
    p2.paragraph_format.keep_together = True
    p2.paragraph_format.widow_control = True
    para_text(p2, title, 12, italic=True)
    return p1, p2


def write_cell(cell, text, size=9.5, bold=False, align=WD_ALIGN_PARAGRAPH.LEFT):
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    set_cell_margins(cell)
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.widow_control = True
    for r in list(p.runs):
        r._element.getparent().remove(r._element)
    r = p.add_run(str(text))
    set_run_font(r, size, bold=bold)


def keep_table_together(table, keep_all_rows=True):
    rows = table.rows if keep_all_rows else [table.rows[-1]]
    for row in rows:
        for cell in row.cells:
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.keep_with_next = True


def add_apa_table(doc, number, title, columns, rows, widths=None, note=None, font_size=9.5, keep_together=False):
    add_caption(doc, "Tabla", number, title)
    table = doc.add_table(rows=1, cols=len(columns))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    hdr = table.rows[0]
    set_repeat_table_header(hdr)
    prevent_row_split(hdr)
    for i, col in enumerate(columns):
        if widths:
            hdr.cells[i].width = Cm(widths[i])
        write_cell(hdr.cells[i], col, size=font_size, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    for rowdata in rows:
        row = table.add_row()
        prevent_row_split(row)
        for i, value in enumerate(rowdata):
            if widths:
                row.cells[i].width = Cm(widths[i])
            align = WD_ALIGN_PARAGRAPH.CENTER if len(str(value)) <= 12 else WD_ALIGN_PARAGRAPH.LEFT
            write_cell(row.cells[i], value, size=font_size, align=align)
    set_table_borders(table)
    if keep_together:
        keep_table_together(table, keep_all_rows=True)
    elif note:
        # Evita que la Nota quede huérfana sola en la página siguiente en tablas multipágina
        keep_table_together(table, keep_all_rows=False)
    if note:
        add_note(doc, note)
    else:
        sp = doc.add_paragraph()
        sp.paragraph_format.space_before = Pt(0)
        sp.paragraph_format.space_after = Pt(2)
        sp.paragraph_format.line_spacing = 1.15
    return table


def asegurar_imagen_docx(path: Path) -> Path:
    """Convierte JPEG externos (e.g., frames de ffmpeg) a PNG estándar compatible con python-docx."""
    if path.suffix.lower() in {".jpg", ".jpeg"}:
        out = FIG_DIR / f"{path.stem}.png"
        with Image.open(path) as im:
            im.convert("RGB").save(out, format="PNG")
        return out
    return path


def add_figure(doc, number, title, path, note, width_cm=14.8, force_page_break=False):
    cap1, cap2 = add_caption(doc, "Figura", number, title)
    if force_page_break:
        cap1.paragraph_format.page_break_before = True
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.keep_together = True
    p.paragraph_format.widow_control = True
    p.paragraph_format.line_spacing = 1
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(str(asegurar_imagen_docx(Path(path))), width=Cm(width_cm))
    add_note(doc, note)


def _set_cell_border(cell, **edges):
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = tcPr.first_child_found_in("w:tcBorders")
    if tcBorders is None:
        tcBorders = OxmlElement("w:tcBorders")
        tcPr.append(tcBorders)
    for edge, spec in edges.items():
        el = tcBorders.find(qn(f"w:{edge}"))
        if el is None:
            el = OxmlElement(f"w:{edge}")
            tcBorders.append(el)
        val, sz, color = spec
        el.set(qn("w:val"), val)
        el.set(qn("w:sz"), str(sz))
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)


def _add_hr_rule(doc, width_cm, color_hex, sz=10, before=8, after=8):
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    cell = t.rows[0].cells[0]
    cell.width = Cm(width_cm)
    set_cell_margins(cell, top=0, start=0, bottom=0, end=0)
    _set_cell_border(
        cell,
        top=("nil", 0, "auto"),
        left=("nil", 0, "auto"),
        right=("nil", 0, "auto"),
        bottom=("single", sz, color_hex),
    )
    p = cell.paragraphs[0]
    p.paragraph_format.line_spacing = 1
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    p.add_run("").font.size = Pt(1)


def portada(doc):
    NAVY = RGBColor(0x1B, 0x36, 0x5D)
    DARK = RGBColor(0x11, 0x18, 0x27)
    BODY_C = RGBColor(0x1F, 0x29, 0x37)
    MUTED = RGBColor(0x4B, 0x55, 0x63)
    LIGHT_M = RGBColor(0x6B, 0x72, 0x80)

    def line(text, size=12, bold=False, before=0, after=0, italic=False, color=BODY_C):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_before = Pt(before)
        p.paragraph_format.space_after = Pt(after)
        p.paragraph_format.widow_control = True
        para_text(p, text, size, bold=bold, italic=italic, color_rgb=color)
        return p

    # 1. Encabezado institucional (sin carrera específica)
    line("UNIVERSIDAD AUTÓNOMA GABRIEL RENÉ MORENO", 14.5, True, before=10, after=4, color=NAVY)
    line("FACULTAD DE INGENIERÍA EN CIENCIAS DE LA COMPUTACIÓN Y TELECOMUNICACIONES", 11, True, after=8, color=BODY_C)
    _add_hr_rule(doc, width_cm=12.0, color_hex="1B365D", sz=10, before=0, after=2)

    # 2. Solo logo oficial FICCT al centro (sin logo UAGRM)
    p_logo = doc.add_paragraph()
    p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_logo.paragraph_format.line_spacing = 1
    p_logo.paragraph_format.space_before = Pt(18)
    p_logo.paragraph_format.space_after = Pt(16)
    p_logo.add_run().add_picture(str(ASSETS / "logo_ficct_blanco.png"), height=Cm(5.0))

    # 3. Bloque de título
    line("INFORME FINAL — CORTE OFICIAL n = 31", 10, True, before=2, after=5, color=LIGHT_M)
    line("TRANSPORTE ESTUDIANTIL EN LA FICCT–UAGRM", 15.5, True, after=5, color=DARK)
    line("Análisis descriptivo, probabilidades y dos modelos de regresión no lineal", 11, italic=True, after=7, color=MUTED)
    _add_hr_rule(doc, width_cm=6.5, color_hex="9CA3AF", sz=6, before=0, after=2)

    # Espaciador antes de la tabla institucional
    sp_mid = doc.add_paragraph()
    sp_mid.paragraph_format.line_spacing = 1
    sp_mid.paragraph_format.space_before = Pt(14)
    sp_mid.paragraph_format.space_after = Pt(0)

    # 4. Tabla estructurada institucional y equipo (3 columnas, sin bordes verticales)
    integrantes = [
        ("Saul Pedrazas Yepez", "Reg. 226017885"),
        ("Oscar Alejandro Nava Orihuela", "Reg. 226037215"),
        ("Matías Cesar Montaño Salamanca", "Reg. 226037150"),
        ("Fabricio Lupati Azurduy", "Reg. 226111652"),
    ]
    rows_meta = [
        ("MATERIA:", "Probabilidad y Estadística I — MAT 202"),
        ("GRUPO:", "SC"),
        ("DOCENTE:", "Ing. Diego Antequera Virhuez"),
    ]
    total_rows = len(rows_meta) + len(integrantes)
    t = doc.add_table(rows=total_rows, cols=3)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    col_widths = [Cm(3.5), Cm(7.9), Cm(3.5)]
    tblGrid = t._tbl.tblGrid
    for idx_c, gridCol in enumerate(tblGrid.iterchildren()):
        gridCol.set(qn("w:w"), str(int(col_widths[idx_c].twips)))
        t.columns[idx_c].width = col_widths[idx_c]

    def fmt_cover_cell(cell, text, size=10.5, bold=False, color=BODY_C, align=WD_ALIGN_PARAGRAPH.LEFT, top_pad=70, bot_pad=70):
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        set_cell_margins(cell, top=top_pad, start=70, bottom=bot_pad, end=70)
        p = cell.paragraphs[0]
        p.alignment = align
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        for r in list(p.runs):
            r._element.getparent().remove(r._element)
        para_text(p, text, size=size, bold=bold, color_rgb=color)

    for r_idx, (etiq, val) in enumerate(rows_meta):
        row = t.rows[r_idx]
        prevent_row_split(row)
        c0, c1, c2 = row.cells
        c0.width, c1.width, c2.width = col_widths
        c1.merge(c2)
        c1.width = col_widths[1] + col_widths[2]
        fmt_cover_cell(c0, etiq, size=10, bold=True, color=NAVY)
        fmt_cover_cell(c1, val, size=10.5, bold=False, color=BODY_C)
        top_b = ("single", 12, "1B365D") if r_idx == 0 else ("single", 4, "E5E7EB")
        bot_b = ("single", 4, "E5E7EB")
        for cell in (c0, c1):
            _set_cell_border(cell, top=top_b, bottom=bot_b, left=("nil", 0, "auto"), right=("nil", 0, "auto"))

    start_int = len(rows_meta)
    for k, (nombre, reg) in enumerate(integrantes):
        r_idx = start_int + k
        row = t.rows[r_idx]
        prevent_row_split(row)
        c0, c1, c2 = row.cells
        c0.width, c1.width, c2.width = col_widths
        fmt_cover_cell(c0, "INTEGRANTES:" if k == 0 else "", size=10, bold=True, color=NAVY, top_pad=75 if k == 0 else 45, bot_pad=45)
        fmt_cover_cell(c1, nombre, size=10.5, bold=False, color=BODY_C, top_pad=75 if k == 0 else 45, bot_pad=75 if k == len(integrantes) - 1 else 45)
        fmt_cover_cell(c2, reg, size=10.5, bold=False, color=MUTED, align=WD_ALIGN_PARAGRAPH.RIGHT, top_pad=75 if k == 0 else 45, bot_pad=75 if k == len(integrantes) - 1 else 45)
        top_b = ("single", 4, "E5E7EB") if k == 0 else ("nil", 0, "auto")
        bot_b = ("single", 12, "1B365D") if k == len(integrantes) - 1 else ("nil", 0, "auto")
        _set_cell_border(c1, top=top_b, bottom=bot_b, left=("nil", 0, "auto"), right=("nil", 0, "auto"))
        _set_cell_border(c2, top=top_b, bottom=bot_b, left=("nil", 0, "auto"), right=("nil", 0, "auto"))
        _set_cell_border(c0, top=("single", 4, "E5E7EB") if k == 0 else ("nil", 0, "auto"),
                         bottom=("single", 12, "1B365D") if k == len(integrantes) - 1 else ("nil", 0, "auto"),
                         left=("nil", 0, "auto"), right=("nil", 0, "auto"))

    # Unir verticalmente la etiqueta INTEGRANTES: alineada arriba
    lbl_cell = t.cell(start_int, 0)
    lbl_cell.merge(t.cell(total_rows - 1, 0))
    lbl_cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
    _set_cell_border(lbl_cell, top=("single", 4, "E5E7EB"), bottom=("single", 12, "1B365D"), left=("nil", 0, "auto"), right=("nil", 0, "auto"))

    # 5. Pie institucional anclado abajo al centro
    line("Santa Cruz de la Sierra – Bolivia", 11.5, True, before=44, after=3, color=BODY_C)
    line("Diciembre de 2026", 11, False, before=0, after=0, color=MUTED)

    # Salto de sección aislado: Sección 1 con marco institucional fino, encabezado y pie centrado desde pág. 2
    sec1 = doc.add_section(WD_SECTION.NEW_PAGE)
    sec1.page_width = Cm(21.59)
    sec1.page_height = Cm(27.94)
    sec1.top_margin = Cm(2.54)
    sec1.bottom_margin = Cm(2.54)
    sec1.right_margin = Cm(2.54)
    sec1.left_margin = Cm(3.5)
    sec1.header_distance = Cm(1.15)
    sec1.footer_distance = Cm(1.15)
    sec1.different_first_page_header_footer = False
    set_section_page_borders(sec1, border_val="single", color="1B365D", space=18)

    sec1.header.is_linked_to_previous = False
    sec1.footer.is_linked_to_previous = False

    # Encabezado institucional en tabla 2 columnas (alineación izquierda/derecha exacta) con línea inferior #CBD5E1
    hp0 = sec1.header.paragraphs[0]
    hp0._element.getparent().remove(hp0._element)
    htbl = sec1.header.add_table(rows=1, cols=2, width=Cm(15.55))
    htbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    htbl.autofit = False
    hw = [Cm(10.55), Cm(5.00)]
    for idx_c, gridCol in enumerate(htbl._tbl.tblGrid.iterchildren()):
        gridCol.set(qn("w:w"), str(int(hw[idx_c].twips)))
        htbl.columns[idx_c].width = hw[idx_c]
    hc0, hc1 = htbl.rows[0].cells
    hc0.width, hc1.width = hw
    for hc in (hc0, hc1):
        set_cell_margins(hc, top=0, start=0, bottom=55, end=0)
        _set_cell_border(hc, top=("nil", 0, "auto"), left=("nil", 0, "auto"), right=("nil", 0, "auto"), bottom=("single", 6, "CBD5E1"))
    p_hl = hc0.paragraphs[0]
    p_hl.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_hl.paragraph_format.line_spacing = 1.0
    p_hl.paragraph_format.space_before = Pt(0)
    p_hl.paragraph_format.space_after = Pt(0)
    para_text(p_hl, "FICCT – UAGRM", size=8.5, bold=True, color_rgb=NAVY)
    para_text(p_hl, " | Probabilidad y Estadística I (MAT 202 – SC)", size=8.5, bold=False, color_rgb=MUTED)
    p_hr = hc1.paragraphs[0]
    p_hr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_hr.paragraph_format.line_spacing = 1.0
    p_hr.paragraph_format.space_before = Pt(0)
    p_hr.paragraph_format.space_after = Pt(0)
    para_text(p_hr, "Transporte Estudiantil (n = 31)", size=8.5, bold=True, color_rgb=NAVY)

    # Pie de página centrado abajo desde pág. 2
    fp = sec1.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fp.paragraph_format.line_spacing = 1.0
    fp.paragraph_format.space_before = Pt(0)
    fp.paragraph_format.space_after = Pt(0)
    add_page_field(fp, size=10, color_rgb=BODY_C)


TOC_SECCIONES = [
    ("Resumen", 1),
    ("1. Introducción", 1),
    ("1.1 Pregunta de investigación", 2),
    ("1.2 Objetivos", 2),
    ("1.3 Alcance", 2),
    ("2. Método", 1),
    ("2.1 Diseño, población y unidad de análisis", 2),
    ("2.2 Procedencia y trazabilidad de los datos", 2),
    ("2.3 Variables del cuestionario", 2),
    ("2.4 Revisión y preparación de respuestas", 2),
    ("2.5 Criterios estadísticos", 2),
    ("3. Resultados", 1),
    ("3.1 Caracterización de la muestra", 2),
    ("3.2 Tiempo de ida y gasto semanal", 2),
    ("3.3 Distribución del tiempo y del gasto", 2),
    ("3.4 Transporte, tardanza, satisfacción y tráfico", 2),
    ("3.5 Probabilidades empíricas", 2),
    ("4. Regresión logística binaria", 1),
    ("4.1 Definición y propósito", 2),
    ("4.2 Ámbito de aplicación", 2),
    ("4.3 Ejemplo aplicado con variables Y y X", 2),
    ("4.4 Interpretación de resultados", 2),
    ("5. Regresión exponencial con error multiplicativo", 1),
    ("5.1 Definición y propósito", 2),
    ("5.2 Ámbito de aplicación", 2),
    ("5.3 Ejemplo aplicado con variables Y y X", 2),
    ("5.4 Interpretación de resultados", 2),
    ("6. Discusión", 1),
    ("7. Limitaciones", 1),
    ("8. Conclusiones", 1),
    ("Referencias", 1),
    ("Anexo A. Evidencia de ejecución en R/Shiny y material de defensa", 1),
    ("Anexo B. Repositorio, código fuente y código QR", 1),
]

TOC_TABLAS = [
    ("Tabla 1", "Variables recogidas por el cuestionario"),
    ("Tabla 2", "Registro completo de decisiones de limpieza y normalización"),
    ("Tabla 3", "Medidas estadísticas utilizadas"),
    ("Tabla 4", "Distribución de género, ocupación y transporte principal"),
    ("Tabla 5", "Tendencia central y valores extremos de variables cuantitativas"),
    ("Tabla 6", "Dispersión, posición y asimetría de variables cuantitativas"),
    ("Tabla 7", "Distribución por intervalos del tiempo de ida"),
    ("Tabla 8", "Distribución por intervalos del gasto semanal"),
    ("Tabla 9", "Probabilidades observadas para tardanza y uso de micro o bus"),
    ("Tabla 10", "Coeficientes de la regresión logística binaria"),
    ("Tabla 11", "Coeficientes de la regresión exponencial en escala logarítmica"),
]

TOC_FIGURAS = [
    ("Figura 1", "Flujo de datos y reproducibilidad del análisis"),
    ("Figura 2", "Distribución del tiempo habitual de ida"),
    ("Figura 3", "Polígono de frecuencias del tiempo habitual de ida"),
    ("Figura 4", "Ojiva porcentual acumulada del tiempo habitual de ida"),
    ("Figura 5", "Diagrama de caja del tiempo habitual de ida"),
    ("Figura 6", "Distribución del gasto semanal en transporte"),
    ("Figura 7", "Diagrama de caja del gasto semanal en transporte"),
    ("Figura 8", "Distribución del medio de transporte principal"),
    ("Figura 9", "Transporte principal y reporte de tardanza"),
    ("Figura 10", "Distribución de la satisfacción con el transporte"),
    ("Figura 11", "Percepción del tráfico vehicular en la ruta habitual"),
    ("Figura 12", "Probabilidad ajustada de reportar tardanza según tiempo de ida"),
    ("Figura 13", "Relación exploratoria entre tiempo de ida y gasto semanal"),
    ("Figura 14", "Diagnóstico de residuos del modelo exponencial"),
    ("Figura A1", "Ejecución verificada en consola de Rscript sobre encuesta_original_31.csv"),
    ("Figura A2", "Aplicación Shiny en ejecución mostrando resultados de carga y modelos"),
    ("Figura A3", "Aplicación Shiny mostrando gráficos estadísticos generados desde el CSV oficial"),
    ("Figura A4", "Lámina interactiva de anillos de residencia y trazabilidad de limpieza"),
    ("Figura A5", "Lámina interactiva de regresión exponencial con curvas geométrica y smearing"),
    ("Figura B1", "Código QR del repositorio oficial del proyecto"),
]


def _add_toc_line(doc, label, page_num, indent_cm=0.0, bold=False, size=10.5, spacing=1.18, after_pt=1.5):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = spacing
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(after_pt)
    p.paragraph_format.left_indent = Cm(indent_cm)
    p.paragraph_format.widow_control = True
    p.paragraph_format.tab_stops.add_tab_stop(Cm(15.55), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
    para_text(p, f"{label}\t{page_num}", size=size, bold=bold)
    return p


def construir_indices(doc, sec_pages, tab_pages, fig_pages):
    # Página 2: Índice General (inicia en Sección 1 sin salto adicional)
    h = doc.add_heading("Índice General", level=1)
    h.paragraph_format.page_break_before = False
    h.paragraph_format.space_before = Pt(0)
    h.paragraph_format.space_after = Pt(8)
    for titulo, nivel in TOC_SECCIONES:
        pg = sec_pages.get(titulo, "00")
        _add_toc_line(
            doc, titulo, pg,
            indent_cm=0.65 if nivel == 2 else 0.0,
            bold=(nivel == 1),
            size=10.5 if nivel == 1 else 10.0,
            spacing=1.18,
            after_pt=1.2 if nivel == 2 else 2.2,
        )

    # Página 3: Índice de Tablas y Figuras
    h2 = doc.add_heading("Índice de Tablas y Figuras", level=1)
    h2.paragraph_format.page_break_before = True
    h2.paragraph_format.space_before = Pt(0)
    h2.paragraph_format.space_after = Pt(6)

    sub_t = doc.add_heading("Tablas", level=2)
    sub_t.paragraph_format.space_before = Pt(2)
    sub_t.paragraph_format.space_after = Pt(2)
    sub_t.paragraph_format.line_spacing = 1.15
    for num, tit in TOC_TABLAS:
        _add_toc_line(doc, f"{num}. {tit}", tab_pages.get(num, "00"), size=9.5, spacing=1.12, after_pt=0.8)

    sub_f = doc.add_heading("Figuras", level=2)
    sub_f.paragraph_format.space_before = Pt(8)
    sub_f.paragraph_format.space_after = Pt(2)
    sub_f.paragraph_format.line_spacing = 1.15
    for num, tit in TOC_FIGURAS:
        _add_toc_line(doc, f"{num}. {tit}", fig_pages.get(num, "00"), size=9.5, spacing=1.12, after_pt=0.8)


def _norm_txt(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def extraer_paginas_pdf(pdf_path: Path):
    """Extrae números de página reales desde el PDF compilado de la pasada 1."""
    info = subprocess.run(["pdfinfo", str(pdf_path)], text=True, capture_output=True, check=True)
    m = re.search(r"Pages:\s+(\d+)", info.stdout)
    if not m:
        raise RuntimeError("No se pudo leer el total de páginas con pdfinfo")
    total_pages = int(m.group(1))

    paginas = {}
    for p in range(1, total_pages + 1):
        res = subprocess.run(["pdftotext", "-f", str(p), "-l", str(p), str(pdf_path), "-"], text=True, capture_output=True, check=True)
        paginas[p] = res.stdout

    # Detectar en qué página empieza realmente el Resumen (después de los índices)
    start_body = 4
    for p in range(2, total_pages + 1):
        lines = [_norm_txt(ln) for ln in paginas[p].splitlines()]
        if "Resumen" in lines and p >= 3 and "Índice General" not in paginas[p] and "Índice de Tablas y Figuras" not in paginas[p]:
            start_body = p
            break

    sec_pages = {}
    for titulo, _ in TOC_SECCIONES:
        t_norm = _norm_txt(titulo)
        for p in range(start_body, total_pages + 1):
            lines = [_norm_txt(ln) for ln in paginas[p].splitlines()]
            if t_norm in lines or t_norm in _norm_txt(paginas[p]):
                sec_pages[titulo] = str(p)
                break

    tab_pages = {}
    for num, tit in TOC_TABLAS:
        t_norm = _norm_txt(tit)
        for p in range(start_body, total_pages + 1):
            txt_p = _norm_txt(paginas[p])
            if re.search(rf"\b{re.escape(num)}\b", txt_p) and t_norm in txt_p:
                tab_pages[num] = str(p)
                break

    fig_pages = {}
    for num, tit in TOC_FIGURAS:
        t_norm = _norm_txt(tit)
        for p in range(start_body, total_pages + 1):
            txt_p = _norm_txt(paginas[p])
            if re.search(rf"\b{re.escape(num)}\b", txt_p) and t_norm in txt_p:
                fig_pages[num] = str(p)
                break

    return total_pages, start_body, paginas, sec_pages, tab_pages, fig_pages


def construir_documento_pasada(sec_pages, tab_pages, fig_pages):
    flujo = generar_flujo_datos()
    qr = generar_qr()
    consola_r = generar_consola_r()

    datos = cargar_csv("01_datos_preparados.csv")
    limpieza = cargar_csv("02_registro_limpieza.csv", dtype=str).fillna("")
    medidas = cargar_csv("04_medidas_estadisticas.csv")
    probabilidades = cargar_csv("07_probabilidades.csv")
    intervalos_t = cargar_csv("intervalos_tiempo_min.csv")
    intervalos_g = cargar_csv("intervalos_gasto_bs.csv")
    fgen = cargar_csv("frecuencias_genero.csv")
    focu = cargar_csv("frecuencias_ocupacion.csv")
    ftrans = cargar_csv("frecuencias_transporte.csv")
    logcoef = cargar_csv("regresion_logistica_coeficientes.csv")
    expcoef = cargar_csv("regresion_exponencial_coeficientes.csv")

    doc = configurar_documento()
    portada(doc)
    construir_indices(doc, sec_pages, tab_pages, fig_pages)

    # Resumen (inicia en hoja nueva después de los índices)
    p = doc.add_heading("Resumen", level=1)
    p.paragraph_format.page_break_before = True
    p.paragraph_format.space_before = Pt(0)
    add_body(doc,
        "El presente informe caracteriza el transporte estudiantil hacia la Facultad de Ingeniería en Ciencias de la "
        "Computación y Telecomunicaciones de la Universidad Autónoma Gabriel René Moreno a partir del corte oficial de "
        "31 respuestas recogidas mediante Google Forms. El estudio observacional y transversal describe el tiempo habitual "
        "de ida, el gasto semanal de ida y vuelta, el medio de transporte, la satisfacción, la percepción de tráfico y el "
        "reporte de tardanzas durante el último mes. La preparación documentó conversiones explícitas de unidades y puntos "
        "medios de intervalos, sin inventar respuestas ni eliminar valores extremos por criterio visual. El tiempo medio fue "
        "43,15 minutos y la mediana 45 minutos; el gasto semanal medio fue Bs 18,16 y la mediana Bs 10. Veintidós de 31 "
        "participantes reportaron al menos una tardanza (70,97 %). Se calcularon probabilidades empíricas, incluida una "
        "probabilidad condicional y una comprobación mediante el teorema de Bayes. Además, se ajustaron dos modelos "
        "exploratorios: una regresión logística binaria para el reporte de tardanza y una regresión exponencial con error "
        "multiplicativo para el gasto positivo. Los resultados describen únicamente esta muestra voluntaria y no sustentan "
        "inferencias causales ni pronósticos individuales validados.",
        indent=False)
    kw = doc.add_paragraph()
    kw.paragraph_format.line_spacing = 2
    kw.paragraph_format.first_line_indent = Cm(1.27)
    kw.paragraph_format.widow_control = True
    para_text(kw, "Palabras clave: ", 12, italic=True)
    para_text(kw, "transporte estudiantil, estadística descriptiva, probabilidad condicional, regresión logística, regresión exponencial", 12)

    # 1 introducción
    add_h1(doc, "1. Introducción", page_break=True)
    add_body(doc,
        "Llegar presencialmente a la universidad exige coordinar tiempo, dinero y disponibilidad de transporte. En el contexto "
        "de la FICCT–UAGRM, estas condiciones inciden en la puntualidad, la satisfacción y la organización cotidiana del estudiantado. "
        "El presente proyecto aplica herramientas de Probabilidad y Estadística I al análisis reproducible de una encuesta sobre traslado.")
    add_h2(doc, "1.1 Pregunta de investigación")
    add_body(doc,
        "¿Cómo se caracteriza el traslado a la universidad de los estudiantes encuestados de la FICCT y qué relaciones exploratorias "
        "aparecen entre tiempo, gasto y tardanza?", indent=False)
    add_h2(doc, "1.2 Objetivos")
    add_body(doc,
        "El objetivo general fue describir las condiciones de transporte de los participantes y aplicar herramientas estadísticas mediante "
        "un análisis reproducible en R. Los objetivos específicos fueron caracterizar a los participantes y sus medios de transporte; resumir "
        "tiempo y gasto mediante medidas de tendencia central, posición y dispersión; construir tablas y gráficos; estimar proporciones y "
        "probabilidades condicionales; explorar dos modelos de regresión; e interpretar hallazgos y limitaciones con rigor metodológico.")
    add_h2(doc, "1.3 Alcance")
    add_body(doc,
        "El diseño permite estudiar asociaciones dentro de las 31 respuestas verificadas. No establece causalidad ni representa automáticamente "
        "a todos los estudiantes de la facultad, porque la participación fue voluntaria y no probabilística. Todas las cifras del informe "
        "corresponden al corte oficial n = 31 conservado en el repositorio.")

    # 2 Método
    add_h1(doc, "2. Método")
    add_h2(doc, "2.1 Diseño, población y unidad de análisis")
    add_body(doc,
        "El diseño fue observacional, transversal y de alcance descriptivo-exploratorio. La unidad de análisis fue una respuesta individual "
        "al cuestionario. La población objetivo fueron estudiantes de la FICCT que asisten presencialmente. No se dispuso de marco muestral "
        "ni de una tasa de respuesta verificable, por lo que la selección fue no probabilística.")
    add_h2(doc, "2.2 Procedencia y trazabilidad de los datos")
    add_body(doc,
        "Google Forms recogió las respuestas y la exportación CSV conservó la tabla original. El archivo oficial del análisis es "
        "entrega_final_n31/datos/encuesta_original_31.csv. El programa R documenta normalizaciones, aproximaciones y observaciones que "
        "requieren cautela, y exporta las tablas verificadas utilizadas en este informe. La Figura 1 resume el flujo de datos.")
    add_figure(doc, 1, "Flujo de datos y reproducibilidad del análisis", flujo,
               "Elaboración propia. El flujo no altera el CSV original; cada transformación queda registrada en las salidas verificadas.")

    add_h2(doc, "2.3 Variables del cuestionario")
    rows_vars = [
        ["Género", "Cualitativa nominal", "Describir la composición de la muestra"],
        ["Edad", "Cuantitativa, años cumplidos", "Caracterizar las edades"],
        ["Anillo de residencia", "Categoría territorial", "Describir la ubicación declarada"],
        ["Ocupación", "Cualitativa nominal", "Distinguir estudio y trabajo"],
        ["Transporte principal", "Cualitativa nominal", "Identificar los medios más usados"],
        ["Días de asistencia", "Cuantitativa discreta, días/semana", "Contextualizar el gasto semanal"],
        ["Tiempo de ida", "Cuantitativa, minutos", "Medir la duración habitual del viaje"],
        ["Gasto semanal", "Cuantitativa, bolivianos", "Medir el gasto de ida y vuelta"],
        ["Satisfacción", "Cualitativa ordinal, niveles 1–5", "Describir la valoración del transporte"],
        ["Tráfico percibido", "Cualitativa ordinal", "Describir la intensidad declarada"],
        ["Tardanza", "Cualitativa binaria, sí/no", "Identificar alguna tardanza en el último mes"],
    ]
    add_apa_table(doc, 1, "Variables recogidas por el cuestionario", ["Variable", "Tipo y unidad", "Propósito analítico"],
                  rows_vars, widths=[3.8, 4.7, 6.9],
                  note="La marca temporal es un campo administrativo. El número de anillo no equivale a una distancia en kilómetros.",
                  font_size=8.7, keep_together=True)

    add_h2(doc, "2.4 Revisión y preparación de respuestas")
    add_body(doc,
        "El análisis conservó las respuestas originales y registró cada transformación. Las expresiones con unidades explícitas se normalizaron; "
        "los intervalos numéricos se aproximaron mediante su punto medio; y los valores extremos permanecieron en la base salvo que fueran imposibles "
        "para el dominio de la variable. Ninguna respuesta fue inventada ni reemplazada por suposición.")
    varmap = {"edad": "Edad", "tiempo_min": "Tiempo de ida", "gasto_bs": "Gasto semanal", "dias": "Días", "registro": "Registro"}
    criterio_tildes = {
        "Formato numerico o unidad explicita normalizados": "Formato numérico o unidad explícita normalizados",
        "Punto medio del intervalo; no es una medicion exacta": "Punto medio del intervalo; no es una medición exacta",
    }
    rows_clean = []
    for _, r in limpieza.iterrows():
        usado = str(r["usado"]).replace(".", ",")
        motivo = criterio_tildes.get(r["motivo"], r["motivo"])
        rows_clean.append([fmt0(r["id"]), varmap.get(r["variable"], r["variable"]), r["original"], usado,
                           r["estado"], motivo])
    add_apa_table(doc, 2, "Registro completo de decisiones de limpieza y normalización",
                  ["ID", "Variable", "Respuesta original", "Valor usado", "Estado", "Criterio documentado"],
                  rows_clean, widths=[0.9, 2.1, 2.5, 1.7, 2.0, 6.2],
                  note="Los puntos medios se calcularon como (límite inferior + límite superior) / 2. En particular, ID 25 gasto_bs: 10-15bs → Bs 12,5. Los IDs 2 y 16 conservaron sus tiempos declarados de 2 y 1 minutos porque no existe evidencia suficiente para reasignar la unidad.",
                  font_size=7.8)

    add_h2(doc, "2.5 Criterios estadísticos")
    rows_stat = [
        ["Media", "Suma de valores válidos / número de valores válidos"],
        ["Mediana", "Valor central de los datos ordenados"],
        ["Moda", "Valor con mayor frecuencia"],
        ["Varianza muestral", "Σ(xᵢ − x̄)² / (n − 1)"],
        ["Desviación estándar", "Raíz cuadrada de la varianza muestral"],
        ["Coeficiente de variación", "100 × desviación estándar / media"],
        ["Q1, Q3 y D9", "Cuantiles 25, 75 y 90 con el algoritmo tipo 7 de R"],
        ["RIC", "Q3 − Q1"],
        ["Asimetría de Pearson", "3 × (media − mediana) / desviación estándar"],
    ]
    add_apa_table(doc, 3, "Medidas estadísticas utilizadas", ["Medida", "Cálculo o significado"], rows_stat,
                  widths=[5.1, 10.1],
                  note="Las medidas se calcularon con observaciones individuales, no con marcas de clase. Los cuantiles emplean el método tipo 7 de R (R Core Team, s. f.-c).",
                  font_size=8.8, keep_together=True)

    # 3 resultados
    add_h1(doc, "3. Resultados")
    add_h2(doc, "3.1 Caracterización de la muestra")
    rows_profile = []
    for etiqueta, df in [("Género", fgen), ("Ocupación", focu), ("Transporte principal", ftrans)]:
        for _, r in df.iterrows():
            rows_profile.append([etiqueta, r["categoria"], fmt0(r["fi"]), fmt(r["porcentaje"], 2) + " %"])
    add_apa_table(doc, 4, "Distribución de género, ocupación y transporte principal",
                  ["Variable", "Categoría", "fi", "Porcentaje"], rows_profile,
                  widths=[3.6, 7.0, 1.5, 2.7],
                  note="n = 31 respuestas válidas en cada variable; no hubo valores faltantes.",
                  font_size=8.6, keep_together=True)
    add_body(doc,
        "La muestra estuvo compuesta principalmente por estudiantes de género masculino (80,65 %) y por personas que declararon ser solo estudiantes "
        "(70,97 %). El micro o bus concentró 28 de 31 respuestas (90,32 %); trufi, moto propia y otro medio tuvieron una respuesta cada uno, por lo que "
        "no permiten comparaciones estables entre medios.")

    add_h2(doc, "3.2 Tiempo de ida y gasto semanal")
    rows_center = []
    rows_disp = []
    labels = {"edad": "Edad (años)", "dias": "Asistencia (días)", "tiempo_min": "Tiempo (min)", "gasto_bs": "Gasto (Bs)"}
    for _, r in medidas.iterrows():
        rows_center.append([labels[r["variable"]], fmt0(r["n_validos"]), fmt(r["media"]), fmt(r["mediana"]), str(r["moda"]), fmt(r["minimo"]), fmt(r["maximo"])])
        rows_disp.append([labels[r["variable"]], fmt(r["desviacion"]), fmt(r["CV_porcentaje"]) + " %", fmt(r["Q1"]), fmt(r["Q3"]), fmt(r["RIC"]), fmt(r["asimetria_Pearson"])])
    add_apa_table(doc, 5, "Tendencia central y valores extremos de variables cuantitativas",
                  ["Variable", "n", "Media", "Mediana", "Moda", "Mín.", "Máx."], rows_center,
                  widths=[4.0, 1.1, 2.0, 2.0, 1.8, 1.8, 1.8],
                  note="El tiempo corresponde al trayecto habitual de ida; el gasto corresponde a una semana de ida y vuelta.",
                  font_size=8.4, keep_together=True)
    add_apa_table(doc, 6, "Dispersión, posición y asimetría de variables cuantitativas",
                  ["Variable", "DE", "CV", "Q1", "Q3", "RIC", "Pearson"], rows_disp,
                  widths=[4.0, 1.8, 1.9, 1.7, 1.7, 1.7, 2.1],
                  note="DE = desviación estándar muestral; CV = coeficiente de variación; RIC = rango intercuartílico; Pearson = asimetría de Pearson.",
                  font_size=8.3, keep_together=True)
    add_body(doc,
        "El tiempo medio de ida fue 43,15 minutos y la mediana 45 minutos. La desviación estándar de 30,66 minutos evidencia dispersión considerable. "
        "El gasto semanal medio fue Bs 18,16, superior a la mediana de Bs 10, lo que indica influencia de gastos altos sobre el promedio. Su coeficiente "
        "de variación fue 103,37 %, el mayor entre las variables analizadas.")
    sens = datos.loc[~datos["id"].isin([2, 16]), "tiempo_min"].mean()
    add_body(doc,
        f"Como comprobación de sensibilidad, al omitir únicamente los tiempos de 1 y 2 minutos la media cambia de 43,15 a {fmt(sens)} minutos sobre 29 "
        "respuestas, mientras la mediana permanece en 45. La diferencia confirma que esas observaciones influyen en el promedio; por ello se conservan "
        "con una advertencia metodológica explícita.")

    add_h2(doc, "3.3 Distribución del tiempo y del gasto")
    rows_it = [[r["intervalo"], fmt0(r["fi"]), fmt0(r["Fi"]), fmt(r["porcentaje"]) + " %", fmt(r["porcentaje_acumulado"]) + " %"] for _, r in intervalos_t.iterrows()]
    add_apa_table(doc, 7, "Distribución por intervalos del tiempo de ida",
                  ["Minutos", "fi", "Fi", "Porcentaje", "% acumulado"], rows_it,
                  widths=[3.2, 1.6, 1.6, 3.0, 3.4],
                  note="Se aplicó la regla de Sturges, con seis clases y amplitud redondeada de 20 minutos. Los intervalos son cerrados a la izquierda y abiertos a la derecha, salvo el último.",
                  font_size=8.8, keep_together=True)
    add_figure(doc, 2, "Distribución del tiempo habitual de ida",
               GRAFICOS / "histograma_tiempo_min.png",
               "El histograma agrupa los tiempos individuales. La línea continua indica la media y la línea discontinua la mediana. Elaboración propia con n = 31.")
    add_figure(doc, 3, "Polígono de frecuencias del tiempo habitual de ida",
               GRAFICOS / "poligono_tiempo_min.png",
               "El polígono conecta las frecuencias de clase mediante marcas de clase con cierre en los extremos. Elaboración propia con n = 31.")
    add_figure(doc, 4, "Ojiva porcentual acumulada del tiempo habitual de ida",
               GRAFICOS / "ojiva_tiempo_min.png",
               "La ojiva muestra el porcentaje acumulado en los límites superiores de clase y facilita la lectura visual de cuartiles. Elaboración propia con n = 31.")
    add_figure(doc, 5, "Diagrama de caja del tiempo habitual de ida",
               GRAFICOS / "cajas_tiempo_min.png",
               "Los valores de 120 minutos representan observaciones extremas conservadas en el corte oficial n = 31. Elaboración propia.")

    rows_ig = [[r["intervalo"], fmt0(r["fi"]), fmt0(r["Fi"]), fmt(r["porcentaje"]) + " %", fmt(r["porcentaje_acumulado"]) + " %"] for _, r in intervalos_g.iterrows()]
    add_apa_table(doc, 8, "Distribución por intervalos del gasto semanal",
                  ["Bolivianos", "fi", "Fi", "Porcentaje", "% acumulado"], rows_ig,
                  widths=[3.2, 1.6, 1.6, 3.0, 3.4],
                  note="El intervalo [0,13) concentra 18 de 31 respuestas. Las medidas principales se calcularon con datos individuales, no con marcas de clase.",
                  font_size=8.8, keep_together=True)
    add_figure(doc, 6, "Distribución del gasto semanal en transporte",
               GRAFICOS / "histograma_gasto_bs.png",
               "El histograma usa intervalos construidos con la regla de Sturges. Elaboración propia con n = 31.")
    add_figure(doc, 7, "Diagrama de caja del gasto semanal en transporte",
               GRAFICOS / "cajas_gasto_bs.png",
               "Los puntos fuera de los bigotes son observaciones extremas potenciales, no errores por definición. Elaboración propia con n = 31.")

    add_h2(doc, "3.4 Transporte, tardanza, satisfacción y tráfico")
    add_figure(doc, 8, "Distribución del medio de transporte principal",
               GRAFICOS / "barras_transporte.png",
               "El micro o bus concentra 28 de 31 respuestas (90,32 %); las demás categorías registran una observación cada una. Elaboración propia con n = 31.")
    add_figure(doc, 9, "Transporte principal y reporte de tardanza",
               GRAFICOS / "transporte_y_tardanza.png",
               "Las barras representan respuestas sí/no a haber llegado tarde al menos una vez durante el último mes. Elaboración propia con n = 31.")
    add_figure(doc, 10, "Distribución de la satisfacción con el transporte",
               GRAFICOS / "barras_satisfaccion.png",
               "En el formulario, el nivel 3 corresponde a “Poco satisfecho”; no es una categoría neutral. Elaboración propia con n = 31.")
    add_figure(doc, 11, "Percepción del tráfico vehicular en la ruta habitual",
               GRAFICOS / "barras_trafico.png",
               "La percepción de tráfico es autorreportada y no constituye una medición directa del tránsito. Elaboración propia con n = 31.")
    add_body(doc,
        "Veinticinco de 31 participantes (80,65 %) seleccionaron alguno de los tres niveles de menor satisfacción. El tráfico fue declarado alto o muy alto "
        "por 14 participantes (45,16 %). Estos resultados describen percepciones de quienes respondieron y deben interpretarse junto con el predominio del micro o bus.")

    add_h2(doc, "3.5 Probabilidades empíricas")
    add_body(doc,
        "Se define A como haber reportado al menos una tardanza por transporte en el último mes y B como utilizar micro o bus. Las probabilidades son "
        "frecuencias relativas empíricas calculadas sobre respuestas completas de ambas variables.", keep_with_next=True)
    rows_prob = []
    for _, r in probabilidades.iterrows():
        rows_prob.append([r["evento"], f"{fmt0(r['casos_favorables'])} / {fmt0(r['casos_referencia'])}", fmt(r["probabilidad"], 4), fmt(r["porcentaje"]) + " %"])
    add_apa_table(doc, 9, "Probabilidades observadas para tardanza y uso de micro o bus",
                  ["Evento", "Operación", "Probabilidad", "Porcentaje"], rows_prob,
                  widths=[5.4, 3.0, 3.0, 3.2],
                  note="A = reportar tardanza; B = usar micro o bus. Las probabilidades condicionales cambian el grupo de referencia.",
                  font_size=8.8, keep_together=True)
    add_equation(doc, "P(A ∪ B) = P(A) + P(B) − P(A ∩ B) = (22 + 28 − 21) / 31 = 29 / 31")
    add_equation(doc, "P(A | B) = P(A ∩ B) / P(B) = (21/31) / (28/31) = 21/28 = 0,7500")
    add_equation(doc, "P(A | B) = P(B | A) × P(A) / P(B) = (21/22) × (22/31) / (28/31) = 0,7500")
    add_body(doc,
        "La probabilidad de tardanza dado el uso de micro o bus fue 75,00 % porque el denominador se restringió a las 28 personas que usan ese medio. "
        "Este resultado no significa que el 75 % de toda la facultad llegue tarde ni demuestra que el transporte cause la tardanza.")

    # Logística
    add_h1(doc, "4. Regresión logística binaria")
    add_h2(doc, "4.1 Definición y propósito")
    add_body(doc,
        "La regresión logística relaciona una variable de resultado binaria con uno o más predictores y estima probabilidades entre cero y uno. "
        "Su función de enlace logit transforma la probabilidad en logaritmo de las odds, de modo que el modelo puede expresarse como una combinación lineal.")
    add_equation(doc, "logit(p) = ln[p/(1 − p)] = β₀ + β₁X")
    add_equation(doc, "p = 1 / [1 + exp(−(β₀ + β₁X))]")
    add_h2(doc, "4.2 Ámbito de aplicación")
    add_body(doc,
        "Se utiliza cuando el resultado tiene dos categorías, por ejemplo aprobar o no aprobar, abandonar o continuar, o reportar o no una tardanza. "
        "Requiere observar ambos resultados, evaluar la adecuación del modelo y evitar interpretar una curva ajustada como evidencia automática de capacidad predictiva.")
    add_h2(doc, "4.3 Ejemplo aplicado con variables Y y X")
    add_body(doc,
        "En esta encuesta, Y = 1 indica que el estudiante reportó alguna tardanza por transporte durante el último mes y Y = 0 indica que no la reportó. "
        "X es el tiempo habitual de ida dividido entre diez, de modo que X = 4,5 representa 45 minutos. Se utilizaron 31 casos: 22 respuestas sí y 9 respuestas no.")
    add_h2(doc, "4.4 Interpretación de resultados")
    rows_log = []
    for _, r in logcoef.iterrows():
        term = "Intercepto" if r["termino"] == "(Intercept)" else "tiempo10"
        rows_log.append([term, fmt(r["Estimate"], 4), fmt(r["Std. Error"], 4), fmt(r["z value"], 3), fmt_p(r["Pr(>|z|)"]), fmt(r["razon_odds"], 4)])
    add_apa_table(doc, 10, "Coeficientes de la regresión logística binaria",
                  ["Término", "Estimación", "EE", "z", "p", "Razón de odds"], rows_log,
                  widths=[3.0, 2.4, 2.0, 1.6, 2.2, 3.3],
                  note="Modelo estimado con stats::glm y familia binomial con enlace logit. Los p-valores son aproximaciones del modelo y no corrigen el sesgo de selección voluntaria.",
                  font_size=8.5, keep_together=True)
    add_equation(doc, "logit(p̂) = 0,7649 + 0,0303X")
    add_body(doc,
        "Por cada diez minutos adicionales, las odds ajustadas de reportar tardanza se multiplican por 1,0308, equivalente a un aumento aproximado de 3,08 % "
        "en odds. Este valor no equivale a 3,08 puntos porcentuales de probabilidad. En el tiempo mediano de 45 minutos, la probabilidad ajustada fue 71,12 %. "
        "La pendiente tuvo p = 0,821, por lo que el ajuste ofrece poca evidencia de asociación bajo sus supuestos.")
    add_figure(doc, 12, "Probabilidad ajustada de reportar tardanza según tiempo de ida",
               GRAFICOS / "regresion_logistica.png",
               "Los puntos representan observaciones binarias 0/1 y la curva representa probabilidades estimadas. El modelo es exploratorio y no está validado fuera de la muestra.")
    add_body(doc,
        "La curva es casi horizontal: en este corte, el tiempo habitual por sí solo diferencia poco entre quienes reportaron y quienes no reportaron tardanza. "
        "El modelo no controla hora de salida, horario de clase, distancia ni variabilidad diaria del servicio. Por tanto, debe presentarse como exploratorio.")

    # Exponencial
    add_h1(doc, "5. Regresión exponencial con error multiplicativo")
    add_h2(doc, "5.1 Definición y propósito")
    add_body(doc,
        "La regresión exponencial describe una respuesta positiva cuyo nivel cambia de manera proporcional respecto de un predictor. En este proyecto se estimó "
        "una forma lineal sobre el logaritmo del gasto y luego se retransformó al nivel original.")
    add_equation(doc, "log(Y) = a + bX + ε")
    add_equation(doc, "ŷgeométrica = exp(a + bX)")
    add_equation(doc, "ŷmedia = S × exp(a + bX),  S = n⁻¹ Σ exp(eᵢ)")
    add_h2(doc, "5.2 Ámbito de aplicación")
    add_body(doc,
        "Puede utilizarse para crecimiento o decrecimiento proporcional en respuestas positivas. La forma exponencial debe contrastarse con los datos mediante "
        "dispersión y residuos; no debe asumirse que todo gasto o tiempo sigue ese patrón. La media aritmética requiere una corrección de retransformación, "
        "como el factor de smearing de Duan.")
    add_h2(doc, "5.3 Ejemplo aplicado con variables Y y X")
    add_body(doc,
        "Y es el gasto semanal de transporte de ida y vuelta en bolivianos y X es el tiempo habitual de ida dividido entre diez. Se incluyeron 30 pares con "
        "gasto positivo. Una respuesta de gasto cero se conservó en la descriptiva, pero quedó fuera del ajuste porque log(0) no está definido.")
    add_h2(doc, "5.4 Interpretación de resultados")
    rows_exp = []
    for _, r in expcoef.iterrows():
        term = "Intercepto" if r["termino"] == "(Intercept)" else "tiempo10"
        rows_exp.append([term, fmt(r["Estimate"], 4), fmt(r["Std. Error"], 4), fmt(r["t value"], 3), fmt_p(r["Pr(>|t|)"])])
    add_apa_table(doc, 11, "Coeficientes de la regresión exponencial en escala logarítmica",
                  ["Término", "Estimación", "EE", "t", "p"], rows_exp,
                  widths=[3.4, 3.0, 2.5, 2.2, 3.5],
                  note="Modelo estimado con stats::lm(log(gasto_bs) ~ tiempo10). R² en escala logarítmica = 0,1707; R² ajustado = 0,1411; factor de smearing = 1,4428.",
                  font_size=8.5, keep_together=True)
    add_equation(doc, "log(gasto semanal) = 1,9050 + 0,1329X")
    add_body(doc,
        "Por cada diez minutos adicionales, la media geométrica condicional del gasto se multiplica por exp(0,1329) = 1,1422, equivalente a un cambio estimado "
        "de 14,22 %. Para 40 minutos, la curva geométrica es aproximadamente Bs 11,43; multiplicada por el factor de smearing, la media corregida es aproximadamente "
        "Bs 16,50. La pendiente tuvo p = 0,0232 bajo los supuestos del modelo, pero el R² logarítmico de 0,1707 indica capacidad explicativa limitada.")
    add_figure(doc, 13, "Relación exploratoria entre tiempo de ida y gasto semanal",
               GRAFICOS / "regresion_exponencial.png",
               "La curva geométrica y la media corregida por smearing responden a interpretaciones distintas de la retransformación. Los valores extremos se mantuvieron en el ajuste.")
    add_figure(doc, 14, "Diagnóstico de residuos del modelo exponencial",
               GRAFICOS / "diagnostico_exponencial.png",
               "Patrones sistemáticos o variación desigual cuestionan la forma exponencial. Elaboración propia con 30 observaciones de gasto positivo.")
    add_body(doc,
        "El modelo es lineal en la escala transformada y exponencial en la escala original. No prueba causalidad, no incluye días de asistencia ni medio de transporte "
        "como covariables, y puede verse influido por observaciones extremas. Por ello su uso correcto es descriptivo y exploratorio.")

    # Discusión y conclusiones
    add_h1(doc, "6. Discusión")
    add_body(doc,
        "En las 31 respuestas verificadas predominó el uso de micro o bus. La mediana de 45 minutos de ida muestra una dedicación apreciable al traslado dentro "
        "de esta muestra. El gasto semanal presentó una media mayor que su mediana y una dispersión relativa muy alta, por lo que ambas medidas deben presentarse "
        "conjuntamente para evitar interpretaciones simplistas.")
    add_body(doc,
        "El 70,97 % reportó al menos una tardanza por transporte en el último mes. Este indicador mide presencia del evento, no su frecuencia mensual ni sus causas. "
        "Además, el 80,65 % seleccionó alguno de los tres niveles de menor satisfacción del formulario. En conjunto, los resultados sugieren una experiencia de traslado "
        "con fricciones relevantes para quienes respondieron.")
    add_body(doc,
        "La regresión logística mostró una relación muy débil entre tiempo habitual y reporte de tardanza. La regresión exponencial mostró una asociación positiva "
        "entre tiempo y gasto en escala logarítmica, aunque con explicación limitada y sin validación externa. Ninguno de los modelos debe utilizarse para pronosticar "
        "casos individuales fuera de la muestra.")

    add_h1(doc, "7. Limitaciones")
    add_body(doc,
        "La muestra fue pequeña, voluntaria y no probabilística. Las categorías distintas de micro o bus tuvieron muy pocas observaciones. Las respuestas fueron "
        "autorreportadas y pueden contener diferencias de interpretación. Persiste incertidumbre sobre si los tiempos de 1 y 2 minutos expresaban la unidad que el "
        "encuestado tenía en mente; por transparencia se conservaron como minutos y se documentó su efecto en la media.")
    add_body(doc,
        "El cuestionario no registró distancia en kilómetros, horario de salida, horario de clase, número de tardanzas ni variación entre días. La marca temporal de envío "
        "no convierte el estudio en una serie temporal. Futuras versiones deberían ampliar la muestra, verificar respuestas extremas y considerar covariables contextuales.")

    add_h1(doc, "8. Conclusiones")
    add_body(doc,
        "El corte oficial n = 31 permitió construir una cadena reproducible de análisis desde el CSV original hasta tablas, gráficos, probabilidades y dos regresiones. "
        "La mediana del tiempo de ida fue 45 minutos y la mediana del gasto semanal fue Bs 10; el contraste entre media y mediana del gasto evidenció dispersión y valores altos.")
    add_body(doc,
        "En esta muestra, 22 de 31 participantes reportaron al menos una tardanza por transporte durante el último mes. Entre quienes usaban micro o bus, 21 de 28 reportaron "
        "tardanza. Estos resultados son descriptivos y no implican causalidad.")
    add_body(doc,
        "La regresión logística cumplió el objetivo de modelar un resultado binario, pero no encontró evidencia suficiente de asociación entre tiempo y tardanza. La regresión "
        "exponencial permitió interpretar un cambio proporcional del gasto por cada diez minutos adicionales, con explicación limitada y necesidad de revisar residuos. Ambos "
        "modelos se presentan correctamente como herramientas exploratorias dentro de un informe reproducible.")

    # Referencias
    add_h1(doc, "Referencias", page_break=True)
    refs = [
        "American Psychological Association. (s. f.). Student paper setup guide [Guía]. https://apastyle.apa.org/instructional-aids/student-paper-setup-guide.pdf",
        "R Core Team. (s. f.-a). Fitting generalized linear models [Documentación de R]. https://stat.ethz.ch/R-manual/R-devel/library/stats/html/glm.html",
        "R Core Team. (s. f.-b). Fitting linear models [Documentación de R]. https://stat.ethz.ch/R-manual/R-devel/library/stats/html/lm.html",
        "R Core Team. (s. f.-c). Sample quantiles [Documentación de R]. https://stat.ethz.ch/R-manual/R-devel/library/stats/html/quantile.html",
    ]
    for ref in refs:
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing = 2
        p.paragraph_format.left_indent = Cm(1.27)
        p.paragraph_format.first_line_indent = Cm(-1.27)
        p.paragraph_format.widow_control = True
        para_text(p, ref, 12)

    # Anexo A: Evidencia técnica en R/Shiny y material de defensa
    verif_dir = ROOT / "presentacion" / "verificacion"
    vframes_dir = verif_dir / "video_frames"
    add_h1(doc, "Anexo A. Evidencia de ejecución en R/Shiny y material de defensa", page_break=True)
    add_body(doc,
        "Este anexo documenta la reproducibilidad directa del análisis estadístico mediante Rscript y la aplicación interactiva Shiny sobre el archivo "
        "encuesta_original_31.csv, junto con capturas verificadas de las láminas interactivas preparadas para la defensa del proyecto.",
        indent=False)
    add_figure(doc, "A1", "Ejecución verificada en consola de Rscript sobre encuesta_original_31.csv",
               consola_r,
               "Salida real obtenida al ejecutar analizar_encuesta() y completar_analisis() en un entorno limpio con n = 31.",
               width_cm=14.8)
    add_figure(doc, "A2", "Aplicación Shiny en ejecución mostrando resultados de carga y modelos",
               vframes_dir / "video-04-tablas-reales-shiny.jpg",
               "Captura verificada de proyecto_shiny.R ejecutándose localmente tras importar encuesta_original_31.csv (n = 31).",
               width_cm=14.8)
    add_figure(doc, "A3", "Aplicación Shiny mostrando gráficos estadísticos generados desde el CSV oficial",
               vframes_dir / "video-05-graficos-reales-shiny.jpg",
               "Pestaña de gráficos de proyecto_shiny.R reproduciendo las figuras oficiales desde el mismo conjunto de datos.",
               width_cm=14.8)
    add_figure(doc, "A4", "Lámina interactiva de anillos de residencia y trazabilidad de limpieza",
               verif_dir / "slide-2.png",
               "Apoyo visual interactivo para la defensa: distribución espacial por anillos en Santa Cruz y registro auditable ID por ID.",
               width_cm=14.8)
    add_figure(doc, "A5", "Lámina interactiva de regresión exponencial con curvas geométrica y smearing",
               verif_dir / "slide-7.png",
               "Control deslizante interactivo calibrado con los coeficientes verificados del modelo exponencial (n = 30).",
               width_cm=14.8)

    # Anexo B: Repositorio, código fuente y QR cerrando la última página del documento empastado
    add_h1(doc, "Anexo B. Repositorio, código fuente y código QR", page_break=True)
    add_body(doc,
        "El repositorio oficial contiene el CSV original, el código R/Shiny, las salidas verificadas, los activos institucionales, este script generador y los archivos "
        "finales DOCX/PDF. Para reproducir el análisis estadístico se debe trabajar exclusivamente dentro de entrega_final_n31/ y cargar encuesta_original_31.csv.",
        indent=False)
    add_body(doc,
        "El siguiente código QR apunta al repositorio oficial. Fue generado con corrección de errores nivel H y validado automáticamente mediante decodificación antes de insertarse.",
        indent=False)
    add_caption(doc, "Figura", "B1", "Código QR del repositorio oficial del proyecto")
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.keep_together = True
    p.add_run().add_picture(str(qr), width=Cm(6.2))
    add_note(doc, REPO_URL + ". El QR incluye la marca de GitHub en el centro y conserva capacidad de lectura impresa.")
    add_body(doc,
        "Archivos principales: datos/encuesta_original_31.csv; r_shiny/proyecto_shiny.R; salidas_verificadas/tablas/; salidas_verificadas/graficos/; "
        "informe_final/generar_informe_empastado.py. Las salidas verificadas constituyen la única fuente numérica del presente informe.",
        indent=False)

    doc.core_properties.title = "Transporte estudiantil en la FICCT–UAGRM"
    doc.core_properties.subject = "Informe final APA 7 — MAT 202 SC — n = 31"
    doc.core_properties.author = "Saul Pedrazas Yepez; Oscar Alejandro Nava Orihuela; Matías Cesar Montaño Salamanca; Fabricio Lupati Azurduy"
    doc.core_properties.keywords = "FICCT, UAGRM, MAT202, transporte estudiantil, APA 7, n=31"
    doc.save(DOCX_PATH)
    print(f"DOCX generado: {DOCX_PATH}")

    if PDF_PATH.exists():
        PDF_PATH.unlink()
    cmd = ["libreoffice", "--headless", "--convert-to", "pdf", "--outdir", str(FINAL_DIR), str(DOCX_PATH)]
    res = subprocess.run(cmd, text=True, capture_output=True, timeout=180)
    print(res.stdout.strip())
    if res.returncode != 0 or not PDF_PATH.exists():
        print(res.stderr, file=sys.stderr)
        raise RuntimeError("LibreOffice no generó el PDF esperado")
    print(f"PDF generado: {PDF_PATH}")
    return DOCX_PATH, PDF_PATH


def construir_informe():
    # Pasada 1: generar con marcadores "00" y extraer páginas reales desde el PDF
    construir_documento_pasada({}, {}, {})
    _, _, _, sec_pages, tab_pages, fig_pages = extraer_paginas_pdf(PDF_PATH)

    # Validar que no falte ninguna entrada en la extracción
    missing_sec = [t for t, _ in TOC_SECCIONES if t not in sec_pages]
    missing_tab = [n for n, _ in TOC_TABLAS if n not in tab_pages]
    missing_fig = [n for n, _ in TOC_FIGURAS if n not in fig_pages]
    if missing_sec or missing_tab or missing_fig:
        raise RuntimeError(f"Faltan páginas en TOC: sec={missing_sec}, tab={missing_tab}, fig={missing_fig}")

    # Pasada 2: recompilar con los números de página reales exactos
    construir_documento_pasada(sec_pages, tab_pages, fig_pages)
    total_pages, start_body, _, sec_final, tab_final, fig_final = extraer_paginas_pdf(PDF_PATH)

    # Auditoría automática final: comprobar coincidencia exacta TOC vs PDF final
    desfases = []
    for t, _ in TOC_SECCIONES:
        if sec_pages[t] != sec_final.get(t):
            desfases.append((t, sec_pages[t], sec_final.get(t)))
    for n, _ in TOC_TABLAS:
        if tab_pages[n] != tab_final.get(n):
            desfases.append((n, tab_pages[n], tab_final.get(n)))
    for n, _ in TOC_FIGURAS:
        if fig_pages[n] != fig_final.get(n):
            desfases.append((n, fig_pages[n], fig_final.get(n)))
    if desfases:
        raise RuntimeError(f"Desfase detectado entre Pasada 1 y Pasada 2: {desfases}")

    print(f"Índice verificado 100 % contra PDF final ({total_pages} páginas; cuerpo inicia en pág. {start_body}).")
    return DOCX_PATH, PDF_PATH


if __name__ == "__main__":
    construir_informe()
