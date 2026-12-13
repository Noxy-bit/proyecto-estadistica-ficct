#!/usr/bin/env python3
"""Verificación headless completa de la presentación web (file:// y http.server).

Comprueba cero errores de consola/red, cero desbordes en 1366x768, e interacciones reales:
- Switch n = 31 vs n = 29 (sin IDs 2 y 16)
- Botones de probabilidad y matriz Transporte x Tardanza
- Sliders en regresión logística (n = 31) y exponencial (n = 30)
- Metadatos del video demo incrustado en lámina 7
"""

from __future__ import annotations

import functools
import http.server
import json
import shutil
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parent
SHOTS = OUT / "verificacion"
INDEX = OUT / "index.html"
CHROME_CANDIDATES = [
    shutil.which("google-chrome"),
    shutil.which("chromium"),
    shutil.which("chromium-browser"),
]


def medir_overflow(page):
    return page.evaluate(
        """
        () => {
          const slide = document.querySelector('.slide.active');
          const vw = window.innerWidth, vh = window.innerHeight;
          const fuera = [];
          slide.querySelectorAll('*').forEach((el) => {
            const r = el.getBoundingClientRect();
            if (!r.width || !r.height) return;
            const st = getComputedStyle(el);
            if (st.visibility === 'hidden' || st.display === 'none') return;
            if (r.right > vw + 2 || r.bottom > vh + 2 || r.left < -2 || r.top < -2) {
              fuera.push({
                tag: el.tagName,
                cls: String(el.className?.baseVal || el.className || '').slice(0, 60),
                left: Math.round(r.left), right: Math.round(r.right),
                top: Math.round(r.top), bottom: Math.round(r.bottom)
              });
            }
          });
          return {
            scrollHeight: slide.scrollHeight,
            clientHeight: slide.clientHeight,
            scrollWidth: slide.scrollWidth,
            clientWidth: slide.clientWidth,
            fuera: fuera.slice(0, 10)
          };
        }
        """
    )


def run_suite(browser, url: str, capture: bool) -> dict:
    console_errors = []
    page_errors = []
    failed_requests = []
    resultados = []

    page = browser.new_page(viewport={"width": 1366, "height": 768}, device_scale_factor=1)
    page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
    page.on("pageerror", lambda err: page_errors.append(str(err)))
    page.on("requestfailed", lambda req: failed_requests.append(f"{req.url}: {req.failure}") if "ERR_ABORTED" not in str(req.failure) else None)

    page.goto(url, wait_until="load")
    page.wait_for_timeout(600)

    total = page.locator(".slide").count()
    for idx in range(total):
        page.wait_for_timeout(450)
        medida = medir_overflow(page)
        resultados.append({"slide": idx + 1, **medida})
        if capture:
            page.screenshot(path=str(SHOTS / f"slide-{idx + 1}.png"), full_page=False)
        if idx < total - 1:
            page.keyboard.press("ArrowRight")

    # Pruebas de interactividad
    # Lámina 3: switch n=31 vs n=29
    page.locator(".nav-dot").nth(2).click()
    page.wait_for_timeout(350)
    m31 = page.locator("#sens-media").inner_text()
    page.locator(".seg-btn[data-sens='sin_ids_2_16']").click()
    page.wait_for_timeout(150)
    m29 = page.locator("#sens-media").inner_text()
    med29 = page.locator("#sens-mediana").inner_text()

    # Lámina 4: probabilidades
    page.locator(".nav-dot").nth(3).click()
    page.wait_for_timeout(350)
    p_ab = page.locator("#prob-value").inner_text()
    page.locator("#prob-buttons .prob-btn").nth(0).click()
    p_a = page.locator("#prob-value").inner_text()
    page.locator("#prob-buttons .prob-btn").nth(3).click()
    p_ba = page.locator("#prob-value").inner_text()

    # Lámina 5: slider logística
    page.locator(".nav-dot").nth(4).click()
    page.wait_for_timeout(350)
    log_45 = page.locator("#log-pred").inner_text()
    page.locator("#log-slider").fill("90")
    page.locator("#log-slider").dispatch_event("input")
    log_90 = page.locator("#log-pred").inner_text()

    # Lámina 6: slider exponencial
    page.locator(".nav-dot").nth(5).click()
    page.wait_for_timeout(350)
    exp_geo_40 = page.locator("#exp-pred-geo").inner_text()
    exp_corr_40 = page.locator("#exp-pred-corr").inner_text()
    page.locator("#exp-slider").fill("60")
    page.locator("#exp-slider").dispatch_event("input")
    exp_geo_60 = page.locator("#exp-pred-geo").inner_text()

    # Lámina 7: video
    page.locator(".nav-dot").nth(6).click()
    page.wait_for_timeout(700)
    video_info = page.evaluate(
        """
        () => {
          const v = document.getElementById('demo-video');
          return {
            readyState: v.readyState,
            duration: v.duration || null,
            videoWidth: v.videoWidth || 0,
            videoHeight: v.videoHeight || 0,
            error: v.error ? v.error.code : null
          };
        }
        """
    )

    page.close()
    return {
        "url": url,
        "láminas": resultados,
        "interacciones": {
            "media_31": m31,
            "media_29": m29,
            "mediana_29": med29,
            "P(A|B)": p_ab,
            "P(A)": p_a,
            "P(B|A)": p_ba,
            "log_45": log_45,
            "log_90": log_90,
            "exp_geo_40": exp_geo_40,
            "exp_corr_40": exp_corr_40,
            "exp_geo_60": exp_geo_60,
            "video": video_info,
        },
        "console_errors": console_errors,
        "page_errors": page_errors,
        "failed_requests": failed_requests,
    }


def main() -> int:
    SHOTS.mkdir(exist_ok=True)
    executable = next((p for p in CHROME_CANDIDATES if p), None)

    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT))
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()

    try:
        with sync_playwright() as pw:
            launch_kwargs = {"headless": True, "args": ["--allow-file-access-from-files"]}
            if executable:
                launch_kwargs["executable_path"] = executable
            browser = pw.chromium.launch(**launch_kwargs)
            res_file = run_suite(browser, INDEX.as_uri(), capture=True)
            res_http = run_suite(browser, f"http://127.0.0.1:{port}/index.html", capture=False)
            browser.close()
    finally:
        httpd.shutdown()

    reporte = {"file_mode": res_file, "http_mode": res_http}
    (SHOTS / "reporte_verificacion.json").write_text(json.dumps(reporte, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(reporte, ensure_ascii=False, indent=2))

    bad = False
    for mode in (res_file, res_http):
        if mode["console_errors"] or mode["page_errors"] or mode["failed_requests"]:
            bad = True
        for r in mode["láminas"]:
            if r["scrollHeight"] > r["clientHeight"] + 2 or r["scrollWidth"] > r["clientWidth"] + 2 or r["fuera"]:
                bad = True
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
