"""Fase 1.2 — captura de red con Playwright para confirmar el contrato inferido en 1.1.

Flujo en la UI: fechas 2025-01-01..2025-01-31 -> Buscar -> página 2 -> ver un detalle -> Exportar.
Salidas:
    data/recon/network_log.jsonl   una línea por request/response del portal (sin estáticos)
    data/recon/samples/pw_*        ejemplos de respuesta y el archivo exportado
Uso:
    uv run python src/recon/capture_network.py
"""
from __future__ import annotations

import json
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
RECON = ROOT / "data" / "recon"
SAMPLES = RECON / "samples"
URL = "https://www.coes.org.pe/Portal/Eventos/Relevantes"
STATIC = (".js", ".css", ".png", ".jpg", ".gif", ".svg", ".woff", ".woff2", ".ttf", ".ico")
HDRS = {"content-type", "x-requested-with", "cookie", "referer", "user-agent", "accept",
        "set-cookie", "content-disposition", "content-length"}


def main() -> None:
    SAMPLES.mkdir(parents=True, exist_ok=True)
    log_path = RECON / "network_log.jsonl"
    log = log_path.open("w", encoding="utf-8")
    counter = {"n": 0}

    def on_response(resp):
        req = resp.request
        url = req.url
        if "coes.org.pe" not in url or url.split("?")[0].lower().endswith(STATIC):
            return
        ct = resp.headers.get("content-type", "")
        try:
            body = resp.body()
        except Exception:  # descargas / redirecciones sin cuerpo accesible
            body = b""
        sample = body[:1500].decode("utf-8", "replace") if "text" in ct or "json" in ct else f"<{len(body)} bytes binarios>"
        entry = {
            "method": req.method,
            "url": url,
            "resource_type": req.resource_type,
            "request_headers": {k: v for k, v in req.headers.items() if k.lower() in HDRS},
            "post_data": req.post_data,
            "status": resp.status,
            "response_headers": {k: v for k, v in resp.headers.items() if k.lower() in HDRS},
            "content_type": ct,
            "size": len(body),
            "sample": sample,
        }
        log.write(json.dumps(entry, ensure_ascii=False) + "\n")
        if req.resource_type in ("xhr", "fetch") and body:
            counter["n"] += 1
            name = url.rstrip("/").split("/")[-1].split("?")[0]
            (SAMPLES / f"pw_{counter['n']:02d}_{name}.html").write_bytes(body)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(accept_downloads=True, locale="es-PE")
        page = ctx.new_page()
        ctx.on("response", on_response)

        page.goto(URL, wait_until="networkidle")
        # Fechas: los inputs guardan yyyy-mm-dd; evento.js los convierte a dd/mm/yyyy.
        page.evaluate("""() => { $('#FechaDesde').val('2025-01-01'); $('#FechaHasta').val('2025-01-31'); }""")
        with page.expect_response(lambda r: r.url.lower().endswith("/lista")):
            page.click("#btnBuscar")
        page.wait_for_load_state("networkidle")
        print("filas página 1:", page.locator("a[href^='JavaScript:verEvento']").count())

        with page.expect_response(lambda r: r.url.lower().endswith("/lista")):
            page.click("a[href='JavaScript:cargarPagina(2);']")
        page.wait_for_load_state("networkidle")
        print("filas página 2:", page.locator("a[href^='JavaScript:verEvento']").count())

        first = page.locator("a[href^='JavaScript:verEvento']").first
        print("detalle de:", first.get_attribute("href"))
        with page.expect_response(lambda r: r.url.lower().endswith("/detalle")):
            first.click()
        page.wait_for_selector("#popupEdicion", state="visible")
        page.screenshot(path=str(SAMPLES / "pw_detalle_modal.png"))
        page.evaluate("() => $('#popupEdicion').bPopup().close()")

        # Exportar hace window.open(...) a un GET que responde como adjunto.
        # El listener de descarga se engancha a cada página nueva ANTES del clic: el adjunto llega
        # tan rápido que esperar al popup y luego a la descarga pierde el evento.
        downloads = []
        ctx.on("page", lambda pg: pg.on("download", lambda d: downloads.append(d)))
        page.on("download", lambda d: downloads.append(d))
        page.click("#btnExportar")
        for _ in range(120):
            if downloads:
                break
            page.wait_for_timeout(500)
        if not downloads:
            raise RuntimeError("Exportar no produjo una descarga")
        dl = downloads[0]
        target = SAMPLES / f"pw_export_{dl.suggested_filename}"
        dl.save_as(target)
        print("descarga:", dl.url, "->", target.name)
        log.write(json.dumps({"method": "GET", "url": dl.url, "resource_type": "download",
                              "suggested_filename": dl.suggested_filename,
                              "size": target.stat().st_size}, ensure_ascii=False) + "\n")
        browser.close()
    log.close()
    print("log:", log_path)


if __name__ == "__main__":
    main()
