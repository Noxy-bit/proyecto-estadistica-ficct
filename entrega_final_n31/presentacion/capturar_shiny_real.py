#!/usr/bin/env python3
"""Ejecuta la app Shiny real y captura estados auténticos en Chromium headless.

No modifica r_shiny/proyecto_shiny.R. La hoja de estilo inyectada solo ajusta la
captura editorial del navegador; el análisis sigue ejecutándose en R/Shiny real.
"""

from __future__ import annotations

import shutil
import socket
import subprocess
import tempfile
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent / "assets" / "shiny_real"
CSV = ROOT / "datos" / "encuesta_original_31.csv"
R_SCRIPT = ROOT / "r_shiny" / "proyecto_shiny.R"
PORT = 3841
CHROME = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")


def wait_port(port: int, timeout: float = 20.0) -> None:
    end = time.time() + timeout
    while time.time() < end:
        with socket.socket() as s:
            s.settimeout(0.35)
            if s.connect_ex(("127.0.0.1", port)) == 0:
                return
        time.sleep(0.25)
    raise TimeoutError(f"Shiny no abrió el puerto {port}")


def editorial_css(page) -> None:
    page.add_style_tag(content="""
      body { background: #F6F2EB !important; color: #232629 !important; }
      .well, .tab-content { background: #FFFFFF !important; border-color: #E2DDD4 !important; }
      .btn-primary, .btn-primary:focus, .btn-primary:hover {
        background: #2F343A !important; border-color: #2F343A !important;
      }
      a, .nav-tabs>li>a { color: #B86B4B !important; }
      .nav-tabs>li.active>a, .nav-tabs>li.active>a:focus, .nav-tabs>li.active>a:hover {
        color: #232629 !important; border-color: #E2DDD4 #E2DDD4 transparent !important;
      }
      .table>thead>tr>th { border-bottom-color: #B86B4B !important; }
      .progress-bar, .progress-striped .bar { background-color: #B86B4B !important; }
    """)


def main() -> None:
    if not CHROME:
        raise RuntimeError("No se encontró Chromium/Chrome")
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.png"):
        old.unlink()

    with tempfile.TemporaryDirectory(prefix="shiny_real_") as td:
        r_cmd = [
            "Rscript", "-e",
            f'source("{R_SCRIPT}"); app <- crear_app(); shiny::runApp(app, host="127.0.0.1", port={PORT}, launch.browser=FALSE)',
        ]
        proc = subprocess.Popen(r_cmd, cwd=td, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        try:
            wait_port(PORT)
            with sync_playwright() as pw:
                browser = pw.chromium.launch(headless=True, executable_path=CHROME)
                page = browser.new_page(viewport={"width": 1366, "height": 768}, device_scale_factor=1)
                page.goto(f"http://127.0.0.1:{PORT}", wait_until="load")
                page.wait_for_timeout(1000)
                editorial_css(page)
                page.wait_for_timeout(250)
                page.screenshot(path=str(OUT / "01_inicio.png"))

                page.set_input_files("input[type=file]", str(CSV))
                page.wait_for_timeout(650)
                page.screenshot(path=str(OUT / "02_csv_cargado.png"))

                page.click("#ejecutar")
                page.wait_for_timeout(550)
                page.screenshot(path=str(OUT / "03_procesando.png"))
                page.wait_for_timeout(6800)
                page.screenshot(path=str(OUT / "04_resultados.png"))

                estado = page.locator("#estado").inner_text().strip()
                if "31 respuestas procesadas" not in estado:
                    raise RuntimeError(f"La app no confirmó el corte n = 31: {estado}")

                for tab, fname in [
                    ("Tablas", "05_tablas.png"),
                    ("Graficos", "06_graficos.png"),
                    ("Regresiones", "07_regresiones.png"),
                ]:
                    page.locator(".nav-tabs a", has_text=tab).first.click()
                    page.wait_for_timeout(1150)
                    page.screenshot(path=str(OUT / fname))

                browser.close()
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=4)
            except subprocess.TimeoutExpired:
                proc.kill()

    print(f"Capturas reales Shiny guardadas en: {OUT}")


if __name__ == "__main__":
    main()
