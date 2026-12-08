"""Fase 1.1 — sondeo directo de los endpoints inferidos de evento.js.

Guarda respuestas de muestra en data/recon/samples/. Uso:
    uv run python src/recon/probe_endpoints.py
"""
from pathlib import Path
import time
import httpx

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "recon" / "samples"
BASE = "https://www.coes.org.pe/Portal/eventos/relevantes/"
UA = "coes-eventos-academico/0.1 (proyecto de curso; httpx)"

FILTRO = dict(FechaInicio="15/01/2025", FechaFin="15/01/2025", IdTipoEvento="0", Version="N",
              Turno="", IdTipoEmpresa="0", IdEmpresa="0", IdFamilia="0", IndInterrupcion="-1")


def show(name, r):
    ct = r.headers.get("content-type", "")
    ext = "xlsx" if "sheet" in ct or "excel" in ct or "octet" in ct else ("json" if "json" in ct else "html")
    p = OUT / f"{name}.{ext}"
    p.write_bytes(r.content)
    print(f"{name}: {r.request.method} {r.status_code} {ct} {len(r.content)}B "
          f"disp={r.headers.get('content-disposition')} -> {p.name}")


with httpx.Client(headers={"User-Agent": UA}, timeout=60, follow_redirects=True) as c:
    show("paginado_2025-01-15", c.post(BASE + "paginado", data=FILTRO)); time.sleep(1)
    show("lista_2025-01-15_p1", c.post(BASE + "lista", data={**FILTRO, "NroPagina": 1})); time.sleep(1)
    show("exportar_2025-01-15", c.get(BASE + "ExportarEvento", params=FILTRO)); time.sleep(1)
    print("cookies:", dict(c.cookies))
