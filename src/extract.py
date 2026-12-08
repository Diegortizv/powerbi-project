"""Fase 1 — extracción de "Eventos Relevantes" del COES por HTTP directo.

Estrategia (ver docs/extraccion.md):
  * POST eventos/relevantes/paginado  -> nº de páginas del rango
  * POST eventos/relevantes/lista     -> tabla de 50 filas por página, con id y texto bien codificado
  * GET  eventos/relevantes/ExportarEvento -> Excel del rango completo; solo se usa por la columna
    "Familia" (tipo de equipo), que la tabla HTML no muestra. Se une por posición, validando Inicio.
  * POST eventos/relevantes/detalle   -> asunto y detalle (texto libre) de cada evento

Respetuoso: >= 1 s entre requests reales, User-Agent identificable, backoff exponencial ante 429/5xx
(máx. 5 reintentos). Cada respuesta se guarda en data/raw/cache/, así que relanzar el script continúa
donde quedó sin repetir requests.

Uso:
    uv run python -m src.extract                              # 2023-01-01 .. 2025-12-31
    uv run python -m src.extract --desde 2025-01-15 --hasta 2025-01-15 --salida data/recon/piloto_dia
    uv run python -m src.extract --sin-detalles               # solo tabla + familia
"""
from __future__ import annotations

import argparse
import html
import logging
import os
import re
import time
from dataclasses import dataclass
from datetime import date, timedelta
from io import BytesIO
from pathlib import Path

import httpx
import pandas as pd
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
BASE_URL = "https://www.coes.org.pe/Portal/eventos/relevantes/"
USER_AGENT = os.environ.get(
    "COES_USER_AGENT",
    "coes-eventos-academico/0.1 (proyecto de curso de maestria; extraccion a 1 req/s; httpx)",
)
FILTRO_BASE = {
    "IdTipoEvento": "0", "Version": "N", "Turno": "", "IdTipoEmpresa": "0",
    "IdEmpresa": "0", "IdFamilia": "0", "IndInterrupcion": "-1",
}
PAGE_SIZE = 50
MIN_INTERVAL_S = 1.0
MAX_RETRIES = 5
BLOQUEO = re.compile(r"captcha|recaptcha|iniciar sesi[oó]n|login", re.I)

log = logging.getLogger("extract")


class Bloqueado(RuntimeError):
    """El sitio respondió con algo que parece login/CAPTCHA/bloqueo: hay que detenerse."""


# --------------------------------------------------------------------------------------------
# Cliente HTTP con caché en disco, rate limit y reintentos
# --------------------------------------------------------------------------------------------
class CachedClient:
    def __init__(self, cache_dir: Path):
        self.cache_dir = cache_dir
        self.http = httpx.Client(headers={"User-Agent": USER_AGENT}, timeout=90, follow_redirects=True)
        self._last = 0.0
        self.n_red = 0
        self.n_cache = 0

    def close(self) -> None:
        self.http.close()

    def fetch(self, cache_key: str, method: str, endpoint: str, data: dict) -> bytes:
        path = self.cache_dir / cache_key
        if path.exists() and path.stat().st_size > 0:
            self.n_cache += 1
            return path.read_bytes()
        content = self._request(method, endpoint, data)
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(path.suffix + ".tmp")
        tmp.write_bytes(content)
        tmp.replace(path)  # escritura atómica: un corte nunca deja un archivo a medias en caché
        return content

    def _request(self, method: str, endpoint: str, data: dict) -> bytes:
        url = BASE_URL + endpoint
        for intento in range(MAX_RETRIES + 1):
            espera = MIN_INTERVAL_S - (time.monotonic() - self._last)
            if espera > 0:
                time.sleep(espera)
            self._last = time.monotonic()
            try:
                if method == "GET":
                    r = self.http.get(url, params=data)
                else:
                    r = self.http.post(url, data=data)
            except httpx.TransportError as e:
                motivo, retry_after = f"error de red: {e!r}", None
            else:
                self.n_red += 1
                if r.status_code in (401, 403):
                    raise Bloqueado(f"{endpoint}: HTTP {r.status_code}. Posible bloqueo; deteniendo.")
                if r.status_code == 200:
                    ct = r.headers.get("content-type", "")
                    if "html" in ct and BLOQUEO.search(r.text[:5000]) and "registro-label" not in r.text:
                        raise Bloqueado(f"{endpoint}: la respuesta parece login/CAPTCHA; deteniendo.")
                    return r.content
                if r.status_code != 429 and r.status_code < 500:
                    r.raise_for_status()
                motivo, retry_after = f"HTTP {r.status_code}", r.headers.get("retry-after")
            if intento == MAX_RETRIES:
                raise RuntimeError(f"{endpoint} {data}: agotados {MAX_RETRIES} reintentos ({motivo})")
            pausa = float(retry_after) if retry_after and retry_after.isdigit() else 2 ** (intento + 1)
            log.warning("%s %s -> %s; reintento %d/%d en %.0f s", method, endpoint, motivo,
                        intento + 1, MAX_RETRIES, pausa)
            time.sleep(pausa)
        raise AssertionError("inalcanzable")


# --------------------------------------------------------------------------------------------
# Parsers de las respuestas
# --------------------------------------------------------------------------------------------
def parse_nro_paginas(html_text: str) -> int:
    """paginado devuelve hfNroPaginas cuando hay >1 página; si no, el div viene vacío (1 página)."""
    m = re.search(r'id="hfNroPaginas"[^>]*value="(\d+)"', html_text)
    return int(m.group(1)) if m else 1


def _txt(td) -> str:
    return re.sub(r"\s+", " ", td.get_text(" ", strip=True)).strip()


def parse_lista(html_bytes: bytes) -> list[dict]:
    soup = BeautifulSoup(html_bytes.decode("utf-8", "replace"), "lxml")
    filas = []
    for tr in soup.select("#tabla tbody tr"):
        tds = tr.find_all("td")
        a = tr.find("a", href=re.compile(r"verEvento\(\d+\)"))
        if not a or len(tds) < 7:
            continue
        filas.append({
            "id": int(re.search(r"verEvento\((\d+)\)", a["href"]).group(1)),
            "empresa": _txt(tds[1]),
            "ubicacion": _txt(tds[2]),
            "equipo": _txt(tds[3]),
            "inicio_txt": _txt(tds[4]),
            "final_txt": _txt(tds[5]),
            "descripcion": _txt(tds[6]),
        })
    return filas


def parse_export(xlsx: bytes) -> pd.DataFrame:
    """Excel de Exportar: 7 filas de cabecera, luego Empresa|Ubicación|Familia|Equipo|Inicio|Final|Descripción.
    Ojo: el servidor ya escribe U+FFFD en lugar de tildes/ñ, por eso solo usamos Familia e Inicio."""
    df = pd.read_excel(BytesIO(xlsx), header=None, dtype=str)
    hdr = df.index[df.apply(lambda r: r.astype(str).str.strip().eq("Familia").any(), axis=1)]
    if len(hdr) == 0:
        return pd.DataFrame(columns=["familia", "inicio_min"])
    df = df.iloc[hdr[0]:].reset_index(drop=True)
    df.columns = [str(c).strip() for c in df.iloc[0]]
    df = df.iloc[1:].dropna(how="all").reset_index(drop=True)
    return pd.DataFrame({"familia": df["Familia"].str.strip(), "inicio_min": df["Inicio"].str.strip().str[:16]})


def parse_detalle(html_bytes: bytes) -> dict:
    soup = BeautifulSoup(html_bytes.decode("utf-8", "replace"), "lxml")
    out = {}
    for tr in soup.select("tr"):
        lab = tr.find("td", class_="registro-label")
        val = tr.find("td", class_="registro-control")
        if lab and val:
            key = lab.get_text(strip=True).rstrip(":").strip().lower()
            out[key] = html.unescape(_txt(val))
    return {
        "inicio_det_txt": out.get("inicio"),
        "final_det_txt": out.get("final"),
        "asunto": out.get("asunto"),
        "detalle": out.get("detalle"),
    }


# --------------------------------------------------------------------------------------------
# Orquestación
# --------------------------------------------------------------------------------------------
@dataclass
class Tramo:
    desde: date
    hasta: date

    @property
    def etiqueta(self) -> str:
        return f"{self.desde:%Y%m%d}-{self.hasta:%Y%m%d}"

    def filtro(self) -> dict:
        return {**FILTRO_BASE, "FechaInicio": f"{self.desde:%d/%m/%Y}", "FechaFin": f"{self.hasta:%d/%m/%Y}"}


def tramos_mensuales(desde: date, hasta: date) -> list[Tramo]:
    out, d = [], desde
    while d <= hasta:
        fin_mes = (d.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)
        out.append(Tramo(d, min(fin_mes, hasta)))
        d = fin_mes + timedelta(days=1)
    return out


def extraer_tramo(cli: CachedClient, t: Tramo) -> pd.DataFrame:
    f = t.filtro()
    pag_html = cli.fetch(f"paginado/{t.etiqueta}.html", "POST", "paginado", f).decode("utf-8", "replace")
    n_pag = parse_nro_paginas(pag_html)
    filas = []
    for p in range(1, n_pag + 1):
        b = cli.fetch(f"lista/{t.etiqueta}_p{p:03d}.html", "POST", "lista", {**f, "NroPagina": p})
        fp = parse_lista(b)
        if p < n_pag and len(fp) != PAGE_SIZE:
            log.warning("%s pág %d/%d trae %d filas (se esperaban %d)", t.etiqueta, p, n_pag, len(fp), PAGE_SIZE)
        filas += [{**r, "pagina": p} for r in fp]
    df = pd.DataFrame(filas, columns=["id", "empresa", "ubicacion", "equipo", "inicio_txt", "final_txt",
                                      "descripcion", "pagina"])

    # Familia desde el export, unida por posición y validada con el Inicio (a minuto).
    xb = cli.fetch(f"export/{t.etiqueta}.xlsx", "GET", "ExportarEvento", f)
    ex = parse_export(xb)
    if len(ex) == len(df) and (ex["inicio_min"].values == df["inicio_txt"].str[:16].values).all():
        df["familia"] = ex["familia"].values
    else:
        log.warning("%s: export (%d filas) no calza con lista (%d filas); familia queda nula",
                    t.etiqueta, len(ex), len(df))
        df["familia"] = pd.NA
    df["tramo"] = t.etiqueta
    log.info("%s: %d páginas, %d filas, export %d filas", t.etiqueta, n_pag, len(df), len(ex))
    return df


TIPOS_EMPRESA = {1: "TRANSMISION", 2: "DISTRIBUCION", 3: "GENERACION", 4: "USUARIO LIBRE", 5: "FALTA DEFINIR"}


def extraer_empresas(cli: CachedClient) -> pd.DataFrame:
    """cargarempresas (POST, JSON [{Text, Value}]) devuelve las empresas de cada tipo: 5 requests."""
    import json
    filas = []
    for tid, tnom in TIPOS_EMPRESA.items():
        b = cli.fetch(f"empresas/tipo_{tid}.json", "POST", "cargarempresas", {"idTipoEmpresa": tid})
        for it in json.loads(b.decode("utf-8")):
            filas.append({"id_empresa": int(it["Value"]), "empresa": re.sub(r"\s+", " ", it["Text"]).strip(),
                          "id_tipo_empresa": tid, "tipo_empresa": tnom})
    return pd.DataFrame(filas)


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--desde", type=date.fromisoformat, default=date(2023, 1, 1))
    ap.add_argument("--hasta", type=date.fromisoformat, default=date(2025, 12, 31))
    ap.add_argument("--salida", type=Path, default=ROOT / "data" / "raw",
                    help="carpeta donde escribir eventos_raw.parquet y detalles_raw.parquet")
    ap.add_argument("--cache", type=Path, default=ROOT / "data" / "raw" / "cache")
    ap.add_argument("--sin-detalles", action="store_true")
    args = ap.parse_args(argv)

    (ROOT / "logs").mkdir(exist_ok=True)
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
        handlers=[logging.FileHandler(ROOT / "logs" / "extraccion.log", encoding="utf-8"),
                  logging.StreamHandler()],
    )
    logging.getLogger("httpx").setLevel(logging.WARNING)
    args.salida.mkdir(parents=True, exist_ok=True)
    cli = CachedClient(args.cache)
    t0 = time.monotonic()
    log.info("Inicio extracción %s..%s -> %s", args.desde, args.hasta, args.salida)
    try:
        tramos = tramos_mensuales(args.desde, args.hasta)
        partes = [extraer_tramo(cli, t) for t in tramos]
        todas = pd.concat(partes, ignore_index=True)
        # Un evento largo aparece en cada mes en que está vigente: una fila por id (primer tramo visto).
        n_tramos = todas.groupby("id")["tramo"].nunique().rename("n_tramos")
        eventos = (todas.drop_duplicates("id", keep="first").drop(columns="pagina")
                   .rename(columns={"tramo": "primer_tramo"}).join(n_tramos, on="id")
                   .reset_index(drop=True))
        eventos.to_parquet(args.salida / "eventos_raw.parquet", index=False)
        emp = extraer_empresas(cli)
        emp.to_parquet(args.salida / "empresas_raw.parquet", index=False)
        log.info("empresas_raw: %d empresas (%s)", len(emp), emp["tipo_empresa"].value_counts().to_dict())
        log.info("eventos_raw: %d filas en tramos, %d ids únicos", len(todas), len(eventos))

        if not args.sin_detalles:
            ids = eventos["id"].tolist()
            det = []
            for i, ev_id in enumerate(ids, 1):
                b = cli.fetch(f"detalle/{ev_id // 1000}/{ev_id}.html", "POST", "detalle", {"idEvento": ev_id})
                det.append({"id": ev_id, **parse_detalle(b)})
                if i % 250 == 0 or i == len(ids):
                    log.info("detalles %d/%d (red=%d, caché=%d, %.0f min)", i, len(ids), cli.n_red,
                             cli.n_cache, (time.monotonic() - t0) / 60)
            pd.DataFrame(det).to_parquet(args.salida / "detalles_raw.parquet", index=False)
            log.info("detalles_raw: %d filas", len(det))
    except Bloqueado as e:
        log.error("DETENIDO: %s", e)
        raise SystemExit(2)
    finally:
        cli.close()
        log.info("Fin. requests a la red=%d, desde caché=%d, %.1f min", cli.n_red, cli.n_cache,
                 (time.monotonic() - t0) / 60)


if __name__ == "__main__":
    main()
