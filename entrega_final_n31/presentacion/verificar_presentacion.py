#!/usr/bin/env python3
"""Verificación headless de la presentación web.

Abre el index.html local con Chromium/Chrome, recorre las 7 láminas, guarda capturas
en verificacion/ y reporta errores de consola o desbordes de layout.
"""

from __future__ import annotations

import json
import shutil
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
            if (el.closest('.table-scroll')) return;
            const r = el.getBoundingClientRect();
            if (!r.width || !r.height) return;
            const visible = getComputedStyle(el).visibility !== 'hidden' && getComputedStyle(el).display !== 'none';
            if (!visible) return;
            if (r.right > vw + 2 || r.bottom > vh + 2 || r.left < -2 || r.top < -2) {
              fuera.push({
                tag: el.tagName,
                cls: el.className && String(el.className.baseVal || el.className).slice(0, 80),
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
            fuera: fuera.slice(0, 12)
          };
        }
        """
    )


def main() -> int:
    SHOTS.mkdir(exist_ok=True)
    executable = next((p for p in CHROME_CANDIDATES if p), None)
    console_errors = []
    page_errors = []
    failed_requests = []
    resultados = []

    with sync_playwright() as pw:
        launch_kwargs = {"headless": True, "args": ["--allow-file-access-from-files"]}
        if executable:
            launch_kwargs["executable_path"] = executable
        browser = pw.chromium.launch(**launch_kwargs)
        page = browser.new_page(viewport={"width": 1366, "height": 768}, device_scale_factor=1)
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda err: page_errors.append(str(err)))
        page.on("requestfailed", lambda req: failed_requests.append(req.url))
        page.goto(INDEX.as_uri(), wait_until="load")
        page.wait_for_timeout(1200)

        total = page.locator(".slide").count()
        for idx in range(total):
            medida = medir_overflow(page)
            resultados.append({"slide": idx + 1, **medida})
            page.screenshot(path=str(SHOTS / f"slide-{idx + 1}.png"), full_page=False)
            if idx < total - 1:
                page.keyboard.press("ArrowRight")
                page.wait_for_timeout(430)

        browser.close()

    reporte = {
        "láminas": resultados,
        "console_errors": console_errors,
        "page_errors": page_errors,
        "failed_requests": failed_requests,
    }
    (SHOTS / "reporte_verificacion.json").write_text(json.dumps(reporte, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(reporte, ensure_ascii=False, indent=2))

    overflow = [r for r in resultados if r["scrollHeight"] > r["clientHeight"] + 2 or r["scrollWidth"] > r["clientWidth"] + 2 or r["fuera"]]
    return 1 if console_errors or page_errors or overflow else 0


if __name__ == "__main__":
    raise SystemExit(main())
