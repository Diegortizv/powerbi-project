"""Fase 1.5 — cuenta las filas que muestra la UI del portal para un rango (recorre todas las páginas).

Uso: uv run python src/recon/ui_count.py 2025-01-15 2025-01-15
"""
import sys
from playwright.sync_api import sync_playwright

desde, hasta = sys.argv[1], sys.argv[2]
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page()
    pg.goto("https://www.coes.org.pe/Portal/Eventos/Relevantes", wait_until="networkidle")
    pg.evaluate(f"() => {{ $('#FechaDesde').val('{desde}'); $('#FechaHasta').val('{hasta}'); }}")
    with pg.expect_response(lambda r: r.url.lower().endswith("/lista")):
        pg.click("#btnBuscar")
    pg.wait_for_load_state("networkidle")
    n_pag = int(pg.evaluate("() => parseInt($('#hfNroPaginas').val() || '1')"))
    ids = []
    for i in range(1, n_pag + 1):
        if i > 1:
            with pg.expect_response(lambda r: r.url.lower().endswith("/lista")):
                pg.evaluate(f"() => cargarPagina({i})")
            pg.wait_for_load_state("networkidle")
        ids += [a.get_attribute("href") for a in pg.locator("a[href^='JavaScript:verEvento']").all()]
    print(f"UI {desde}..{hasta}: paginas={n_pag} filas={len(ids)} ids_unicos={len(set(ids))}")
    b.close()
